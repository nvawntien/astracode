package handler

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"github.com/gin-gonic/gin"
	"go-judge-system/pkg/response"
	"go-judge-system/services/learning/internal/application"
	"go-judge-system/services/learning/internal/domain"
	"io"
	"mime"
	stdhttp "net/http"
)

const bodyLimit = 1 << 20

func finish(c *gin.Context, code int, data any, err error) {
	if contextErr := c.Request.Context().Err(); contextErr != nil {
		err = contextErr
	}
	if err == nil {
		response.Success(c, code, data)
		return
	}
	switch {
	case errors.Is(err, context.DeadlineExceeded):
		response.Error(c, response.CodeGatewayTimeout, "learning request timed out")
	case errors.Is(err, context.Canceled):
		response.Error(c, response.CodeServiceUnavailable, "learning request unavailable")
	case errors.Is(err, domain.ErrInvalid):
		response.Error(c, response.CodeBadRequest, "invalid learning request")
	case errors.Is(err, application.ErrNotFound):
		response.Error(c, response.CodeNotFound, "learning content not found")
	case errors.Is(err, application.ErrForbidden):
		response.Error(c, response.CodeForbidden, "operation forbidden")
	case errors.Is(err, application.ErrLocked), errors.Is(err, application.ErrConflict):
		response.Error(c, response.CodeConflict, "learning operation conflicts with current state")
	default:
		response.Error(c, response.CodeInternalServer, "learning request failed")
	}
}
func decode(c *gin.Context, dst any) bool {
	media, _, err := mime.ParseMediaType(c.GetHeader("Content-Type"))
	if err != nil || media != "application/json" {
		response.Error(c, response.CodeBadRequest, "application/json required")
		return false
	}
	raw, err := io.ReadAll(stdhttp.MaxBytesReader(c.Writer, c.Request.Body, bodyLimit))
	if err != nil {
		var tooLarge *stdhttp.MaxBytesError
		if errors.As(err, &tooLarge) {
			response.Error(c, response.CodePayloadTooLarge, "request body exceeds 1 MiB")
		} else {
			response.Error(c, response.CodeBadRequest, "invalid JSON body")
		}
		return false
	}
	raw = bytes.TrimSpace(raw)
	if len(raw) == 0 || raw[0] != '{' {
		response.Error(c, response.CodeBadRequest, "JSON object required")
		return false
	}
	dec := json.NewDecoder(bytes.NewReader(raw))
	dec.DisallowUnknownFields()
	if err = dec.Decode(dst); err == nil {
		var extra any
		err = dec.Decode(&extra)
		if err == io.EOF {
			return true
		}
	}
	response.Error(c, response.CodeBadRequest, "invalid JSON body")
	return false
}
