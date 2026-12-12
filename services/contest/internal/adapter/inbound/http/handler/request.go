package handler

import (
	"bytes"
	"encoding/json"
	"io"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"

	"go-judge-system/services/contest/internal/application"
)

const maxBodyBytes = 32 << 10

// DecodeObject reads a single bounded JSON object and rejects unknown fields.
func DecodeObject(c *gin.Context, dst any) error {
	c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, maxBodyBytes)
	decoder := json.NewDecoder(c.Request.Body)

	var object json.RawMessage
	if err := decoder.Decode(&object); err != nil {
		return err
	}
	if object[0] != '{' || decoder.Decode(new(json.RawMessage)) != io.EOF {
		return application.ErrInvalid
	}

	fields := json.NewDecoder(bytes.NewReader(object))
	fields.DisallowUnknownFields()
	return fields.Decode(dst)
}

type PageQuery struct {
	Page int
	Size int
}

func ParsePage(c *gin.Context) (PageQuery, error) {
	page, pageErr := strconv.Atoi(c.DefaultQuery("page", "1"))
	size, sizeErr := strconv.Atoi(c.DefaultQuery("page_size", "20"))
	if pageErr != nil || sizeErr != nil {
		return PageQuery{}, application.ErrInvalid
	}
	return PageQuery{Page: page, Size: size}, nil
}
