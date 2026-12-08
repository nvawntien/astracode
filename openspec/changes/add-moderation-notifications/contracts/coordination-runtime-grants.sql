-- CANDIDATE ONLY. Apply through the owning migration identity after separately reviewed promotion.
-- psql variable runtime is the reviewed Notification runtime group, never caller-controlled request data.
GRANT EXECUTE ON FUNCTION notification_lock_position(text,integer,bigint) TO :"runtime";
GRANT SELECT ON event_conflict_recoveries,event_conflict_incidents,digest_run_state,digest_requests,digest_rpc_operations,digest_directory_members,digest_effect_attempts TO :"runtime";
GRANT INSERT ON event_conflict_incidents,digest_run_state,digest_requests,digest_rpc_operations,digest_directory_members,digest_effect_attempts TO :"runtime";
GRANT UPDATE(first_seen_at) ON event_conflict_incidents TO :"runtime";
GRANT UPDATE(generation,run_id) ON digest_run_state TO :"runtime";
GRANT UPDATE(snapshot_id,observed_at,observed_at_submicro,expires_at,frozen_at,problem_count,quiz_count,directory_sealed) ON digest_requests TO :"runtime";
GRANT UPDATE(calls,window_started_at,window_calls) ON digest_rpc_operations TO :"runtime";
-- No direct position-guard DML; no member UPDATE/DELETE, request rebinding, runtime DDL or grant option.
