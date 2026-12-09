package main

import (
	"context"
	"errors"
	"go-judge-system/services/notification/internal/adapter/outbound/persistence/postgres"
	"go-judge-system/services/notification/internal/container"
	"log"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"
)

func main() {
	if os.Getenv("NOTIFICATION_DATABASE_URL") == "" || os.Getenv("NOTIFICATION_ENABLE_FEATURES") != "" {
		log.Fatal("Notification Foundation requires owning runtime database and disabled business capabilities")
	}
	ctx, cancel := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer cancel()
	startup, stop := context.WithTimeout(ctx, 5*time.Second)
	pool, err := postgres.OpenRuntime(startup, os.Getenv("NOTIFICATION_DATABASE_URL"))
	stop()
	if err != nil {
		log.Fatal("Notification owning schema/runtime-role readiness failed")
	}
	defer pool.Close()
	startup, stop = context.WithTimeout(ctx, 5*time.Second)
	app, err := container.New(startup, container.DefaultConfig(), func(c context.Context) error { return postgres.VerifySchema(c, pool) })
	stop()
	if err != nil {
		log.Fatal("Notification disabled composition failed")
	}
	done := make(chan error, 1)
	go func() { done <- app.Server.ListenAndServe() }()
	select {
	case <-ctx.Done():
		if app.Close(context.Background()) != nil {
			log.Print("Notification bounded shutdown forced connection close")
		}
		<-done
	case err = <-done:
		if !errors.Is(err, http.ErrServerClosed) {
			log.Print("Notification listener failed")
		}
	}
}
