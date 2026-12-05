package http

import (
	"context"
	"net"
	"net/http"
	"sync"

	pkgmiddleware "go-judge-system/pkg/middleware"
	"go-judge-system/services/submission/internal/adapter/inbound/http/handler"

	"github.com/gin-gonic/gin"
	"go.uber.org/zap"
)

type Router struct {
	ready          chan struct{}
	readyOnce      sync.Once
	engine         *gin.Engine
	userHandler    *handler.UserHandler
	adminHandler   *handler.AdminHandler
	authMiddleware gin.HandlerFunc
	server         *http.Server
}

func NewRouter(
	userHandler *handler.UserHandler,
	adminHandler *handler.AdminHandler,
	authMiddleware gin.HandlerFunc,
	logger *zap.Logger,
) *Router {
	engine := gin.New()
	engine.Use(pkgmiddleware.NewRequestMetadataMiddleware())
	engine.Use(pkgmiddleware.UnifiedLogger(logger))
	engine.Use(pkgmiddleware.Recovery(logger))

	return &Router{
		ready:          make(chan struct{}),
		engine:         engine,
		userHandler:    userHandler,
		adminHandler:   adminHandler,
		authMiddleware: authMiddleware,
	}
}

func (r *Router) SetupRoutes() {
	r.engine.GET("/health", func(c *gin.Context) {
		c.JSON(200, gin.H{"status": "ok"})
	})

	v1 := r.engine.Group("/api/v1")
	v1.POST("/submissions", r.authMiddleware, r.userHandler.CreateSubmission.Handle)
	v1.POST("/submissions/run", r.authMiddleware, r.userHandler.RunCode.Handle)
	v1.POST("/submissions/:submission_id/events/ticket", r.authMiddleware, r.userHandler.IssueStreamTicket.Handle)
	v1.GET("/submissions/:submission_id", r.authMiddleware, r.userHandler.GetSubmission.Handle)
	v1.GET("/me/submissions", r.authMiddleware, r.userHandler.ListMySubmissions.Handle)
	v1.GET("/me/profile-stats", r.authMiddleware, r.userHandler.GetMyProfileStats.Handle)
	v1.GET("/users/:username/profile-stats", r.userHandler.GetPublicProfileStats.Handle)
	v1.GET("/admin/submissions", r.authMiddleware, r.adminHandler.ListSubmissions.Handle)
	v1.GET("/admin/submissions/:submission_id", r.authMiddleware, r.adminHandler.GetSubmissionDetail.Handle)
	if r.adminHandler.RejudgeSubmission != nil {
		v1.POST("/admin/submissions/:submission_id/rejudge", r.authMiddleware, r.adminHandler.RejudgeSubmission.Handle)
	}

	r.engine.GET("/events/submissions/:submission_id", r.userHandler.SubmissionEvents.Handle)
}

func (r *Router) Start(address string) error {
	r.server = &http.Server{
		Addr:    address,
		Handler: r.engine,
	}

	listener, err := net.Listen("tcp", address)
	if err != nil {
		return err
	}
	r.readyOnce.Do(func() {
		if r.ready != nil {
			close(r.ready)
		}
	})
	return r.server.Serve(listener)
}

func (r *Router) Shutdown(ctx context.Context) error {
	if r.server == nil {
		return nil
	}
	return r.server.Shutdown(ctx)
}

func (r *Router) Ready() <-chan struct{} { return r.ready }
