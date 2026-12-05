package grpc

import (
	"fmt"
	"net"
	"sync"

	"go-judge-system/pkg/config"
	sharedgrpc "go-judge-system/pkg/grpc"
	"go-judge-system/pkg/metrics"
	problemv1 "go-judge-system/pkg/pb/problem/v1"

	"go.uber.org/zap"
	googlegrpc "google.golang.org/grpc"
)

type Server struct {
	ready     chan struct{}
	readyOnce sync.Once
	server    *googlegrpc.Server
	address   string
}

func NewServer(cfg config.ServerConfig, problemServer *ProblemServer, log *zap.Logger) *Server {
	return NewServerWithMetrics(cfg, problemServer, log, nil)
}

func NewServerWithMetrics(cfg config.ServerConfig, problemServer *ProblemServer, log *zap.Logger, registry *metrics.Registry) *Server {
	grpcServer := sharedgrpc.NewServer(
		sharedgrpc.WithUnaryServerInterceptor(sharedgrpc.UnaryServerObservability(log, "problem-service", registry)),
		sharedgrpc.WithStreamServerInterceptor(sharedgrpc.StreamServerObservability(log, "problem-service", registry)),
	)
	problemv1.RegisterProblemServiceServer(grpcServer, problemServer)

	return &Server{ready: make(chan struct{}),
		server:  grpcServer,
		address: cfg.ListenAddress(cfg.GRPCPort),
	}
}

func (s *Server) Start() error {
	listener, err := net.Listen("tcp", s.address)
	if err != nil {
		return fmt.Errorf("listen for gRPC on %s: %w", s.address, err)
	}

	s.readyOnce.Do(func() {
		if s.ready != nil {
			close(s.ready)
		}
	})
	if err := s.server.Serve(listener); err != nil {
		return fmt.Errorf("serve gRPC on %s: %w", s.address, err)
	}

	return nil
}

func (s *Server) Ready() <-chan struct{} { return s.ready }

func (s *Server) Stop() { s.server.GracefulStop() }
