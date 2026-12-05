package grpc

import (
	"context"
	"encoding/json"
	"io"
	"os"
	"path/filepath"
	"testing"
	"time"

	"go-judge-system/pkg/config"
	"go-judge-system/pkg/logger"
	googlegrpc "google.golang.org/grpc"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"
)

func TestAuthoritativeTerminalStatusSurvivesCancellation(t *testing.T) {
	for _, code := range []codes.Code{codes.Internal, codes.Unavailable, codes.DataLoss} {
		t.Run(code.String(), func(t *testing.T) {
			path := filepath.Join(t.TempDir(), "rpc.jsonl")
			log := logger.NewLogger(config.LoggerConfig{Filename: path}, "release")
			ctx, cancel := context.WithCancel(context.Background())
			if code == codes.Internal {
				cancel()
			}
			terminal := status.Error(code, "SHORT_TERMINAL_SENTINEL")
			returned := UnaryClientObservability(log, "executor")(ctx, "/pb.Executor/Exec", nil, nil, nil, func(context.Context, string, any, any, *googlegrpc.ClientConn, ...googlegrpc.CallOption) error {
				cancel()
				return terminal
			})
			if returned != terminal {
				t.Fatal("terminal error changed")
			}
			data, err := os.ReadFile(path)
			if err != nil {
				t.Fatal(err)
			}
			var row map[string]any
			if err := json.Unmarshal(data, &row); err != nil {
				t.Fatal(err)
			}
			if row["grpc_code"] != code.String() || row["level"] != "error" || row["outcome"] != "platform_failure" {
				t.Fatalf("terminal failure downgraded: %v", row)
			}
		})
	}
}

type terminalRaceStream struct {
	googlegrpc.ClientStream
	entered, release chan struct{}
	terminal         error
}

func (s *terminalRaceStream) RecvMsg(any) error { close(s.entered); <-s.release; return s.terminal }

func TestStreamTerminalReadWinsConcurrentCancellation(t *testing.T) {
	for _, terminal := range []error{status.Error(codes.Internal, "SHORT_TERMINAL_SENTINEL"), status.Error(codes.Unavailable, "SHORT_TERMINAL_SENTINEL"), io.EOF} {
		t.Run(status.Code(terminal).String(), func(t *testing.T) {
			path := filepath.Join(t.TempDir(), "stream.jsonl")
			log := logger.NewLogger(config.LoggerConfig{Filename: path}, "release")
			ctx, cancel := context.WithCancel(context.Background())
			defer cancel()
			peer := &terminalRaceStream{entered: make(chan struct{}), release: make(chan struct{}), terminal: terminal}
			stream, err := StreamClientObservability(log, "executor")(ctx, &googlegrpc.StreamDesc{ServerStreams: true}, nil, "/pb.Executor/ExecStream", func(context.Context, *googlegrpc.StreamDesc, *googlegrpc.ClientConn, string, ...googlegrpc.CallOption) (googlegrpc.ClientStream, error) {
				return peer, nil
			})
			if err != nil {
				t.Fatal(err)
			}
			received := make(chan error, 1)
			go func() { received <- stream.RecvMsg(nil) }()
			<-peer.entered
			cancel()
			// Force the cancellation observer to run while a terminal read is active.
			time.Sleep(20 * time.Millisecond)
			close(peer.release)
			if got := <-received; got != terminal {
				t.Fatal("stream result changed")
			}
			data, err := os.ReadFile(path)
			if err != nil {
				t.Fatal(err)
			}
			var row map[string]any
			if err := json.Unmarshal(data, &row); err != nil {
				t.Fatal("missing/duplicate completion", err)
			}
			expected := status.Code(terminal)
			level := "error"
			if terminal == io.EOF {
				expected = codes.OK
				level = "info"
			}
			if row["grpc_code"] != expected.String() || row["level"] != level {
				t.Fatalf("terminal read lost: %v", row)
			}
		})
	}
}

func TestCallerTerminalClassifications(t *testing.T) {
	for _, kind := range []string{"cancelled", "deadline", "success", "remote_deadline"} {
		t.Run(kind, func(t *testing.T) {
			path := filepath.Join(t.TempDir(), "terminal.jsonl")
			log := logger.NewLogger(config.LoggerConfig{Filename: path}, "release")
			ctx := context.Background()
			var terminal error
			expected, level, outcome := codes.OK, "info", "success"
			switch kind {
			case "cancelled":
				cancelled, cancel := context.WithCancel(ctx)
				cancel()
				ctx = cancelled
				terminal = context.Canceled
				expected, outcome = codes.Canceled, "cancelled"
			case "deadline":
				expired, cancel := context.WithDeadline(ctx, time.Now().Add(-time.Second))
				defer cancel()
				ctx = expired
				terminal = context.DeadlineExceeded
				expected, outcome = codes.DeadlineExceeded, "cancelled"
			case "remote_deadline":
				terminal = status.Error(codes.DeadlineExceeded, "SHORT_TERMINAL_SENTINEL")
				expected, level, outcome = codes.DeadlineExceeded, "error", "platform_failure"
			}
			rpcCompletion(ctx, log, "/pb.Executor/Exec", "client", "executor", time.Now(), terminal)
			data, err := os.ReadFile(path)
			if err != nil {
				t.Fatal(err)
			}
			var row map[string]any
			if err := json.Unmarshal(data, &row); err != nil {
				t.Fatal(err)
			}
			if row["grpc_code"] != expected.String() || row["level"] != level || row["outcome"] != outcome {
				t.Fatal(row)
			}
		})
	}
}
