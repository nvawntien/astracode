package realtime

import (
	"encoding/json"
	"errors"
	"io"
	"net/http"
	"time"

	"go-judge-system/services/notification/internal/adapter/inbound/http/trust"
	usecase "go-judge-system/services/notification/internal/application/usecase/realtime"
	"go-judge-system/services/notification/internal/domain"
)

type ticketHandler struct {
	tickets    *usecase.TicketService
	ingressFor func(*http.Request) trust.IngressVerifier
}

// NewTicketHandler serves the REST r1 ticket operation with the request-scoped
// ingress verifier provided by trusted composition.
func NewTicketHandler(tickets *usecase.TicketService, ingressFor func(*http.Request) trust.IngressVerifier) http.Handler {
	h := ticketHandler{tickets: tickets, ingressFor: ingressFor}
	mux := http.NewServeMux()
	mux.HandleFunc("POST /api/v1/notifications/events/ticket", h.issue)
	return mux
}

type ticketData struct {
	Ticket    string    `json:"ticket"`
	ExpiresAt time.Time `json:"expires_at"`
}

type ticketResponse struct {
	Status  string      `json:"status"`
	Code    int         `json:"code"`
	Message string      `json:"msg"`
	Data    *ticketData `json:"data,omitempty"`
}

func (h ticketHandler) issue(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Cache-Control", "no-store")
	if r.URL.RawQuery != "" || !emptyBody(r) {
		writeTicketError(w, http.StatusBadRequest, 40000, "invalid request")
		return
	}

	if h.ingressFor == nil {
		writeTicketFailure(w, domain.ErrUnauthenticated)
		return
	}
	verifier := h.ingressFor(r)
	if verifier == nil {
		writeTicketFailure(w, domain.ErrUnauthenticated)
		return
	}
	// Preserve the shared verifier's authorization and dependency errors for REST r1.
	identity, err := verifier.Verify(r.Context())
	if err != nil {
		writeTicketFailure(w, err)
		return
	}
	ticket, err := h.tickets.Issue(r.Context(), identity.Actor)
	if err != nil {
		writeTicketFailure(w, err)
		return
	}
	writeTicketResponse(w, http.StatusOK, ticketResponse{
		Status: "success",
		Code:   20000,
		Data:   &ticketData{Ticket: ticket.Value, ExpiresAt: ticket.ExpiresAt},
	})
}

func emptyBody(r *http.Request) bool {
	if r.ContentLength > 0 {
		return false
	}
	if r.Body == nil {
		return true
	}

	// An unknown-length request can still carry a body. One byte is enough to reject it.
	var first [1]byte
	_, err := io.ReadFull(r.Body, first[:])
	return err == io.EOF
}

func writeTicketFailure(w http.ResponseWriter, err error) {
	switch {
	case errors.Is(err, domain.ErrUnauthenticated):
		writeTicketError(w, http.StatusUnauthorized, 40100, "authentication required")
	case errors.Is(err, domain.ErrForbidden):
		writeTicketError(w, http.StatusForbidden, 40300, "forbidden")
	case errors.Is(err, domain.ErrUnavailable):
		writeTicketError(w, http.StatusServiceUnavailable, 50300, "temporarily unavailable")
	default:
		writeTicketError(w, http.StatusInternalServerError, 50000, "internal error")
	}
}

func writeTicketError(w http.ResponseWriter, status, code int, message string) {
	writeTicketResponse(w, status, ticketResponse{Status: "error", Code: code, Message: message})
}

func writeTicketResponse(w http.ResponseWriter, status int, response ticketResponse) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(response)
}
