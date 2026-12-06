package main

import (
	"bytes"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestControlWorkload(t *testing.T) {
	for _, status := range []int{200, 400, 500} {
		server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			if r.Method != "PUT" || r.Header.Get("Content-Type") != "application/json" {
				t.Error("control contract")
			}
			w.WriteHeader(status)
			w.Write([]byte(`{"samples":0,"burst":1}`))
		}))
		var result bytes.Buffer
		err := controlWorkload(strings.NewReader(`{"Samples":0,"Burst":1}`), &result, server.URL)
		server.Close()
		if (err == nil) != (status == 200) {
			t.Fatalf("status %d: %v", status, err)
		}
		if status != 200 && result.Len() != 0 {
			t.Fatal("refused response accepted")
		}
	}
	for _, body := range []string{"broken", strings.Repeat("x", 1025)} {
		if controlWorkload(strings.NewReader(body), &bytes.Buffer{}, "http://127.0.0.1:1") == nil {
			t.Fatal("invalid input accepted")
		}
	}
}
