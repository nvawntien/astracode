// Package handler maps Learning HTTP requests and responses to application use cases.
package handler

import (
	"go-judge-system/services/learning/internal/application"
	"time"
)

type Handler struct {
	svc *application.Service
	now func() time.Time
}

// New preserves an injectable clock sampled by the application after its transaction lock.
func New(svc *application.Service, now func() time.Time) *Handler {
	if svc == nil || now == nil {
		panic("learning HTTP requires service and clock")
	}
	return &Handler{svc: svc, now: now}
}
