package grpc

import (
	"fmt"
	"net"

	"go-judge-system/pkg/config"
	sharedgrpc "go-judge-system/pkg/grpc"
	problemv1 "go-judge-system/pkg/pb/problem/v1"

	"go.uber.org/zap"
	googlegrpc "google.golang.org/grpc"
)

type Server struct {
	server  *googlegrpc.Server
	address string
}

func NewServer(cfg config.ServerConfig, problemServer *ProblemServer, log *zap.Logger) *Server {
	grpcServer := sharedgrpc.NewServer(
		sharedgrpc.WithUnaryServerInterceptor(sharedgrpc.UnaryServerObservability(log, "problem-service")),
		sharedgrpc.WithStreamServerInterceptor(sharedgrpc.StreamServerObservability(log, "problem-service")),
	)
	problemv1.RegisterProblemServiceServer(grpcServer, problemServer)

	return &Server{
		server:  grpcServer,
		address: cfg.ListenAddress(cfg.GRPCPort),
	}
}

func (s *Server) Start() error {
	listener, err := net.Listen("tcp", s.address)
	if err != nil {
		return fmt.Errorf("listen for gRPC on %s: %w", s.address, err)
	}

	if err := s.server.Serve(listener); err != nil {
		return fmt.Errorf("serve gRPC on %s: %w", s.address, err)
	}

	return nil
}
