package container

import (
	"context"
	"crypto/tls"
	"crypto/x509"
	"testing"

	"github.com/jackc/pgx/v5/pgxpool"
	"go-judge-system/services/notification/internal/domain/auth"
	"go-judge-system/services/notification/internal/testkit"
)

func TestMinimumRuntimeRejectsMissingTrustBeforeStorageAccess(t *testing.T) {
	tickets, err := auth.NewTickets(make([]byte, 32), "astracode/notification-service", "test")
	if err != nil {
		t.Fatal(err)
	}
	secure := &tls.Config{MinVersion: tls.VersionTLS12, ClientAuth: tls.RequireAndVerifyClientCert, ClientCAs: x509.NewCertPool(), Certificates: []tls.Certificate{{}}}
	for _, tc := range []struct {
		name        string
		transport   *tls.Config
		uri, origin string
	}{
		{"plaintext", nil, "spiffe://astracode/gateway", "https://example.test"},
		{"unverified-peer", &tls.Config{MinVersion: tls.VersionTLS12}, "spiffe://astracode/gateway", "https://example.test"},
		{"missing-identity", secure, "", "https://example.test"},
		{"insecure-origin", secure, "spiffe://astracode/gateway", "http://example.test"},
		{"wildcard-origin", secure, "spiffe://astracode/gateway", "*"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			// A zero pool deliberately panics if the constructor reaches SQL before rejecting trust.
			if _, err := NewRuntime(context.Background(), ":8084", tc.uri, tc.origin, &pgxpool.Pool{}, new(testkit.Revocations), tickets, tc.transport); err == nil {
				t.Fatal("insecure runtime accepted")
			}
		})
	}
}
