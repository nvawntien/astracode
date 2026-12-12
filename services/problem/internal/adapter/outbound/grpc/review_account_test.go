package grpc

import (
	"context"
	"crypto/tls"
	"crypto/x509"
	"errors"
	"github.com/google/uuid"
	authv1 "go-judge-system/pkg/pb/auth/v1"
	"go-judge-system/services/problem/internal/application/port/outbound"
	"go-judge-system/services/problem/internal/domain/reviewlifecycle"
	googlegrpc "google.golang.org/grpc"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"
	"google.golang.org/protobuf/proto"
	"google.golang.org/protobuf/types/known/timestamppb"
	"strings"
	"testing"
	"time"
)

type reviewRPC func(context.Context, *authv1.ReviewAccountRequest) (*authv1.ReviewAccountResponse, error)

func (f reviewRPC) ObserveAccount(c context.Context, r *authv1.ReviewAccountRequest, _ ...googlegrpc.CallOption) (*authv1.ReviewAccountResponse, error) {
	return f(c, r)
}
func authorityReq() outbound.ReviewAuthorityRequest {
	return outbound.ReviewAuthorityRequest{RequestID: uuid.NewString(), AuthorID: uuid.NewString(), ReviewID: uuid.NewString(), RevisionID: uuid.NewString(), Purpose: outbound.ReviewAdmissionPurpose}
}
func TestAuthReviewAccountBindingAndTime(t *testing.T) {
	req := authorityReq()
	stamp := time.Date(2026, 12, 12, 5, 0, 0, 123456789, time.UTC)
	calls := 0
	a := &AuthReviewAccount{client: reviewRPC(func(_ context.Context, r *authv1.ReviewAccountRequest) (*authv1.ReviewAccountResponse, error) {
		calls++
		return &authv1.ReviewAccountResponse{OriginalRequest: r, Eligible: calls == 1, ObservedAt: timestamppb.New(stamp)}, nil
	})}
	for _, want := range []bool{true, false} {
		r, e := a.ObserveAccount(t.Context(), req)
		if e != nil || r.Request != req || r.Eligible != want || r.ObservedAt != stamp {
			t.Fatal("observation changed")
		}
	}
	if calls != 2 {
		t.Fatal("cached authority")
	}
}
func TestAuthReviewAccountRejectsFailedOrMismatchedObservation(t *testing.T) {
	for _, name := range []string{"nil", "request", "author", "review", "revision", "purpose", "noncanonical", "time missing", "time zero", "time range", "nanos", "unavailable", "denied"} {
		t.Run(name, func(t *testing.T) {
			a := &AuthReviewAccount{client: reviewRPC(func(_ context.Context, r *authv1.ReviewAccountRequest) (*authv1.ReviewAccountResponse, error) {
				response := &authv1.ReviewAccountResponse{OriginalRequest: proto.Clone(r).(*authv1.ReviewAccountRequest), ObservedAt: timestamppb.Now()}
				switch name {
				case "nil":
					return nil, nil
				case "request":
					response.OriginalRequest.RequestId = uuid.NewString()
				case "author":
					response.OriginalRequest.AuthorId = uuid.NewString()
				case "review":
					response.OriginalRequest.ReviewId = uuid.NewString()
				case "revision":
					response.OriginalRequest.RevisionId = uuid.NewString()
				case "purpose":
					response.OriginalRequest.Purpose = "other"
				case "noncanonical":
					response.OriginalRequest.AuthorId = strings.ToUpper(r.AuthorId)
				case "time missing":
					response.ObservedAt = nil
				case "time zero":
					response.ObservedAt = timestamppb.New(time.Time{})
				case "time range":
					response.ObservedAt.Seconds = 253402300800
				case "nanos":
					response.ObservedAt.Nanos = -1
				case "unavailable":
					return nil, errors.New("private-cause")
				case "denied":
					return nil, status.Error(codes.PermissionDenied, "private-cause")
				}
				return response, nil
			})}
			r, e := a.ObserveAccount(t.Context(), authorityReq())
			if e != reviewlifecycle.ErrUnavailable || r != (outbound.ReviewAccountObservation{}) {
				t.Fatal("failure became authoritative denial")
			}
		})
	}
}
func TestAuthReviewAccountInvalidInputAndTLS(t *testing.T) {
	a := &AuthReviewAccount{client: reviewRPC(func(context.Context, *authv1.ReviewAccountRequest) (*authv1.ReviewAccountResponse, error) {
		t.Fatal("invalid input called authority")
		return nil, nil
	})}
	for _, edit := range []func(*outbound.ReviewAuthorityRequest){func(r *outbound.ReviewAuthorityRequest) { r.RequestID = "" }, func(r *outbound.ReviewAuthorityRequest) { r.AuthorID = uuid.Nil.String() }, func(r *outbound.ReviewAuthorityRequest) { r.ReviewID = "bad" }, func(r *outbound.ReviewAuthorityRequest) { r.RevisionID = "urn:uuid:" + r.RevisionID }, func(r *outbound.ReviewAuthorityRequest) { r.Purpose = "other" }} {
		req := authorityReq()
		edit(&req)
		if _, e := a.ObserveAccount(t.Context(), req); e != reviewlifecycle.ErrUnavailable {
			t.Fatal("invalid binding accepted")
		}
	}
	for _, cfg := range []*tls.Config{nil, {}, {InsecureSkipVerify: true}, {RootCAs: x509.NewCertPool(), ServerName: "auth.test"}, {RootCAs: x509.NewCertPool(), ServerName: "auth.test", Certificates: []tls.Certificate{{}}, MinVersion: tls.VersionTLS13, MaxVersion: tls.VersionTLS12}} {
		if a, e := NewAuthReviewAccount("auth.test:443", cfg); a != nil || e != reviewlifecycle.ErrUnavailable {
			t.Fatal("insecure configuration accepted")
		}
	}
}
func TestAuthReviewAccountCancellationAndBudget(t *testing.T) {
	for _, earlier := range []bool{false, true} {
		t.Run(map[bool]string{false: "two seconds", true: "earlier"}[earlier], func(t *testing.T) {
			ctx := context.Background()
			if earlier {
				var cancel context.CancelFunc
				ctx, cancel = context.WithTimeout(ctx, 20*time.Millisecond)
				defer cancel()
			}
			a := &AuthReviewAccount{client: reviewRPC(func(c context.Context, r *authv1.ReviewAccountRequest) (*authv1.ReviewAccountResponse, error) {
				d, ok := c.Deadline()
				if !ok || time.Until(d) > 2*time.Second {
					t.Fatal("unbounded RPC")
				}
				if p, ok := ctx.Deadline(); ok && d.After(p) {
					t.Fatal("extended caller budget")
				}
				<-c.Done()
				return &authv1.ReviewAccountResponse{OriginalRequest: r, ObservedAt: timestamppb.Now()}, nil
			})}
			r, e := a.ObserveAccount(ctx, authorityReq())
			if !errors.Is(e, context.DeadlineExceeded) || r != (outbound.ReviewAccountObservation{}) {
				t.Fatal("late success accepted")
			}
		})
	}
	ctx, cancel := context.WithCancel(context.Background())
	a := &AuthReviewAccount{client: reviewRPC(func(_ context.Context, r *authv1.ReviewAccountRequest) (*authv1.ReviewAccountResponse, error) {
		cancel()
		return &authv1.ReviewAccountResponse{OriginalRequest: r, ObservedAt: timestamppb.Now()}, nil
	})}
	r, e := a.ObserveAccount(ctx, authorityReq())
	if !errors.Is(e, context.Canceled) || r != (outbound.ReviewAccountObservation{}) {
		t.Fatal("canceled success accepted")
	}
}
