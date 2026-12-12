package main

import (
	"context"
	"errors"
	"io"
	"net/http"
	"strings"
	"testing"
)

type canceledSuccessTransport struct{ cancel context.CancelFunc }

func (rt canceledSuccessTransport) RoundTrip(req *http.Request) (*http.Response, error) {
	rt.cancel()
	return &http.Response{StatusCode: http.StatusOK, Header: make(http.Header), Body: io.NopCloser(strings.NewReader("")), Request: req}, nil
}

func TestCheckRejectsSuccessAfterCancellation(t *testing.T) {
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	client := &http.Client{Transport: canceledSuccessTransport{cancel: cancel}}
	err := check(ctx, client, "https://notification-service/healthz", func(context.Context) error { return nil })
	if !errors.Is(err, context.Canceled) {
		t.Fatalf("canceled successful response must fail closed: %v", err)
	}
}
