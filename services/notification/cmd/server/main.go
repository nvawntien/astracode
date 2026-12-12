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
	if os.Getenv("NOTIFICATION_DATABASE_URL") == "" || (os.Getenv("NOTIFICATION_ENABLE_FEATURES") != "" && os.Getenv("NOTIFICATION_ENABLE_FEATURES") != "inbox,realtime") {
		log.Fatal("Notification requires owning runtime database and supported feature selection")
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
	var app *container.App
	var cleanup func()
	if os.Getenv("NOTIFICATION_ENABLE_FEATURES") == "inbox,realtime" {
		app, cleanup, err = minimumRuntime(ctx, pool)
	} else {
		app, err = container.New(startup, container.DefaultConfig(), func(c context.Context) error { return postgres.VerifySchema(c, pool) })
	}
	if cleanup != nil {
		defer cleanup()
	}
	stop()
	if err != nil {
		log.Fatal("Notification composition failed")
	}
	defer app.Close(context.Background())
	done := make(chan error, 1)
	go func() {
		if app.Server.TLSConfig != nil {
			done <- app.Server.ListenAndServeTLS("", "")
			return
		}
		done <- app.Server.ListenAndServe()
	}()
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
