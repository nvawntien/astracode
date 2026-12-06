#!/usr/bin/env python3
"""Validate the implemented OpenAPI and synthetic schema fixtures (no network)."""
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from openapi_spec_validator import validate

root = Path(__file__).resolve().parents[1]
paths = [root / 'docs/architecture/contracts/openapi/problem.yaml',
         root / 'openspec/changes/add-content-tracks/contracts/problem.openapi.yaml']
assertions = 0
for path in paths:
    document = yaml.safe_load(path.read_text())
    validate(document)

    def resolve(value):
        if isinstance(value, dict):
            if '$ref' in value:
                target = document
                assert value['$ref'].startswith('#/')
                for key in value['$ref'][2:].split('/'):
                    target = target[key]
                return resolve(target)
            return {key: resolve(item) for key, item in value.items()}
        if isinstance(value, list):
            return [resolve(item) for item in value]
        return value

    expanded = resolve(document)
    schemas = expanded['components']['schemas']
    for name, value, expected in [
        ('Track', 'dsa', True), ('Track', 'beyond-leetcode', True),
        ('Track', None, False), ('Track', '', False), ('Track', 'system-design', False),
        ('Track', 'DSA', False), ('Track', ' dsa ', False), ('Track', [], False),
        ('UpdateProblem', {}, True), ('UpdateProblem', {'track': 'dsa'}, True),
        ('UpdateProblem', {'track': None}, False),
        ('Error404', {'status': 'error', 'code': 40400, 'msg': 'Unavailable'}, True),
        ('Error404', {'status': 'error', 'code': 40400, 'msg': 'Unavailable', 'data': {}}, False),
    ]:
        assert Draft202012Validator(schemas[name]).is_valid(value) == expected, (path, name)
        assertions += 1
    operations = [operation for methods in document['paths'].values() for operation in methods.values()]
    assert len(operations) == len({operation['operationId'] for operation in operations}) == 15
    for operation in operations:
        assert not operation['security'] or operation['security'] == [
            {'gatewayCookie': []}, {'gatewayBearer': []}]
    print(f'PASS {path.relative_to(root)}: formal OpenAPI, local refs, 15 operations/auth alternatives')
print(f'PASS {assertions} synthetic schema assertions (not runtime feature tests)')
