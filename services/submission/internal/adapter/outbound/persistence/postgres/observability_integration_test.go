package postgres

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"net/http/httptest"
	"os"
	"os/exec"
	"path/filepath"
	"strconv"
	"strings"
	"testing"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/google/uuid"
	"go-judge-system/pkg/auth"
	"go-judge-system/pkg/config"
	"go-judge-system/pkg/database"
	pkgjudge "go-judge-system/pkg/judge"
	sharedkafka "go-judge-system/pkg/kafka"
	"go-judge-system/pkg/logger"
	"go-judge-system/pkg/middleware"
	"go-judge-system/pkg/rbac"
	"go-judge-system/pkg/requestctx"
	"go-judge-system/pkg/schema"
	createhandler "go-judge-system/services/submission/internal/adapter/inbound/http/handler/user"
	resultin "go-judge-system/services/submission/internal/adapter/inbound/kafka"
	jobout "go-judge-system/services/submission/internal/adapter/outbound/judge"
	outboxrelay "go-judge-system/services/submission/internal/adapter/outbound/outbox"
	"go-judge-system/services/submission/internal/application/dto"
	"go-judge-system/services/submission/internal/application/port/outbound"
	adminuc "go-judge-system/services/submission/internal/application/usecase/admin"
	resultuc "go-judge-system/services/submission/internal/application/usecase/result"
	useruc "go-judge-system/services/submission/internal/application/usecase/user"
	"go-judge-system/services/submission/internal/domain/entity"
)

