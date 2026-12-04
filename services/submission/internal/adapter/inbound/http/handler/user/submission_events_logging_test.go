package user

import (
	"context"
	"github.com/gin-gonic/gin"
	"go-judge-system/pkg/config"
	"go-judge-system/pkg/middleware"
	"go-judge-system/services/submission/internal/domain/entity"
	"go.uber.org/zap"
	"go.uber.org/zap/zaptest/observer"
	"net/http/httptest"
	"testing"
	"time"
)

func TestSubmissionEventsLifecycleUsesActualHandler(t *testing.T) {
	for _, terminal := range []bool{false, true} {
		t.Run(map[bool]string{false: "cancelled", true: "terminal"}[terminal], func(t *testing.T) {
			gin.SetMode(gin.TestMode)
			core, entries := observer.New(zap.DebugLevel)
			log := zap.New(core)
			status := entity.StatusJudging
			if terminal {
				status = entity.StatusAccepted
			}
			repo := &fakeEventsSnapshotRepository{snapshot: &entity.SubmissionStreamSnapshot{SubmissionID: 77, UserID: "owner", AttemptID: "attempt-1", Status: status}}
			tickets := &fakeEventsTicketService{claims: entity.SubmissionStreamTicketClaims{Purpose: entity.SubmissionStreamTicketPurpose, UserID: "owner", SubmissionID: 77}}
			// Cancellation occurs on the first flush after snapshot retrieval.
			ctx, cancel := context.WithCancel(context.Background())
			defer cancel()
			handler := NewSubmissionEventsHandler(repo, tickets, newFakeEventsHub(), config.SSEConfig{HeartbeatInterval: time.Hour}, log)
			router := gin.New()
			router.Use(middleware.UnifiedLogger(log), middleware.Recovery(log))
			router.GET("/events/:submission_id", handler.Handle)
			recorder := httptest.NewRecorder()
			writer := &cancelOnFlush{ResponseRecorder: recorder, cancel: cancel}
			router.ServeHTTP(writer, httptest.NewRequest("GET", "/events/77?ticket=SENSITIVE_SENTINEL", nil).WithContext(ctx))
			if !recorder.Flushed {
				t.Fatal("stream did not flush")
			}
			records := entries.All()
			if len(records) != 2 {
				t.Fatalf("records %v", records)
			}
			if records[0].ContextMap()["event"] != "sse.connection.opened" {
				t.Fatal(records[0])
			}
			fields := records[1].ContextMap()
			want := "cancelled"
			if terminal {
				want = "terminal"
			}
			if fields["event"] != "sse.connection.closed" || fields["outcome"] != want {
				t.Fatal(fields)
			}
		})
	}
}

type cancelOnFlush struct {
	*httptest.ResponseRecorder
	cancel context.CancelFunc
}

func (w *cancelOnFlush) Flush() { w.ResponseRecorder.Flush(); w.cancel() }
