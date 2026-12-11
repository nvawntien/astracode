#!/usr/bin/env python3
"""Disposable candidate-schema tests; no shared or production database is used."""
import hashlib
import os
import pathlib
import subprocess
import time
import uuid
root = pathlib.Path(__file__).resolve().parents[3]
name = 'astracode-learning-test-' + uuid.uuid4().hex[:10]

def run(args, **kw):
    return subprocess.run(args, text=True, check=True, **kw)
try:
    run(['docker', 'run', '-d', '--name', name, '-p', '127.0.0.1::5432', '-e', 'POSTGRES_HOST_AUTH_METHOD=trust', '-e', 'POSTGRES_DB=learning_persistence_test', 'postgres:15.6-alpine'], stdout=subprocess.DEVNULL)
    for _ in range(60):
        r = subprocess.run(['docker', 'exec', name, 'pg_isready', '-h', '127.0.0.1', '-U', 'postgres', '-d', 'learning_persistence_test'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if r.returncode == 0:
            break
        time.sleep(0.25)
    else:
        raise RuntimeError('fixture unavailable')
    candidate = (root / 'openspec/changes/add-learning-roadmaps/contracts/learning-schema.sql').read_bytes()
    up = candidate.decode().split('-- +goose Up', 1)[1].split('-- +goose Down', 1)[0]
    setup = up + "\nCREATE ROLE learning_fixture LOGIN PASSWORD 'disposable_learning_fixture';\nREVOKE CREATE ON SCHEMA public FROM PUBLIC;\nGRANT USAGE ON SCHEMA public TO learning_fixture;\nGRANT SELECT,INSERT,UPDATE,DELETE ON ALL TABLES IN SCHEMA public TO learning_fixture;\nCOMMENT ON DATABASE learning_persistence_test IS 'AstraCode disposable Learning candidate " + hashlib.sha256(candidate).hexdigest() + "';\n"
    run(['docker', 'exec', '-i', name, 'psql', '-X', '-v', 'ON_ERROR_STOP=1', '-U', 'postgres', '-d', 'learning_persistence_test'], input=setup, stdout=subprocess.DEVNULL)
    binding = subprocess.check_output(['docker', 'port', name, '5432/tcp'], text=True).strip()
    env = os.environ.copy()
    env.update(GOTOOLCHAIN='go1.25.8', GOWORK='off', ASTRACODE_LEARNING_TEST_PGPORT=binding.rsplit(':', 1)[1])
    run(['go', 'test', '-race', '-count=1', '-v', './...'], cwd=root / 'services/learning', env=env)
finally:
    subprocess.run(['docker', 'rm', '-fv', name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