func TestObservabilityDurablePostgresFlow(t *testing.T) {
	portText, broker := os.Getenv("ASTRACODE_OBSERVABILITY_TEST_PGPORT"), os.Getenv("M014_DURABLE_KAFKA")
	if portText == "" || broker == "" {
		t.Skip("requires scripts/test-observability-durable.sh")
	}
	port, err := strconv.Atoi(portText)
	if err != nil {
		t.Fatal(err)
	}
	db, err := database.ConnectDatabase(config.DatabaseConfig{Host: "127.0.0.1", Port: port, User: "detail_fixture", Password: "detail_fixture", DBName: "submission_detail_test", SSLMode: "disable", MaxOpenConns: 4, MaxIdleConns: 4})
	if err != nil {
		t.Fatal(err)
	}
	sqlDB, err := db.DB()
	if err != nil {
		t.Fatal(err)
	}
	defer sqlDB.Close()
	ctx, cancel := context.WithTimeout(context.Background(), 120*time.Second)
	t.Cleanup(cancel)
	if err := schema.VerifyFixture(ctx, sqlDB, "submission"); err != nil {
		t.Fatal(err)
	}
	dir := t.TempDir()
	if retained := os.Getenv("M014_DURABLE_EVIDENCE"); retained != "" {
		dir = retained
	}
	path := filepath.Join(dir, "submission.jsonl")
	log := logger.NewLogger(config.LoggerConfig{Filename: path, Service: "submission-service", Environment: "local", Version: "dev", MaxSize: 2}, "release")
	subRepo, resultRepo, attemptRepo, outboxRepo := NewSubmissionRepository(db), NewSubmissionResultRepository(db), NewSubmissionAttemptRepository(db), NewOutboxRepository(db)
	tx := NewTransactionManager(db)
	jobs := jobout.NewOutboxJudgePublisher(outboxRepo, config.KafkaConfig{JobTopic: "judge.submission.jobs"})
	uc := useruc.NewCreateSubmissionUseCase(subRepo, tx, jobs, durableAttemptIDs{}, durableProblemReader{}, durableCooldown{}, log, attemptRepo)
	firstCorrelation := uuid.NewString()
	secondCorrelation := uuid.NewString()
	gin.SetMode(gin.ReleaseMode)
	router := gin.New()
	router.Use(middleware.NewRequestMetadataMiddleware(), middleware.UnifiedLogger(log), middleware.Recovery(log))
	router.POST("/api/v1/submissions", func(c *gin.Context) { auth.SetClaims(c, auth.Claims{UserID: "fixture", Role: rbac.RoleUser}) }, createhandler.NewCreateSubmissionHandler(uc).Handle)
	req := httptest.NewRequest("POST", "/api/v1/submissions", strings.NewReader(`{"problem_id":42,"language":"PYTHON","source_code":"SHORT_SOURCE_SENTINEL"}`))
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-Request-ID", firstCorrelation)
	response := httptest.NewRecorder()
	router.ServeHTTP(response, req)
	if response.Code != 201 {
		t.Fatalf("create %d %s", response.Code, response.Body)
	}
	var submission entity.Submission
	if err := db.First(&submission).Error; err != nil {
		t.Fatal(err)
	}
	firstAttempt := submission.CurrentAttemptID
	var persisted entity.OutboxMessage
	if err := db.First(&persisted).Error; err != nil {
		t.Fatal(err)
	}
	var job pkgjudge.JobMessage
	if err := json.Unmarshal(persisted.Payload, &job); err != nil || job.CorrelationID != firstCorrelation {
		t.Fatal("correlation not persisted", err)
	}
	// Actual GORM rollback, before worker/result consumers run.
	rollback := rollbackDiagnosticTx{tx}
	applyRollback := resultuc.NewApplyJudgeResultUseCase(subRepo, resultRepo, rollback, nil, log, attemptRepo)
	if err := applyRollback.Execute(ctx, pkgjudge.ResultMessage{SubmissionID: submission.ID, AttemptID: firstAttempt, CorrelationID: firstCorrelation, Status: "ACCEPTED"}); err == nil {
		t.Fatal("result rollback not forced")
	}
	read, err := subRepo.GetByID(ctx, submission.ID)
	if err != nil || read.Status != entity.StatusPending {
		t.Fatal("result writes escaped rollback", err)
	}
	badCreate := useruc.NewCreateSubmissionUseCase(subRepo, rollback, jobs, durableAttemptIDs{}, durableProblemReader{}, durableCooldown{}, log, attemptRepo)
	if _, err := badCreate.Execute(requestctx.WithCorrelation(ctx, uuid.NewString(), "gateway"), auth.Claims{UserID: "fixture", Role: rbac.RoleUser}, dto.CreateSubmissionRequest{ProblemID: 42, Language: "PYTHON", SourceCode: "SHORT_SOURCE_SENTINEL"}); err == nil {
		t.Fatal("create rollback not forced")
	}
	var count int64
	db.Model(&entity.Submission{}).Count(&count)
	if count != 1 {
		t.Fatal("create escaped rollback")
	}
	db.Model(&entity.OutboxMessage{}).Count(&count)
	if count != 1 {
		t.Fatal("outbox escaped rollback")
	}
	// The relay is a new instance with an independent lifecycle context: only
	// persisted payload metadata can reconstruct this original operation.
	cfg := config.KafkaConfig{Brokers: broker, ConsumerGroup: "m014-results", ResultTopic: "judge.submission.results", DLTTopic: "judge.submission.results.dlt"}
	producer, err := sharedkafka.NewSyncProducer(cfg, log)
	if err != nil {
		t.Fatal(err)
	}
	defer producer.Close()
	group, err := sharedkafka.NewConsumerGroup(cfg, log)
	if err != nil {
		t.Fatal(err)
	}
	apply := resultuc.NewApplyJudgeResultUseCase(subRepo, resultRepo, tx, nil, log, attemptRepo)
	consumer := resultin.NewJudgeResultConsumer(group, cfg, apply, resultin.NewDLTPublisher(producer, cfg, log), log)
	consumeCtx, stopConsumers := context.WithCancel(ctx)
	defer stopConsumers()
	consumed := make(chan error, 1)
	go func() { consumed <- consumer.Start(consumeCtx) }()
	defer func() { stopConsumers(); <-consumed; consumer.Close() }()
	root, err := filepath.Abs("../../../../../../..")
	if err != nil {
		t.Fatal(err)
	}
	peer := exec.CommandContext(ctx, "go", "test", "-race", "-count=1", "-run", "^TestDurableCorrelationPeer$", "./internal/adapter/outbound/testcase")
	peer.Dir = filepath.Join(root, "workers/judge")
	peer.Env = append(os.Environ(), "M014_DURABLE_PEER_DIR="+dir)
	var output bytes.Buffer
	peer.Stdout = &output
	peer.Stderr = &output
	if err := peer.Start(); err != nil {
		t.Fatal(err)
	}
	defer func() {
		os.WriteFile(filepath.Join(dir, "done"), nil, 0600)
		if err := peer.Wait(); err != nil {
			t.Errorf("Worker peer: %v\n%s", err, output.String())
		}
	}()
	waitDiagnosticFile(t, ctx, filepath.Join(dir, "ready"))
	relayCtx, stopRelay := context.WithCancel(ctx)
	defer stopRelay()
	relayed := make(chan error, 1)
	go func() {
		relayed <- outboxrelay.NewOutboxRelay(outboxRepo, producer, log).Start(relayCtx, 20*time.Millisecond)
	}()
	defer func() { stopRelay(); <-relayed }()
	waitVerdict := func(attempt string) {
		t.Helper()
		deadline := time.Now().Add(25 * time.Second)
		for time.Now().Before(deadline) {
			s, err := subRepo.GetByID(ctx, submission.ID)
			if err == nil && s.CurrentAttemptID == attempt && s.Status == entity.StatusAccepted {
				return
			}
			time.Sleep(20 * time.Millisecond)
		}
		t.Fatal("durable verdict did not commit")
	}
	waitVerdict(firstAttempt)
	rejudgeRollback := adminuc.NewRejudgeAdminSubmissionUseCase(subRepo, attemptRepo, rollback, jobs, durableAttemptIDs{}, durableProblemReader{}, log)
	claims := auth.Claims{UserID: "fixture-admin", Role: rbac.RoleAdmin}
	if _, err := rejudgeRollback.Execute(ctx, claims, dto.RejudgeAdminSubmissionRequest{SubmissionID: submission.ID}); err == nil {
		t.Fatal("rejudge rollback not forced")
	}
	s, err := subRepo.GetByID(ctx, submission.ID)
	if err != nil || s.CurrentAttemptID != firstAttempt || s.Status != entity.StatusAccepted {
		t.Fatal("rejudge escaped rollback")
	}
	rejudge := adminuc.NewRejudgeAdminSubmissionUseCase(subRepo, attemptRepo, tx, jobs, durableAttemptIDs{}, durableProblemReader{}, log)
	next, err := rejudge.Execute(requestctx.WithCorrelation(ctx, secondCorrelation, "gateway"), claims, dto.RejudgeAdminSubmissionRequest{SubmissionID: submission.ID})
	if err != nil {
		t.Fatal(err)
	}
	if next.AttemptID == firstAttempt {
		t.Fatal("rejudge reused attempt")
	}
	waitVerdict(next.AttemptID)
	// Real result transactions must ignore stale/duplicate outcomes.
	for _, attempt := range []string{firstAttempt, next.AttemptID} {
		if err := apply.Execute(ctx, pkgjudge.ResultMessage{SubmissionID: submission.ID, AttemptID: attempt, CorrelationID: firstCorrelation, Status: "WRONG_ANSWER"}); err != nil {
			t.Fatal(err)
		}
	}
	s, err = subRepo.GetByID(ctx, submission.ID)
	if err != nil || s.Status != entity.StatusAccepted {
		t.Fatal("stale/duplicate changed verdict")
	}
	for _, name := range []string{"metadata.json", "executor.json"} {
		data, err := os.ReadFile(filepath.Join(dir, name))
		if err != nil || !bytes.Contains(data, []byte(secondCorrelation)) {
			t.Fatal("downstream RPC correlation lost", name, err)
		}
	}
	events := map[string]int{}
	correlations := map[string]bool{}
	for _, name := range []string{"submission.jsonl", "worker.jsonl"} {
		data, err := os.ReadFile(filepath.Join(dir, name))
		if err != nil {
			t.Fatal(err)
		}
		if bytes.Contains(data, []byte("SHORT_")) {
			t.Fatal("sensitive diagnostic leaked")
		}
		for _, line := range strings.Split(strings.TrimSpace(string(data)), "\n") {
			var row map[string]any
			if err := json.Unmarshal([]byte(line), &row); err != nil {
				t.Fatal(err)
			}
			if event, ok := row["event"].(string); ok {
				events[event]++
			}
			if id, ok := row["correlation_id"].(string); ok {
				correlations[id] = true
			}
		}
	}
	for event, want := range map[string]int{"submission.created": 1, "submission.rejudge.requested": 1, "submission.verdict.persisted": 2, "outbox.message.broker_acknowledged": 2, "outbox.message.published": 2, "judge.execution.started": 2, "judge.execution.completed": 2, "judge.result.published": 2} {
		if events[event] != want {
			t.Errorf("%s %d != %d", event, events[event], want)
		}
	}
	if !correlations[firstCorrelation] || !correlations[secondCorrelation] {
		t.Fatal("operation chain correlation absent")
	}
	data, _ := json.MarshalIndent(map[string]any{"events": events, "original_correlation": firstCorrelation, "rejudge_correlation": secondCorrelation, "submission_id": submission.ID, "attempt_ids": []string{firstAttempt, next.AttemptID}, "database_rollback_verified": true, "event_hub": false, "kafka": "actual local broker", "executor": "synthetic protocol peer"}, "", "  ")
	os.WriteFile(filepath.Join(dir, "result.json"), append(data, '\n'), 0600)
}

