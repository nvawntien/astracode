// Healthcheck is an exec probe for the disabled loopback Foundation, not a public API.
package main

import (
	"context"
	"encoding/json"
	"errors"
	"net/http"
	"os"
	"time"

	"go-judge-system/services/notification/internal/adapter/outbound/persistence/postgres"
)

func check(ctx context.Context, client *http.Client, url string, schema func(context.Context) error) error {
	if err := schema(ctx); err != nil {
		return err
	}
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
	if err != nil {
		return err
	}
	res, err := client.Do(req)
	if err != nil {
		return err
	}
	defer res.Body.Close()
	if res.StatusCode != http.StatusOK {
		return errors.New("Foundation health unavailable")
	}
	return nil
}
func main() {
	ctx, cancel := context.WithTimeout(context.Background(), 4*time.Second)
	defer cancel()
	schema := func(ctx context.Context) error {
		if os.Getenv("NOTIFICATION_DATABASE_URL") == "" || os.Getenv("NOTIFICATION_ENABLE_FEATURES") != "" {
			return errors.New("disabled configuration required")
		}
		pool, err := postgres.OpenRuntime(ctx, os.Getenv("NOTIFICATION_DATABASE_URL"))
		if err == nil {
			pool.Close()
		}
		return err
	}
	client := &http.Client{Timeout: 2 * time.Second, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
	if check(ctx, client, "http://127.0.0.1:8084/healthz", schema) != nil {
		os.Exit(1)
	}
	if len(os.Args) > 1 {
		if len(os.Args) != 2 || os.Args[1] != "--snapshot" {
			os.Exit(1)
		}
		pool, err := postgres.OpenRuntime(ctx, os.Getenv("NOTIFICATION_DATABASE_URL"))
		if err != nil {
			os.Exit(1)
		}
		defer pool.Close()
		result, err := snapshot(ctx, pool)
		if err != nil {
			os.Exit(1)
		}
		if json.NewEncoder(os.Stdout).Encode(result) != nil {
			os.Exit(1)
		}
	}
}
