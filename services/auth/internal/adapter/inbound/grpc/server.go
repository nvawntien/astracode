package grpc

import (
	"fmt"
	"net"

	"go-judge-system/pkg/config"
	sharedgrpc "go-judge-system/pkg/grpc"
	authv1 "go-judge-system/pkg/pb/auth/v1"

	"go.uber.org/zap"
	googlegrpc "google.golang.org/grpc"
)

type Server struct {
	server  *googlegrpc.Server
	address string
}

func NewServer(cfg config.ServerConfig, publicUserServer *PublicUserServer, log *zap.Logger) *Server {
	grpcServer := sharedgrpc.NewServer(
		sharedgrpc.WithUnaryServerInterceptor(sharedgrpc.UnaryServerObservability(log, "auth-service")),
		sharedgrpc.WithStreamServerInterceptor(sharedgrpc.StreamServerObservability(log, "auth-service")),
	)
	authv1.RegisterPublicUserServiceServer(grpcServer, publicUserServer)
	return &Server{server: grpcServer, address: cfg.ListenAddress(cfg.GRPCPort)}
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

func (s *Server) Stop() {
	s.server.GracefulStop()
}
