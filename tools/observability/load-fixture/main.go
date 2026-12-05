// Disposable workload generator. This calls the production logging/metric helpers;
// it does not replace the owning PostgreSQL/Kafka integration acceptance tests.
package main

import (
	"context"
	"crypto/tls"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"strings"
	"sync"
	"sync/atomic"
	"time"

	"github.com/google/uuid"
	"go-judge-system/pkg/config"
	"go-judge-system/pkg/logger"
	"go-judge-system/pkg/metrics"
	"go-judge-system/pkg/requestctx"
	"go.uber.org/zap"
)

func main() {
	if len(os.Args) == 3 && strings.HasPrefix(os.Args[1], "probe") {
		client := http.Client{Timeout: 3 * time.Second}
		if os.Args[1] == "probe-tls" {
			// Reachability of the disposable API only; never an auth assertion.
			client.Transport = &http.Transport{TLSClientConfig: &tls.Config{InsecureSkipVerify: true}}
		}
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
	var sequence atomic.Int64
	var extraSamples atomic.Int64
	var burst atomic.Int64
	burst.Store(1)
	var gate sync.Mutex
	correlation := ""
	log := logger.NewLogger(config.LoggerConfig{Service: service, Environment: "s3", Version: "sha-76d83322aebe6cb6312653f9e96ccfcba6cc95a8"}, "release")
	registry := metrics.New(service)
	registry.RegisterRoute("POST", "/api/v1/submissions")
	registry.RegisterRoute("POST", "/api/v1/code/run")
	go func() {
		if err := http.ListenAndServe(":9400", http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			registry.Handler().ServeHTTP(w, r)
			for i := int64(0); i < extraSamples.Load(); i++ {
				fmt.Fprintf(w, "astra_fixture_sample{slot=\"%d\"} 1\n", i)
			}
		})); err != nil {
			panic(err)
		}
	}()
	http.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) { w.WriteHeader(http.StatusOK) })
	http.HandleFunc("/fixture", func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodPut {
			var value struct {
				Samples     int64
				Correlation string
				Burst       int64
			}
			if json.NewDecoder(io.LimitReader(r.Body, 1024)).Decode(&value) != nil || value.Samples < 0 || value.Samples > 3100 {
				w.WriteHeader(http.StatusBadRequest)
				return
			}
			gate.Lock()
			correlation = value.Correlation
			gate.Unlock()
			extraSamples.Store(value.Samples)
			if value.Burst > 0 && value.Burst <= 20 {
				burst.Store(value.Burst)
			}
		}
		json.NewEncoder(w).Encode(map[string]int64{"sequence": sequence.Load(), "samples": extraSamples.Load()})
	})
	go func() {
		if err := http.ListenAndServe(":8080", nil); err != nil {
			panic(err)
		}
	}()
	ticker := time.NewTicker(50 * time.Millisecond)
	for now := range ticker.C {
		for emitted := int64(0); emitted < burst.Load(); emitted++ {
			id, attempt := uuid.NewString(), uuid.NewString()
			gate.Lock()
			if correlation != "" {
				id = correlation
			}
			gate.Unlock()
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
			logger.FromContext(ctx, log).Info("Synthetic fixture verdict", zap.String("event", "submission.verdict.persisted"), zap.Int64("submission_id", sequence.Add(1)), zap.String("attempt_id", attempt), zap.String("verdict", "ACCEPTED"), zap.String("source_code", "M014_CENTRAL_SENSITIVE_SENTINEL"))
		}
	}
}
