-- EXECUTABLE CANDIDATE ONLY. NOT in the active Goose catalog; no promotion/fixture authorized.
-- Apply after reviewed 00001/00002, only in a separately authorized disposable database.
-- +goose Up
CREATE TABLE event_conflict_incidents (
 topic text NOT NULL CHECK(topic<>''), partition integer NOT NULL CHECK(partition>=0),
 offset_value bigint NOT NULL CHECK(offset_value>=0),
 value_digest bytea NOT NULL CHECK(octet_length(value_digest)=32),
 accepted_known_digest bytea NOT NULL CHECK(octet_length(accepted_known_digest)=32),
 incoming_known_digest bytea NOT NULL CHECK(octet_length(incoming_known_digest)=32),
 first_seen_at timestamptz NOT NULL,
 PRIMARY KEY(topic,partition,offset_value),
 CHECK(accepted_known_digest<>incoming_known_digest)
);
CREATE TABLE digest_run_state (
 batch_date date PRIMARY KEY REFERENCES digest_batches(batch_date),
 generation bigint NOT NULL CHECK(generation>0), run_id uuid NOT NULL CHECK(run_id<>'00000000-0000-0000-0000-000000000000')
);
-- The request exists DURABLY before the first RPC, even when no snapshot reply exists.
CREATE TABLE digest_requests (
 batch_date date NOT NULL REFERENCES digest_batches(batch_date),
 source_kind text NOT NULL CHECK(source_kind IN ('counts','directory')),
 request_id uuid NOT NULL CHECK(request_id<>'00000000-0000-0000-0000-000000000000'),
 snapshot_id uuid, observed_at timestamptz, expires_at timestamptz, frozen_at timestamptz,
 problem_count bigint, quiz_count bigint,
 PRIMARY KEY(batch_date,source_kind), UNIQUE(request_id), UNIQUE(batch_date,source_kind,snapshot_id),
 CHECK ((CASE WHEN snapshot_id IS NULL THEN observed_at IS NULL AND expires_at IS NULL AND frozen_at IS NULL AND problem_count IS NULL AND quiz_count IS NULL
 ELSE snapshot_id<>'00000000-0000-0000-0000-000000000000' AND observed_at IS NOT NULL AND expires_at IS NOT NULL AND frozen_at IS NOT NULL
 AND observed_at<expires_at AND frozen_at<expires_at AND
 CASE WHEN source_kind='counts' THEN problem_count IS NOT NULL AND quiz_count IS NOT NULL AND problem_count BETWEEN 0 AND 9007199254740991 AND quiz_count BETWEEN 0 AND 9007199254740991
 ELSE problem_count IS NULL AND quiz_count IS NULL END END) IS TRUE)
);
CREATE TABLE digest_rpc_operations (
 request_id uuid NOT NULL REFERENCES digest_requests(request_id),
 page_key bytea NOT NULL CHECK(octet_length(page_key)=32), page_token text NOT NULL CHECK(octet_length(page_token)<=4096),
 calls integer NOT NULL DEFAULT 0 CHECK(calls BETWEEN 0 AND 9),
 window_started_at timestamptz, window_calls integer NOT NULL DEFAULT 0 CHECK(window_calls BETWEEN 0 AND 3),
 PRIMARY KEY(request_id,page_key),
 CHECK ((CASE WHEN calls=0 THEN window_started_at IS NULL AND window_calls=0
 ELSE window_started_at IS NOT NULL AND window_calls BETWEEN 1 AND 3 AND window_calls<=calls END) IS TRUE)
);
CREATE TABLE digest_directory_members (
 batch_date date NOT NULL, source_kind text NOT NULL DEFAULT 'directory' CHECK(source_kind='directory'),
 snapshot_id uuid NOT NULL, recipient_id uuid NOT NULL CHECK(recipient_id<>'00000000-0000-0000-0000-000000000000'),
 PRIMARY KEY(batch_date,recipient_id),
 FOREIGN KEY(batch_date,source_kind,snapshot_id) REFERENCES digest_requests(batch_date,source_kind,snapshot_id)
);
-- This row is admitted in the SAME transaction as the effect. A rolled-back attempt leaves no effect.
CREATE TABLE digest_effect_attempts (
 attempt_id uuid PRIMARY KEY CHECK(attempt_id<>'00000000-0000-0000-0000-000000000000'),
 batch_date date NOT NULL, recipient_id uuid NOT NULL, target_id uuid NOT NULL,
 generation bigint NOT NULL CHECK(generation>0), run_id uuid NOT NULL,
 admitted_at timestamptz NOT NULL,
 UNIQUE(batch_date,recipient_id),
 FOREIGN KEY(batch_date,recipient_id) REFERENCES digest_directory_members(batch_date,recipient_id),
 FOREIGN KEY(target_id) REFERENCES inbox_items(id) DEFERRABLE INITIALLY DEFERRED,
 FOREIGN KEY(batch_date,recipient_id,target_id) REFERENCES digest_recipients(batch_date,recipient_id,inbox_id) DEFERRABLE INITIALLY DEFERRED
);
-- +goose StatementBegin
CREATE FUNCTION notification_coordination_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE b digest_batches%ROWTYPE; r digest_run_state%ROWTYPE;
BEGIN
 IF TG_OP='DELETE' THEN RAISE EXCEPTION 'coordination evidence is append-only' USING ERRCODE='23514'; END IF;
 IF TG_TABLE_NAME='event_conflict_incidents' THEN
  IF NEW IS DISTINCT FROM OLD THEN RAISE EXCEPTION 'immutable conflict incident' USING ERRCODE='23514'; END IF;
  RETURN NEW;
 END IF;
 IF TG_TABLE_NAME='digest_requests' THEN
  IF TG_OP='UPDATE' AND (NEW.batch_date<>OLD.batch_date OR NEW.source_kind<>OLD.source_kind OR NEW.request_id<>OLD.request_id
   OR (OLD.snapshot_id IS NOT NULL AND NEW IS DISTINCT FROM OLD)) THEN
   RAISE EXCEPTION 'immutable digest request/evidence' USING ERRCODE='23514';
  END IF;
 END IF;
 SELECT * INTO STRICT b FROM digest_batches WHERE batch_date=NEW.batch_date FOR UPDATE;
 IF TG_TABLE_NAME='digest_requests' AND NEW.snapshot_id IS NOT NULL THEN
  IF NEW.observed_at<b.due_at OR NEW.expires_at<>b.cutoff_at OR NEW.frozen_at<b.due_at OR NEW.frozen_at>=b.cutoff_at THEN
   RAISE EXCEPTION 'invalid digest evidence window' USING ERRCODE='23514';
  END IF;
 END IF;
 IF TG_TABLE_NAME='digest_effect_attempts' THEN
  IF b.status<>'snapshots_complete' OR NOT EXISTS(
   SELECT 1 FROM digest_requests c JOIN digest_requests d ON d.batch_date=c.batch_date AND d.source_kind='directory'
   WHERE c.batch_date=NEW.batch_date AND c.source_kind='counts' AND c.snapshot_id=b.problem_snapshot
   AND c.problem_count=b.problem_count AND c.quiz_count=b.quiz_count AND (c.problem_count>0 OR c.quiz_count>0)
   AND d.snapshot_id=b.directory_snapshot AND c.expires_at>NEW.admitted_at AND d.expires_at>NEW.admitted_at
  ) THEN RAISE EXCEPTION 'incomplete or expired digest evidence' USING ERRCODE='23514'; END IF;
  SELECT * INTO STRICT r FROM digest_run_state WHERE batch_date=NEW.batch_date;
  IF NEW.generation<>r.generation OR NEW.run_id<>r.run_id OR NEW.admitted_at<b.due_at OR NEW.admitted_at>=b.cutoff_at THEN
   RAISE EXCEPTION 'invalid digest admission/fence' USING ERRCODE='23514';
  END IF;
  IF TG_OP='UPDATE' AND NEW IS DISTINCT FROM OLD THEN RAISE EXCEPTION 'immutable digest attempt' USING ERRCODE='23514'; END IF;
 END IF;
 RETURN NEW;
