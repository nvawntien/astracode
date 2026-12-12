// Package http registers Learning HTTP routes and middleware.
package http

import (
	"time"

	"github.com/gin-gonic/gin"
	pkgmiddleware "go-judge-system/pkg/middleware"
	"go-judge-system/services/learning/internal/adapter/inbound/http/handler"
	"go-judge-system/services/learning/internal/application"
	"go.uber.org/zap"
)

// NewRouter requires verified gateway authentication middleware for private routes.
// Public handlers always use Guest, regardless of preexisting claims or headers.
func NewRouter(svc *application.Service, private gin.HandlerFunc) *gin.Engine {
	return NewRouterWithLogger(svc, private, zap.NewNop())
}

// NewRouterWithLogger installs the shared metadata, completion logger and recovery stack.
func NewRouterWithLogger(svc *application.Service, private gin.HandlerFunc, log *zap.Logger) *gin.Engine {
	return newRouterWithLogger(svc, private, time.Now, log)
}
func newRouter(svc *application.Service, private gin.HandlerFunc, now func() time.Time) *gin.Engine {
	return newRouterWithLogger(svc, private, now, zap.NewNop())
}
func newRouterWithLogger(svc *application.Service, private gin.HandlerFunc, now func() time.Time, log *zap.Logger) *gin.Engine {
	if svc == nil || private == nil || log == nil {
		panic("learning HTTP requires service, verified private middleware and logger")
	}
	h := handler.New(svc, now)
	r := gin.New()
	r.Use(pkgmiddleware.NewRequestMetadataMiddleware())
	r.Use(pkgmiddleware.UnifiedLogger(log))
	r.Use(pkgmiddleware.Recovery(log))
	r.Use(requestBudget())
	public := r.Group("/api/v1/learning/roadmaps")
	public.GET("", h.Catalog(false))
	public.GET("/:id", h.Read(false, false))
	public.GET("/:id/nodes/:node", h.Read(false, true))
	me := r.Group("/api/v1/me/learning", private, handler.RequireClaims(false))
	me.GET("/roadmaps", h.Catalog(true))
	me.GET("/roadmaps/:id", h.Read(true, false))
	me.GET("/roadmaps/:id/nodes/:node", h.Read(true, true))
	me.GET("/continue", h.ContinueLearning)
	me.PUT("/roadmaps/:id/follow", h.Follow)
	me.POST("/roadmaps/:id/nodes/:node/reading", h.MarkReading)
	admin := r.Group("/api/v1/admin/learning", private, handler.RequireClaims(true))
	admin.GET("/templates", h.Templates)
	admin.POST("/roadmaps", h.Save(false))
	admin.GET("/roadmaps/:id", h.Definition)
	admin.PUT("/roadmaps/:id", h.Save(true))
	return r
}