type durableAttemptIDs struct{}

func (durableAttemptIDs) NewAttemptID() string { return uuid.NewString() }

type durableCooldown struct{}

func (durableCooldown) Acquire(context.Context, string, int64) (outbound.SubmissionCooldownResult, error) {
	return outbound.SubmissionCooldownResult{Allowed: true}, nil
}

type durableProblemReader struct{}

func (durableProblemReader) GetProblem(_ context.Context, id int64, _ dto.ProblemActor) (dto.ProblemMetadata, error) {
	return dto.ProblemMetadata{ID: id, Title: "Fixture", Slug: "fixture"}, nil
}
func (durableProblemReader) GetTestCaseMetadata(context.Context, int64) (dto.ProblemTestCaseMetadata, error) {
	return dto.ProblemTestCaseMetadata{}, nil
}

type rollbackDiagnosticTx struct{ outbound.TransactionManager }

func (tx rollbackDiagnosticTx) ExecuteInTx(ctx context.Context, fn func(context.Context) error) error {
	return tx.TransactionManager.ExecuteInTx(ctx, func(child context.Context) error {
		if err := fn(child); err != nil {
			return err
		}
		return errors.New("SHORT_ROLLBACK_SENTINEL")
	})
}
func waitDiagnosticFile(t *testing.T, ctx context.Context, path string) {
	t.Helper()
	deadline := time.Now().Add(30 * time.Second)
	for time.Now().Before(deadline) {
		if _, err := os.Stat(path); err == nil {
			return
		}
		select {
		case <-ctx.Done():
			t.Fatal(ctx.Err())
		case <-time.After(20 * time.Millisecond):
		}
	}
	t.Fatal("peer readiness file unavailable")
}
