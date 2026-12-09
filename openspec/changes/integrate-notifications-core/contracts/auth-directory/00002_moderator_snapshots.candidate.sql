-- CANDIDATE ONLY: not in services/auth/migrations; not promoted or executed.
-- Requires independent owning schema/grant/catalog/startup-version review first.
-- +goose Up
CREATE INDEX auth_users_digest_eligible ON users(id)
 WHERE is_active IS TRUE AND is_suspended IS FALSE AND role IN ('moderator','admin');
CREATE TABLE auth_moderator_snapshots (
 request_id uuid PRIMARY KEY,
 snapshot_id uuid NOT NULL UNIQUE,
 caller text NOT NULL CHECK(length(caller) BETWEEN 1 AND 256),
 due_at timestamptz NOT NULL,
 page_size integer NOT NULL CHECK(page_size BETWEEN 1 AND 100),
 observed_at timestamptz NOT NULL,
 expires_at timestamptz NOT NULL,
 member_ids uuid[] NOT NULL,
 CHECK((due_at AT TIME ZONE 'Asia/Ho_Chi_Minh')::time=time '09:00'),
 CHECK(expires_at=due_at+interval '15 minutes'),
 CHECK(due_at<=observed_at AND observed_at<expires_at),
 CHECK(cardinality(member_ids)<=100*page_size),
 CHECK(array_position(member_ids,NULL) IS NULL)
);
CREATE INDEX auth_moderator_snapshots_capacity ON auth_moderator_snapshots(caller,due_at);
REVOKE ALL ON auth_moderator_snapshots FROM PUBLIC;
-- +goose StatementBegin
CREATE FUNCTION auth_directory_population_valid() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP<>'INSERT' THEN RAISE EXCEPTION 'directory evidence immutable' USING ERRCODE='23514'; END IF;
 IF cardinality(NEW.member_ids)>0 AND (array_ndims(NEW.member_ids) IS DISTINCT FROM 1
 OR NEW.member_ids IS DISTINCT FROM ARRAY(SELECT DISTINCT id FROM unnest(NEW.member_ids) id ORDER BY id)
 OR '00000000-0000-0000-0000-000000000000'::uuid=ANY(NEW.member_ids)) THEN
  RAISE EXCEPTION 'invalid directory population' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
-- +goose StatementEnd
CREATE TRIGGER auth_directory_immutable BEFORE INSERT OR UPDATE OR DELETE ON auth_moderator_snapshots
 FOR EACH ROW EXECUTE FUNCTION auth_directory_population_valid();
-- No population eviction/deletion is enabled: request tombstones cannot be reused.
-- Runtime needs SELECT/INSERT ONLY here plus existing users SELECT. Dedicated
-- pool/role, exact grants, DB-version/catalog and bounded retention need review.
-- +goose Down
DROP TABLE auth_moderator_snapshots;
DROP FUNCTION auth_directory_population_valid();
DROP INDEX auth_users_digest_eligible;
