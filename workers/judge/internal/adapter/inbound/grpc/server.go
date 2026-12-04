package grpc

import (
	"fmt"
	"net"

	"go-judge-system/pkg/config"
	sharedgrpc "go-judge-system/pkg/grpc"
	judgev1 "go-judge-system/pkg/pb/judge/v1"

	"go.uber.org/zap"
	googlegrpc "google.golang.org/grpc"
)

type Server struct {
	server  *googlegrpc.Server
	address string
}

func NewServer(cfg config.ServerConfig, judgeServer *JudgeServer, log *zap.Logger) *Server {
	grpcServer := sharedgrpc.NewServer(
		sharedgrpc.WithUnaryServerInterceptor(sharedgrpc.UnaryServerObservability(log, "judge-worker")),
		sharedgrpc.WithStreamServerInterceptor(sharedgrpc.StreamServerObservability(log, "judge-worker")),
	)
	judgev1.RegisterJudgeServiceServer(grpcServer, judgeServer)

	return &Server{
		server:  grpcServer,
		address: fmt.Sprintf(":%d", cfg.GRPCPort),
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

func (s *Server) Stop() {
	if s != nil && s.server != nil {
		s.server.GracefulStop()
	}
}
