package dto

import (
	"encoding/json"
	"testing"
)

func TestTrackJSONPresenceAndExactValidation(t *testing.T) {
	for _, body := range []string{`{}`, `{"track":"dsa"}`, `{"track":"beyond-leetcode"}`} {
		if err := json.Unmarshal([]byte(body), &CreateProblemRequest{}); err != nil {
			t.Fatal(err)
		}
		if err := json.Unmarshal([]byte(body), &UpdateProblemRequest{}); err != nil {
			t.Fatal(err)
		}
	}
	for _, value := range []string{`null`, `""`, `"DSA"`, `" dsa "`, `"system-design"`, `1`, `[]`, `{}`} {
		body := []byte(`{"track":` + value + `}`)
		if err := json.Unmarshal(body, &CreateProblemRequest{}); err == nil {
			t.Fatalf("create accepted %s", value)
		}
		if err := json.Unmarshal(body, &UpdateProblemRequest{}); err == nil {
			t.Fatalf("update accepted %s", value)
		}
	}
}
