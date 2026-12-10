package container

import (
	"context"
	"errors"
	"net/http"
)

// App only exposes process-local health after owning schema checks. No feature router or worker exists here.
type App struct {
	Config Config
	Server *http.Server
}

func New(ctx context.Context, cfg Config, verifySchema func(context.Context) error) (*App, error) {
	if e := cfg.Validate(); e != nil {
		return nil, e
	}
	if verifySchema == nil {
		return nil, errors.New("owning schema gate required")
	}
	if e := verifySchema(ctx); e != nil {
		return nil, e
	}
	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Cache-Control", "no-store")
		w.WriteHeader(http.StatusOK)
	})
	return &App{Config: cfg, Server: &http.Server{Addr: cfg.ListenAddress, Handler: mux, ReadHeaderTimeout: cfg.ShutdownTimeout, ReadTimeout: cfg.ShutdownTimeout, WriteTimeout: cfg.ShutdownTimeout, IdleTimeout: cfg.ShutdownTimeout}}, nil
}
func (a *App) Close(ctx context.Context) error {
	bounded, cancel := context.WithTimeout(ctx, a.Config.ShutdownTimeout)
	defer cancel()
	err := a.Server.Shutdown(bounded)
	if err != nil {
		_ = a.Server.Close()
	}
	return err
}
