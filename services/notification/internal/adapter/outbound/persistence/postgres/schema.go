// Package postgres owns Notification SQL only. It never creates schema at runtime.
package postgres

import (
	"context"
	"errors"
	"github.com/jackc/pgx/v5/pgxpool"
	"time"
)

const SchemaVersion = 1

func OpenRuntime(ctx context.Context, dsn string) (*pgxpool.Pool, error) {
	cfg, err := pgxpool.ParseConfig(dsn)
	if err != nil {
		return nil, errors.New("invalid Notification database configuration")
	}
	cfg.MaxConns = 4
	cfg.MinConns = 0
	cfg.MaxConnLifetime = 30 * time.Minute
	cfg.ConnConfig.ConnectTimeout = 2 * time.Second
	pool, err := pgxpool.NewWithConfig(ctx, cfg)
	if err != nil {
		return nil, errors.New("Notification database unavailable")
	}
	if err = VerifySchema(ctx, pool); err != nil {
		pool.Close()
		return nil, err
	}
	return pool, nil
}
func VerifySchema(ctx context.Context, pool *pgxpool.Pool) error {
	var database, role string
	var version int
	var applied, safe bool
	err := pool.QueryRow(ctx, `SELECT current_database(), current_user, version_id, is_applied FROM public.goose_db_version ORDER BY id DESC LIMIT 1`).Scan(&database, &role, &version, &applied)
	if err != nil || database != "notification_db" || role != "notification_app" || version != SchemaVersion || !applied {
		return errors.New("Notification owning schema/version/runtime role not ready")
	}
	err = pool.QueryRow(ctx, `SELECT NOT r.rolsuper AND NOT r.rolcreatedb AND NOT r.rolcreaterole AND NOT r.rolreplication AND NOT r.rolbypassrls
 AND NOT has_schema_privilege(current_user,'public','CREATE') AND NOT has_database_privilege(current_user,current_database(),'CREATE')
 AND NOT pg_has_role(current_user,d.datdba,'MEMBER')
 AND NOT has_table_privilege(current_user,'public.goose_db_version','INSERT')
 AND NOT has_table_privilege(current_user,'public.goose_db_version','UPDATE')
 AND NOT has_table_privilege(current_user,'public.goose_db_version','DELETE')
 FROM pg_roles r CROSS JOIN pg_database d WHERE r.rolname=current_user AND d.datname=current_database()`).Scan(&safe)
	if err != nil || !safe {
		return errors.New("Notification runtime role exceeds owning least privilege")
	}
	return nil
}
