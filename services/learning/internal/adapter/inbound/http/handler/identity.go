package handler

import (
	"github.com/gin-gonic/gin"
	"go-judge-system/pkg/auth"
	"go-judge-system/pkg/rbac"
	"go-judge-system/pkg/response"
	"go-judge-system/services/learning/internal/application"
	"strings"
)

const actorKey = "learning.actor"

// RequireClaims consumes verified claims without trusting inbound identity headers.
func RequireClaims(staff bool) gin.HandlerFunc {
	return func(c *gin.Context) {
		claims, ok := auth.GetClaims(c)
		if !ok || strings.TrimSpace(claims.UserID) == "" {
			response.Error(c, response.CodeUnauthorized, "authentication required")
			return
		}
		role, ok := rbac.ParseRole(string(claims.Role))
		if !ok || (staff && role != rbac.RoleModerator && role != rbac.RoleAdmin) {
			response.Error(c, response.CodeForbidden, "operation forbidden")
			return
		}
		c.Set(actorKey, application.Actor{UserID: claims.UserID, Role: role, PremiumUntil: claims.PremiumUntil})
		c.Next()
	}
}
func actor(c *gin.Context, private bool) application.Actor {
	if !private {
		return application.Actor{}
	}
	return c.MustGet(actorKey).(application.Actor)
}
