// Disposable workload generator. This calls the production logging/metric helpers;
// it does not replace the owning PostgreSQL/Kafka integration acceptance tests.
package main

import (
	"context"
	"crypto/tls"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net"
	"net/http"
	"os"
	"os/signal"
	"strings"
	"sync"
	"sync/atomic"
	"syscall"
	"time"

	"github.com/google/uuid"
	"go-judge-system/pkg/config"
	"go-judge-system/pkg/logger"
	"go-judge-system/pkg/metrics"
	"go-judge-system/pkg/requestctx"
	"go.uber.org/zap"
)

func main() {
	if len(os.Args) >= 3 && strings.HasPrefix(os.Args[1], "network-probe") {
		started := time.Now()
		result := map[string]any{"kind": "execution_error", "reason": "transport", "status": 0}
		client := http.Client{Timeout: 3 * time.Second}
		if os.Args[1] == "network-probe-tls" {
			client.Transport = &http.Transport{TLSClientConfig: &tls.Config{InsecureSkipVerify: true}}
		}
		request, err := http.NewRequest(http.MethodGet, os.Args[2], nil)
		if err == nil && os.Args[1] == "network-probe-spoof" && len(os.Args) == 4 {
			for key, value := range map[string]string{"X-Forwarded-Tls-Client-Cert": os.Args[3], "X-Forwarded-Host": "grafana.testing.invalid", "X-Forwarded-Proto": "https", "X-Forwarded-Method": "GET", "X-Forwarded-Uri": "/login"} {
				request.Header.Set(key, value)
			}
		}
		var response *http.Response
		if err == nil {
			response, err = client.Do(request)
		}
		if err == nil {
			result["kind"] = "http"
			result["reason"] = "response"
			result["status"] = response.StatusCode
			response.Body.Close()
		} else {
			var network net.Error
			switch {
			case errors.As(err, &network) && network.Timeout():
				result["kind"] = "network_denial"
				result["reason"] = "timeout"
			case errors.Is(err, syscall.ECONNREFUSED):
				result["kind"] = "network_denial"
				result["reason"] = "refused"
			case errors.Is(err, syscall.ECONNRESET):
				result["kind"] = "network_denial"
				result["reason"] = "reset"
			case errors.Is(err, syscall.ENETUNREACH) || errors.Is(err, syscall.EHOSTUNREACH):
				result["kind"] = "network_denial"
				result["reason"] = "unreachable"
			}
		}
		result["elapsed_ms"] = time.Since(started).Milliseconds()
		json.NewEncoder(os.Stdout).Encode(result)
		if result["kind"] == "execution_error" {
			os.Exit(2)
		}
		return
	}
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
	if len(os.Args) == 3 && os.Args[1] == "workload-control" {
		if err := controlWorkload(os.Stdin, os.Stdout, "http://127.0.0.1:8080/fixture"); err != nil {
			fmt.Fprintln(os.Stderr, "synthetic workload control failed")
			os.Exit(2)
		}
		return
	}
	if len(os.Args) == 3 && os.Args[1] == "workload-probe" {
		client := http.Client{Timeout: time.Second}
		metricService := os.Args[2]
		// The shared application registry accepts four Go service identities.
		// This synthetic Envoy source is not an actual Envoy metrics exporter.
		if metricService == "envoy" {
			metricService = "unknown"
		}
		values := map[string]any{"status": "PASS", "mode": os.Args[2], "metrics_service": metricService}
		for name, url := range map[string]string{"health": "http://127.0.0.1:8080/health", "metrics": "http://127.0.0.1:9400/metrics"} {
			response, err := client.Get(url)
			if err != nil {
				panic(err)
			}
			body, err := io.ReadAll(response.Body)
			response.Body.Close()
			if err != nil || response.StatusCode != 200 {
				panic("synthetic endpoint unavailable")
			}
			values[name+"_status"] = response.StatusCode
			if name == "metrics" {
				if !strings.Contains(string(body), "go_goroutines") || !strings.Contains(string(body), "astra_http_requests_total") || !strings.Contains(string(body), `service="`+metricService+`"`) {
					panic("synthetic metrics missing")
				}
				values["metrics"] = string(body)
			}
		}
		json.NewEncoder(os.Stdout).Encode(values)
		return
	}

	service := os.Args[1]
	var sequence atomic.Int64
	var extraSamples atomic.Int64
	var failObservations atomic.Bool
	var burst atomic.Int64
	burst.Store(1)
	var gate sync.Mutex
	correlation := ""
	log := logger.NewLogger(config.LoggerConfig{Service: service, Environment: "s3", Version: "sha-76d83322aebe6cb6312653f9e96ccfcba6cc95a8"}, "release")
	registry := metrics.New(service)
	registry.RegisterRoute("POST", "/api/v1/submissions")
	registry.RegisterRoute("POST", "/api/v1/code/run")
	metricServer := &http.Server{Addr: ":9400", Handler: http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		registry.Handler().ServeHTTP(w, r)
		for i := int64(0); i < extraSamples.Load(); i++ {
			fmt.Fprintf(w, "astra_fixture_sample{slot=\"%d\"} 1\n", i)
		}
	})}
	defer metricServer.Close()
	go func() {
		if err := metricServer.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			panic(err)
		}
	}()
	http.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) { w.WriteHeader(http.StatusOK) })
	http.HandleFunc("/fixture", func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodPut {
			var value struct {
				Samples          int64
				Correlation      string
				Burst            int64
				FailObservations bool
			}
			if json.NewDecoder(io.LimitReader(r.Body, 1024)).Decode(&value) != nil || value.Samples < 0 || value.Samples > 3100 {
				w.WriteHeader(http.StatusBadRequest)
				return
			}
			gate.Lock()
			correlation = value.Correlation
			gate.Unlock()
			extraSamples.Store(value.Samples)
			failObservations.Store(value.FailObservations)
			if value.Burst > 0 && value.Burst <= 20 {
				burst.Store(value.Burst)
			}
		}
		json.NewEncoder(w).Encode(map[string]any{"sequence": sequence.Load(), "samples": extraSamples.Load(), "burst": burst.Load(), "failed_observations": failObservations.Load(), "service": service})
	})
	healthServer := &http.Server{Addr: ":8080"}
	defer healthServer.Close()
	go func() {
		if err := healthServer.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			panic(err)
		}
	}()
	ctxStop, stop := signal.NotifyContext(context.Background(), syscall.SIGTERM, syscall.SIGINT)
	defer stop()
	ticker := time.NewTicker(50 * time.Millisecond)
	defer ticker.Stop()
	for {
		select {
		case <-ctxStop.Done():
			_ = log.Sync()
			return
		case now := <-ticker.C:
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
				if sequence.Load()%2 == 0 {
					route = "/api/v1/code/run"
				}
				rpc := registry.BeginRPC("/problem.ProblemService/GetProblemForJudging", "client", "problem-service")
				rpc("OK", "success")
				finish := registry.BeginJudge()
				finish("ACCEPTED")
				registry.PersistedVerdict("ACCEPTED")
				for _, source := range []string{"application_health", "outbox", "kafka_lag"} {
					var observationError error
					if failObservations.Load() {
						observationError = errors.New("synthetic observation failure")
					}
					registry.Observe(source, metrics.Sample{Group: "submission-service-v1", Topic: "judge.submission.results"}, observationError, now)
				}
				request.Finish(route, "POST", 201, "success", "", time.Millisecond)
				logger.FromContext(ctx, log).Info("Synthetic fixture verdict", zap.String("event", "submission.verdict.persisted"), zap.Int64("submission_id", sequence.Add(1)), zap.String("attempt_id", attempt), zap.String("verdict", "ACCEPTED"), zap.String("source_code", "M014_CENTRAL_SENSITIVE_SENTINEL"))
			}
		}
	}
}

// Only the fixture's management exec path uses this local control endpoint.
func controlWorkload(input io.Reader, output io.Writer, url string) error {
	body, err := io.ReadAll(io.LimitReader(input, 1025))
	if err != nil || len(body) > 1024 || !json.Valid(body) {
		return errors.New("invalid fixture control input")
	}
	request, err := http.NewRequest(http.MethodPut, url, strings.NewReader(string(body)))
	if err != nil {
		return err
	}
	request.Header.Set("Content-Type", "application/json")
	client := http.Client{Timeout: time.Second}
	response, err := client.Do(request)
	if err != nil {
		return err
	}
	defer response.Body.Close()
	if response.StatusCode != http.StatusOK {
		return errors.New("fixture control refused")
	}
	result, err := io.ReadAll(io.LimitReader(response.Body, 4097))
	if err != nil || len(result) > 4096 || !json.Valid(result) {
		return errors.New("invalid fixture response")
	}
	_, err = output.Write(result)
	return err
}
