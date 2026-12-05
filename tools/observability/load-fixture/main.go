// Disposable workload generator. This calls the production logging/metric helpers;
// it does not replace the owning PostgreSQL/Kafka integration acceptance tests.
package main

import (
	"context"
	"fmt"
	"io"
	"net/http"
	"os"
	"time"

	"github.com/google/uuid"
	"go-judge-system/pkg/config"
	"go-judge-system/pkg/logger"
	"go-judge-system/pkg/metrics"
	"go-judge-system/pkg/requestctx"
	"go.uber.org/zap"
)

func main() {
	if len(os.Args) == 3 && os.Args[1] == "probe" {
		client := http.Client{Timeout: 3 * time.Second}
		resp, err := client.Get(os.Args[2])
		if err != nil {
			fmt.Println("denied or unreachable")
			os.Exit(1)
		}
		defer resp.Body.Close()
		io.Copy(io.Discard, resp.Body)
		fmt.Println(resp.StatusCode)
		return
	}
	service := os.Args[1]
	log := logger.NewLogger(config.LoggerConfig{Service: service, Environment: "s3", Version: "sha-76d83322aebe6cb6312653f9e96ccfcba6cc95a8"}, "release")
	registry := metrics.New(service)
	registry.RegisterRoute("POST", "/api/v1/submissions")
	registry.RegisterRoute("POST", "/api/v1/code/run")
	go func() {
		if err := http.ListenAndServe(":9400", registry.Handler()); err != nil {
			panic(err)
		}
	}()
	http.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) { w.WriteHeader(http.StatusOK) })
	go func() {
		if err := http.ListenAndServe(":8080", nil); err != nil {
			panic(err)
		}
	}()
	ticker := time.NewTicker(50 * time.Millisecond)
	for now := range ticker.C {
		id, attempt := uuid.NewString(), uuid.NewString()
		ctx := requestctx.WithCorrelation(context.Background(), id, "propagated")
		request := registry.BeginHTTP()
		route := "/api/v1/submissions"
		if now.UnixNano()%2 == 0 {
			route = "/api/v1/code/run"
		}
		rpc := registry.BeginRPC("/problem.ProblemService/GetProblemForJudging", "client", "problem-service")
		rpc("OK", "success")
		finish := registry.BeginJudge()
		finish("ACCEPTED")
		registry.PersistedVerdict("ACCEPTED")
		for _, source := range []string{"readiness", "outbox", "kafka"} {
			registry.Observe(source, metrics.Sample{}, nil, now)
		}
		request.Finish(route, "POST", 201, "success", "", time.Millisecond)
		logger.FromContext(ctx, log).Info("Synthetic fixture verdict", zap.String("event", "submission.verdict.persisted"), zap.Int64("submission_id", now.UnixNano()/50000000), zap.String("attempt_id", attempt), zap.String("verdict", "ACCEPTED"), zap.String("source_code", "M014_CENTRAL_SENSITIVE_SENTINEL"))
	}
}