END $$;
-- +goose StatementEnd
CREATE TRIGGER notification_conflict_immutable BEFORE UPDATE OR DELETE ON event_conflict_incidents FOR EACH ROW EXECUTE FUNCTION notification_coordination_guard();
CREATE TRIGGER notification_digest_request_binding BEFORE INSERT OR UPDATE OR DELETE ON digest_requests FOR EACH ROW EXECUTE FUNCTION notification_coordination_guard();
CREATE TRIGGER notification_digest_attempt_binding BEFORE INSERT OR UPDATE OR DELETE ON digest_effect_attempts FOR EACH ROW EXECUTE FUNCTION notification_coordination_guard();
-- Source population is immutable after publication. Helper inserts a COMPLETE population in one transaction.
-- +goose StatementBegin
CREATE FUNCTION notification_directory_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable directory member' USING ERRCODE='23514'; END $$;
-- +goose StatementEnd
CREATE TRIGGER notification_directory_immutable BEFORE UPDATE OR DELETE ON digest_directory_members FOR EACH ROW EXECUTE FUNCTION notification_directory_immutable();
-- +goose StatementBegin
CREATE FUNCTION notification_rpc_budget_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP='DELETE' THEN RAISE EXCEPTION 'immutable retry accounting' USING ERRCODE='23514'; END IF;
 IF NEW.request_id<>OLD.request_id OR NEW.page_key<>OLD.page_key OR NEW.page_token<>OLD.page_token OR NEW.calls<>OLD.calls+1 THEN
  RAISE EXCEPTION 'invalid retry accounting transition' USING ERRCODE='23514';
 END IF;
 IF OLD.window_started_at IS NOT NULL AND NEW.window_started_at=OLD.window_started_at THEN
  IF NEW.window_calls<>OLD.window_calls+1 THEN RAISE EXCEPTION 'invalid retry window' USING ERRCODE='23514'; END IF;
 ELSIF NEW.window_calls<>1 OR (OLD.window_started_at IS NOT NULL AND NEW.window_started_at<OLD.window_started_at+interval '5 seconds') THEN
  RAISE EXCEPTION 'invalid retry window restart' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
