package container

import (
	"context"
	"crypto/tls"
	"errors"
	"net/http"
	"net/url"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/jackc/pgx/v5/pgxpool"
	inboxhttp "go-judge-system/services/notification/internal/adapter/inbound/http/handler/inbox"
	realtimehttp "go-judge-system/services/notification/internal/adapter/inbound/http/handler/realtime"
	"go-judge-system/services/notification/internal/adapter/inbound/http/trust"
	"go-judge-system/services/notification/internal/adapter/outbound/persistence/postgres"
	"go-judge-system/services/notification/internal/adapter/outbound/stream"
	inboxapp "go-judge-system/services/notification/internal/application/usecase/inbox"
	realtimeapp "go-judge-system/services/notification/internal/application/usecase/realtime"
	"go-judge-system/services/notification/internal/domain/auth"
)

type wallClock struct{}

func (wallClock) Now() time.Time { return time.Now().UTC() }

// NewRuntime binds only the reviewed Inbox and Realtime slice. The caller owns
// database/Redis connections and certificate provisioning; no schema DDL runs here.
func NewRuntime(ctx context.Context, address, gatewayURI, origin string, pool *pgxpool.Pool,
	revocations auth.Revocations, tickets *auth.Tickets, transport *tls.Config,
) (*App, error) {
	uri, err := url.Parse(gatewayURI)
	web, webErr := url.Parse(origin)
	if err != nil || uri.Scheme != "spiffe" || uri.Host == "" || uri.RawQuery != "" || uri.Fragment != "" ||
		webErr != nil || web.Scheme != "https" || web.Host == "" || web.User != nil || web.Path != "" || web.RawQuery != "" || web.Fragment != "" ||
		address == "" || pool == nil || revocations == nil || tickets == nil || transport == nil ||
		transport.MinVersion < tls.VersionTLS12 || transport.ClientAuth != tls.RequireAndVerifyClientCert ||
		transport.ClientCAs == nil || len(transport.Certificates) == 0 {
		return nil, errors.New("Notification runtime requires owning storage, revocation, signing and trusted gateway TLS dependencies")
	}
	startup, stopStartup := context.WithTimeout(ctx, 5*time.Second)
	defer stopStartup()
	if err := postgres.VerifySchema(startup, pool); err != nil {
		return nil, err
	}
	clock := wallClock{}
	reader := postgres.NewRevisionReader(pool)
	hub, err := stream.NewHub(reader, clock, revocations, stream.DefaultLimits())
	if err != nil {
		return nil, err
	}
	ingress := func(r *http.Request) trust.IngressVerifier {
		return trust.GatewayHeaders{Request: r, GatewayURI: gatewayURI, Now: clock.Now, Revocations: revocations}
	}
	inbox := inboxapp.NewService(postgres.NewInboxStore(pool), revocations, clock)
	ticketService := realtimeapp.NewTicketService(tickets, clock, revocations)
	router := gin.New() // no request logger: tickets and identities must not enter logs
	router.GET("/api/v1/notifications", inboxhttp.NewListNotificationsHandler(inbox, ingress).Handle)
	router.GET("/api/v1/notifications/unread-count", inboxhttp.NewGetUnreadCountHandler(inbox, ingress).Handle)
	router.PATCH("/api/v1/notifications/:notification_id/read", inboxhttp.NewMarkReadHandler(inbox, ingress).Handle)
	mux := http.NewServeMux()
	mux.Handle("/api/v1/notifications/events/ticket", realtimehttp.NewTicketHandler(ticketService, ingress))
	mux.Handle("/api/v1/notifications", router)
	mux.Handle("/api/v1/notifications/", router)
	mux.Handle("GET /events/notifications", realtimehttp.NewStreamHandler(ticketService,
		realtimeapp.NewSnapshotService(reader, clock, revocations), hub, clock, revocations, origin))
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Cache-Control", "no-store")
		check, cancel := context.WithTimeout(r.Context(), time.Second)
		defer cancel()
		if pool.Ping(check) != nil {
			w.WriteHeader(http.StatusServiceUnavailable)
			return
		}
		w.WriteHeader(http.StatusOK)
	})
	run, cancel := context.WithCancel(ctx)
	done := make(chan struct{})
	go func() { defer close(done); _ = hub.Run(run) }()
	return &App{Config: Config{Inbox: true, Realtime: true, ListenAddress: address, ShutdownTimeout: 5 * time.Second},
		Server: &http.Server{Addr: address, Handler: mux, TLSConfig: transport.Clone(), ReadHeaderTimeout: 5 * time.Second,
			ReadTimeout: 5 * time.Second, IdleTimeout: 30 * time.Second}, stop: cancel, done: done}, nil
}
