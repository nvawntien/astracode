package problem

import (
	"go-judge-system/pkg/contenttrack"
	"go-judge-system/pkg/response"
	inbound "go-judge-system/services/problem/internal/application/port/inbound/admin"

	"github.com/gin-gonic/gin"
)

type ListProblemsHandler struct {
	uc inbound.ListProblemsUseCase
}

func NewListProblemsHandler(uc inbound.ListProblemsUseCase) *ListProblemsHandler {
	return &ListProblemsHandler{uc: uc}
}

func (h *ListProblemsHandler) Handle(c *gin.Context) {
	if values, present := c.Request.URL.Query()["track"]; present {
		if len(values) != 1 {
			response.HandleError(c, response.NewAppError(response.CodeBadRequest, "invalid track", nil))
			return
		}
		if _, ok := contenttrack.Parse(values[0]); !ok {
			response.HandleError(c, response.NewAppError(response.CodeBadRequest, "invalid track", nil))
			return
		}
	}

	response.HandleWithQueryAndClaims(c, h.uc.Execute, response.CodeSuccess)
}
