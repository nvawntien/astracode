package postgres

import (
	"context"
	"errors"
	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"
	"reflect"
	"testing"
)

func TestManagedRuntimeTransport(t *testing.T) {
	for _, test := range []struct {
		dsn   string
		valid bool
	}{
		{"host=127.0.0.1 user=notification_app dbname=notification_db sslmode=disable", true},
		{"host=other.invalid user=notification_app dbname=notification_db sslmode=disable", false},
		{"host=postgres.astracode-app.svc user=notification_service dbname=notification_db sslmode=verify-full", true},
		{"host=postgres.astracode-app.svc user=notification_service dbname=notification_db sslmode=require", false},
		{"host=postgres.astracode-app.svc user=notification_service dbname=notification_db sslmode=verify-ca", false},
		{"host=postgres.astracode-app.svc user=notification_service dbname=notification_db sslmode=prefer", false},
		{"host=postgres.astracode-app.svc user=notification_owner dbname=notification_db sslmode=verify-full", false},
		{"host=other.invalid user=notification_service dbname=notification_db sslmode=verify-full", false},
		{"host=postgres.astracode-app.svc user=notification_service dbname=auth_db sslmode=verify-full", false},
		{"host=postgres.astracode-app.svc port=5444 user=notification_service dbname=notification_db sslmode=verify-full", false},
	} {
		cfg, err := pgxpool.ParseConfig(test.dsn)
		if err != nil {
			t.Fatal(err)
		}
		if (validateRuntimeConfig(cfg) == nil) != test.valid {
			t.Fatalf("wrong validation outcome for %s", test.dsn)
		}
	}
}

type schemaRow struct {
	values []any
	err    error
}

func (r schemaRow) Scan(dest ...any) error {
	if r.err != nil {
		return r.err
	}
	for i, v := range r.values {
		reflect.ValueOf(dest[i]).Elem().Set(reflect.ValueOf(v))
	}
	return nil
}

type schemaFake struct {
	rows    []schemaRow
	queries []string
}

func (s *schemaFake) QueryRow(_ context.Context, q string, _ ...any) pgx.Row {
	s.queries = append(s.queries, q)
	r := s.rows[0]
	s.rows = s.rows[1:]
	return r
}
func TestManagedRuntimeRolePolicy(t *testing.T) {
	for _, name := range []string{"valid", "foreign_db", "wrong_version", "owner", "excess_privilege", "extra_membership", "unavailable_membership", "local_fixture"} {
		t.Run(name, func(t *testing.T) {
			db, role, version := "notification_db", "notification_service", 2
			safe, membership := true, true
			var queryErr error
			switch name {
			case "foreign_db":
				db = "auth_db"
			case "wrong_version":
				version = 1
			case "owner":
				role = "notification_owner"
			case "excess_privilege":
				safe = false
			case "extra_membership":
				membership = false
			case "unavailable_membership":
				queryErr = errors.New("unavailable")
			case "local_fixture":
				role = "notification_app"
			}
			fake := &schemaFake{rows: []schemaRow{{values: []any{db, role, version, true}}, {values: []any{safe}}, {values: []any{membership}, err: queryErr}}}
			err := verifySchema(context.Background(), fake)
			if (err == nil) != (name == "valid" || name == "local_fixture") {
				t.Fatalf("unexpected role result %v", err)
			}
			if name == "local_fixture" && len(fake.queries) != 2 {
				t.Fatal("legacy local role verification changed")
			}
		})
	}
}
