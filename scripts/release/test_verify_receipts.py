"""Replay sanitized GitHub and Azure responses through the receipt probe."""

import base64
from contextlib import redirect_stdout
from email.message import Message
from io import BytesIO, StringIO
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import parse_qs

from policy import Refused
import verify_receipts as probe


TENANT = "00000000-0000-0000-0000-000000000001"
PUBLISHER = "00000000-0000-0000-0000-000000000002"
READER = "00000000-0000-0000-0000-000000000003"
OIDC_URL = "https://example.invalid/oidc?request=probe"
TOKEN_URL = f"https://login.microsoftonline.com/{TENANT}/oauth2/v2.0/token"
RECEIPT_URL = (
    "https://astras4receipts.blob.core.windows.net/canonical-releases/"
    "m013-task-2-2-federation-probe.json"
)


def response(status, *, body=b"", error=None):
    headers = Message()
    if error:
        headers["x-ms-error-code"] = error
    data = BytesIO(body)
    if status >= 400:
        return HTTPError(RECEIPT_URL, status, "sanitized fixture", headers, data)
    data.code = status
    data.headers = headers
    return data


def json_response(status, **fields):
    return response(status, body=json.dumps(fields).encode())


def github_assertion(mode, overrides=None):
    config = json.loads(Path(probe.__file__).with_name("federation.json").read_text())
    claims = {
        "sub": config["reader"]["reconcile-main"]["properties"]["subject"],
        "iss": "https://token.actions.githubusercontent.com",
        "aud": "api://AzureADTokenExchange",
        "repository_id": "1157203560",
        "workflow_ref": probe.CALLER,
    }
    if mode == "publisher-develop":
        claims["workflow_ref"] = probe.DEVELOP_CALLER
        claims["sub"] = ("repository_id:1157203560:environment:canonical-publication:"
                         "ref:refs/heads/develop:workflow_ref:" + probe.DEVELOP_CALLER)
    if mode in {"publisher", "publisher-develop"}:
        claims["job_workflow_ref"] = probe.PUBLISHER_WORKFLOW
    claims.update(overrides or {})
    payload = base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")
    return f"header.{payload}.signature"