-- +goose StatementEnd
CREATE TRIGGER notification_rpc_budget_guard BEFORE UPDATE OR DELETE ON digest_rpc_operations FOR EACH ROW EXECUTE FUNCTION notification_rpc_budget_guard();
-- +goose StatementBegin
CREATE FUNCTION notification_run_generation_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP='DELETE' THEN RAISE EXCEPTION 'immutable run history boundary' USING ERRCODE='23514'; END IF;
 IF NEW.batch_date<>OLD.batch_date OR NEW.generation<>OLD.generation+1 OR NEW.run_id=OLD.run_id THEN
  RAISE EXCEPTION 'invalid run generation' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
-- +goose StatementEnd
CREATE TRIGGER notification_run_generation_guard BEFORE UPDATE OR DELETE ON digest_run_state FOR EACH ROW EXECUTE FUNCTION notification_run_generation_guard();
-- +goose StatementBegin
CREATE FUNCTION notification_conflict_frontier_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF EXISTS(SELECT 1 FROM event_conflict_incidents WHERE topic=NEW.topic AND partition=NEW.partition AND offset_value=NEW.offset_value) THEN
  RAISE EXCEPTION 'unresolved conflict cannot become a disposition' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
-- +goose StatementEnd
CREATE TRIGGER notification_conflict_frontier_guard BEFORE INSERT OR UPDATE ON transport_dispositions FOR EACH ROW EXECUTE FUNCTION notification_conflict_frontier_guard();
-- No GRANTs here: promotion must review exact owning/runtime role and catalog additions.
-- +goose Down
DROP TRIGGER notification_conflict_frontier_guard ON transport_dispositions;
DROP TABLE digest_effect_attempts,digest_directory_members,digest_rpc_operations,digest_requests,digest_run_state,event_conflict_incidents;
DROP FUNCTION notification_coordination_guard(),notification_directory_immutable(),notification_rpc_budget_guard(),notification_run_generation_guard(),notification_conflict_frontier_guard();
