package main

import (
	"context"
	"errors"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func TestDisabledProbe(t *testing.T) {
	for _, status := range []int{200, 503, 302} {
		t.Run(http.StatusText(status), func(t *testing.T) {
			server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { w.WriteHeader(status) }))
			defer server.Close()
			err := check(context.Background(), server.Client(), server.URL, func(context.Context) error { return nil })
			if (err == nil) != (status == 200) {
				t.Fatalf("unexpected probe outcome: %v", err)
			}
		})
	}
	called := false
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { called = true }))
	defer server.Close()
	if check(context.Background(), server.Client(), server.URL, func(context.Context) error { return errors.New("wrong schema") }) == nil || called {
		t.Fatal("schema failure did not fail closed")
	}
	ctx, cancel := context.WithTimeout(context.Background(), time.Nanosecond)
	defer cancel()
	if check(ctx, server.Client(), server.URL, func(context.Context) error { return nil }) == nil {
		t.Fatal("expired probe succeeded")
	}
}