class ReceiptProbe(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict("os.environ", {
            "S4_TENANT_ID": TENANT,
            "RECEIPT_PUBLISHER_CLIENT_ID": PUBLISHER,
            "RECEIPT_READER_CLIENT_ID": READER,
            "ACTIONS_ID_TOKEN_REQUEST_URL": OIDC_URL,
            "ACTIONS_ID_TOKEN_REQUEST_TOKEN": "fixture-request-token",
        }))
        self.http = self.enterContext(patch("transport.build_opener")).return_value.open
        self.messages = self.enterContext(redirect_stdout(StringIO()))

    def run_probe(self, mode):
        with patch("sys.argv", ["verify_receipts.py", mode]):
            probe.main()

    def requests(self):
        return [call.args[0] for call in self.http.call_args_list]

    def assert_blob_requests(self, requests, methods, conditions):
        self.assertEqual([req.full_url for req in requests], [RECEIPT_URL] * len(methods))
        self.assertEqual([req.get_method() for req in requests], methods)
        self.assertEqual([req.get_header("If-none-match") for req in requests], conditions)

    def assert_exchange(self, request, client, assertion):
        self.assertEqual((request.get_method(), request.full_url), ("POST", TOKEN_URL))
        self.assertEqual(parse_qs(request.data.decode()), {
            "client_id": [client],
            "scope": ["https://storage.azure.com/.default"],
            "grant_type": ["client_credentials"],
            "client_assertion_type": ["urn:ietf:params:oauth:client-assertion-type:jwt-bearer"],
            "client_assertion": [assertion],
        })

    def test_develop_publisher_exchange_reads_existing_receipt_without_writes(self):
        assertion = github_assertion("publisher-develop")
        self.http.side_effect = [
            json_response(200, value=assertion),
            json_response(200, access_token="publisher-token"),
            response(200, body=probe.PAYLOAD),
        ]
        self.run_probe("publisher-develop")
        _, exchange, read = self.requests()
        self.assert_exchange(exchange, PUBLISHER, assertion)
        self.assert_blob_requests([read], ["GET"], [None])

    def test_develop_probe_rejects_wrong_context_before_exchange(self):
        for override in (
            {"workflow_ref": probe.CALLER},
            {"job_workflow_ref": None},
            {"job_workflow_ref": probe.PUBLISHER_WORKFLOW.replace("@refs/heads/main", "@refs/heads/develop")},
            {"repository_id": "other"},
            {"aud": "wrong"},
            {"sub": "repository_id:1157203560:environment:other"},
        ):
            with self.subTest(claim=override):
                self.http.reset_mock()
                self.http.side_effect = [json_response(200, value=github_assertion("publisher-develop", override))]
                with self.assertRaisesRegex(Refused, "reviewed probe context"):
                    self.run_probe("publisher-develop")
                self.assertEqual(len(self.requests()), 1)

    def test_develop_probe_failure_never_creates_or_replaces_receipt(self):
        for status, body in ((200, b"different"), (404, b"missing")):
            with self.subTest(status=status):
                self.http.reset_mock()
                self.http.side_effect = [
                    json_response(200, value=github_assertion("publisher-develop")),
                    json_response(200, access_token="publisher-token"),
                    response(status, body=body),
                ]
                with self.assertRaises((Refused, HTTPError)):
                    self.run_probe("publisher-develop")
                self.assertEqual([r.get_method() for r in self.requests()], ["GET", "POST", "GET"])

    def test_replay_publisher_first_write_and_denials(self):
        assertion = github_assertion("publisher")
        self.http.side_effect = [
            json_response(200, value=assertion),
            json_response(200, access_token="publisher-token"),
            response(201),
            response(409, error="BlobAlreadyExists"),
            response(409, error="BlobImmutableDueToPolicy"),
            response(403, error="AuthorizationPermissionMismatch"),
            response(200, body=probe.PAYLOAD),
        ]
        self.run_probe("publisher")
        oidc, exchange, *blob = self.requests()
        self.assertEqual(
            oidc.full_url, OIDC_URL + "&audience=api%3A%2F%2FAzureADTokenExchange"
        )
        self.assert_exchange(exchange, PUBLISHER, assertion)
        self.assert_blob_requests(
            blob, ["PUT", "PUT", "PUT", "DELETE", "GET"], ["*", "*", None, None, None],
        )
        self.assertTrue(
            all(req.get_header("Authorization") == "Bearer publisher-token" for req in blob)
        )
        self.assertIn("Conditional first write created", self.messages.getvalue())

    def test_replay_reader_and_wrong_context_401_7002131(self):
        assertion = github_assertion("reader")
        self.http.side_effect = [
            json_response(200, value=assertion),
            json_response(200, access_token="reader-token"),
            response(200, body=probe.PAYLOAD),
            response(403, error="AuthorizationPermissionMismatch"),
            json_response(401, error="invalid_client", error_codes=[7002131]),
        ]
        self.run_probe("reader")
        _, reader_exchange, read, write, rejected_exchange = self.requests()
        self.assert_exchange(reader_exchange, READER, assertion)
        self.assert_exchange(rejected_exchange, PUBLISHER, assertion)
        self.assert_blob_requests([read, write], ["GET", "PUT"], [None, "*"])
        self.assertTrue(
            all(req.get_header("Authorization") == "Bearer reader-token" for req in (read, write))
        )
        self.assertIn("Direct reconciliation assertion was rejected", self.messages.getvalue())

    def test_older_federation_denial_codes_remain_valid(self):
        for status, code in ((400, 70021), (401, 700213)):
            with self.subTest(status=status, code=code):
                self.http.side_effect = [json_response(status, error_codes=[code])]
                self.assertIsNone(probe.exchange("fixture", PUBLISHER, reject_wrong_context=True))

    def test_wrong_context_rejects_success_and_unrelated_authentication_errors(self):
        for status, fields in (
            (200, {"access_token": "unexpected-token", "error_codes": [7002131]}),
            (400, {"error": "invalid_scope", "error_codes": [70011]}),
            (401, {"error": "invalid_client", "error_codes": [7000215]}),
        ):
            with self.subTest(status=status, fields=fields):
                self.http.side_effect = [json_response(status, **fields)]
                with self.assertRaisesRegex(Refused, "expected publisher context rejection"):
                    probe.exchange("fixture", PUBLISHER, reject_wrong_context=True)

    def test_positive_context_authentication_failure_prevents_blob_access(self):
        for mode in ("publisher", "reader"):
            with self.subTest(mode=mode):
                self.http.reset_mock()
                self.http.side_effect = [
                    json_response(200, value=github_assertion(mode)),
                    json_response(401, error="invalid_client", error_codes=[7002131]),
                ]
                with self.assertRaisesRegex(Refused, r"approved context exchange failed.*7002131"):
                    self.run_probe(mode)
                self.assertEqual(len(self.requests()), 2)

    def test_reader_rejects_unrelated_storage_denials(self):
        self.http.side_effect = [
            response(200, body=probe.PAYLOAD),
            response(403, error="AuthorizationFailure"),
        ]
        with self.assertRaisesRegex(Refused, "without the expected Azure denial"):
            probe.verify_reader("reader-token")

    def test_retry_of_matching_receipt_handles_each_duplicate_response(self):
        for status, error in (
            (409, "BlobAlreadyExists"),
            (412, "ConditionNotMet"),
            (409, "BlobImmutableDueToPolicy"),
        ):
            with self.subTest(status=status, error=error):
                self.http.reset_mock()
                self.http.side_effect = [
                    response(status, error=error),
                    response(200, body=probe.PAYLOAD),
                    response(status, error=error),
                    response(409, error="BlobImmutableDueToPolicy"),
                    response(403, error="AuthorizationPermissionMismatch"),
                    response(200, body=probe.PAYLOAD),
                ]
                probe.verify_publisher("publisher-token")
                self.assert_blob_requests(
                    self.requests(), ["PUT", "GET", "PUT", "PUT", "DELETE", "GET"],
                    ["*", None, "*", None, None, None],
                )
        self.assertNotIn("Conditional first write created", self.messages.getvalue())

    def test_retry_stops_before_mutation_checks_when_existing_bytes_differ(self):
        self.http.side_effect = [
            response(409, error="BlobAlreadyExists"),
            response(200, body=b'{"kind":"different-probe"}'),
        ]
        with self.assertRaisesRegex(Refused, "existing blob is not the authorized synthetic probe"):
            probe.verify_publisher("publisher-token")
        self.assert_blob_requests(self.requests(), ["PUT", "GET"], ["*", None])


if __name__ == "__main__":
    unittest.main()
