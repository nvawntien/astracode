package problem

import (
	"go-judge-system/pkg/contenttrack"
	"go-judge-system/pkg/response"
	inbound "go-judge-system/services/problem/internal/application/port/inbound/user"

	"github.com/gin-gonic/gin"
)

type ListMyProblemsHandler struct {
	uc inbound.ListMyProblemsUseCase
}

func NewListMyProblemsHandler(uc inbound.ListMyProblemsUseCase) *ListMyProblemsHandler {
	return &ListMyProblemsHandler{uc: uc}
}

func (h *ListMyProblemsHandler) Handle(c *gin.Context) {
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
