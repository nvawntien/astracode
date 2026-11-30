"""Verify the S4 receipt identities using one fixed, non-release probe Blob."""

import argparse
import base64
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from urllib.parse import urlencode
from uuid import UUID

from policy import Refused
from transport import request


AUDIENCE = "api://AzureADTokenExchange"
CALLER = "nvawntien/astracode/.github/workflows/reconcile-releases.yml@refs/heads/main"
DEVELOP_CALLER = "nvawntien/astracode/.github/workflows/publish-canonical.yml@refs/heads/develop"
PUBLISHER_WORKFLOW = (
    "nvawntien/astracode/.github/workflows/release-candidate.yml@refs/heads/main"
)
PROBE_URL = (
    "https://astras4receipts.blob.core.windows.net/canonical-releases/"
    "m013-task-2-2-federation-probe.json"
)
PAYLOAD = b'{"kind":"s4-federation-probe","release":false}\n'


def assertion_for(mode):
    base_url = os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"]
    url = base_url + ("&" if "?" in base_url else "?") + urlencode({"audience": AUDIENCE})
    _, _, body = request(url, headers={
        "Authorization": "Bearer " + os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"],
    })
    assertion = json.loads(body)["value"]
    payload = assertion.split(".")[1]
    claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
    policy = json.loads(Path(__file__).with_name("federation.json").read_text())
    subject = policy["reader"]["reconcile-main"]["properties"]["subject"]
    caller = CALLER
    if mode == "publisher-develop":
        caller = DEVELOP_CALLER
        subject = ("repository_id:1157203560:environment:canonical-publication:"
                   "ref:refs/heads/develop:workflow_ref:" + caller)
    if (
        claims.get("iss") != "https://token.actions.githubusercontent.com"
        or claims.get("aud") != AUDIENCE
        or claims.get("repository_id") != "1157203560"
        or claims.get("workflow_ref") != caller
        or claims.get("sub") != subject
        or (claims.get("job_workflow_ref") == PUBLISHER_WORKFLOW) != (mode in {"publisher", "publisher-develop"})
    ):
        raise Refused("GitHub assertion differs from the reviewed probe context")
    return assertion


def exchange(assertion, client_id, reject_wrong_context=False):
    tenant = UUID(os.environ["S4_TENANT_ID"])
    client = UUID(client_id)
    body = urlencode({
        "client_id": str(client),
        "scope": "https://storage.azure.com/.default",
        "grant_type": "client_credentials",
        "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
        "client_assertion": assertion,
    }).encode()
    status, _, answer = request(
        f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token",
        "POST", body, {"Content-Type": "application/x-www-form-urlencoded"}, (200, 400, 401),
    )
    token_response = json.loads(answer)
    codes = [code for code in token_response.get("error_codes", []) if isinstance(code, int)]
    if reject_wrong_context:
        if status == 200 or not set(codes).intersection({70021, 700213, 7002131}):
            raise Refused(f"expected publisher context rejection, received HTTP {status}, codes {codes}")
        print("Direct reconciliation assertion was rejected by the publisher credential.")
        return None
    if status != 200:
        raise Refused(f"approved context exchange failed with HTTP {status}, codes {codes}")
    return token_response["access_token"]


def blob_request(token, method, *, body=None, first_write=False, expected=(200,)):
    headers = {
        "Authorization": "Bearer " + token,
        "x-ms-version": "2023-11-03",
        "x-ms-date": datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S GMT"),
    }
    if method == "PUT":
        headers.update({"x-ms-blob-type": "BlockBlob", "Content-Type": "application/json"})
    if first_write:
        headers["If-None-Match"] = "*"
    return request(PROBE_URL, method, body, headers, expected)


def require_denial(response, allowed, operation):
    status, headers, _ = response
    error = headers.get("x-ms-error-code")
    if (status, error) not in allowed:
        raise Refused(f"{operation} returned HTTP {status} without the expected Azure denial")
    print(f"{operation} denied with HTTP {status} {error}.")


def verify_publisher(token):
    duplicate_errors = {
        (409, "BlobAlreadyExists"), (409, "BlobImmutableDueToPolicy"), (412, "ConditionNotMet"),
    }
    result = blob_request(token, "PUT", body=PAYLOAD, first_write=True, expected=(201, 409, 412))
    if result[0] == 201:
        print("Conditional first write created the authorized synthetic probe.")
    else:
        require_denial(result, duplicate_errors, "Conditional retry of the existing probe")
        if blob_request(token, "GET")[2] != PAYLOAD:
            raise Refused("the existing blob is not the authorized synthetic probe")

    require_denial(
        blob_request(token, "PUT", body=PAYLOAD, first_write=True, expected=(409, 412)),
        duplicate_errors, "Repeat conditional write",
    )
    require_denial(
        blob_request(token, "PUT", body=b'{"overwrite":true}\n', expected=(409,)),
        {(409, "BlobImmutableDueToPolicy")}, "Unconditional overwrite",
    )
    require_denial(
        blob_request(token, "DELETE", expected=(403, 409)),
        {(403, "AuthorizationPermissionMismatch"), (409, "BlobImmutableDueToPolicy")}, "Delete",
    )
    if blob_request(token, "GET")[2] != PAYLOAD:
        raise Refused("synthetic probe differs from the original bytes")
    print("Publisher readback matched the original probe bytes.")


def verify_reader(token):
    if blob_request(token, "GET")[2] != PAYLOAD:
        raise Refused("reader did not observe the original synthetic probe")
    require_denial(
        blob_request(token, "PUT", body=PAYLOAD, first_write=True, expected=(403,)),
        {(403, "AuthorizationPermissionMismatch")}, "Reader write",
    )
    print("Reader readback matched the original probe bytes.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("publisher", "reader", "publisher-develop"))
    mode = parser.parse_args().mode
    assertion = assertion_for(mode)
    publisher_id = os.environ["RECEIPT_PUBLISHER_CLIENT_ID"]
    if mode == "publisher-develop":
        token = exchange(assertion, publisher_id)
        if blob_request(token, "GET")[2] != PAYLOAD:
            raise Refused("existing synthetic probe differs")
        print("Protected develop publisher exchange and existing receipt read passed; no writes.")
    elif mode == "publisher":
        verify_publisher(exchange(assertion, publisher_id))
    else:
        reader_id = os.environ["RECEIPT_READER_CLIENT_ID"]
        if UUID(publisher_id) == UUID(reader_id):
            raise Refused("the probe requires distinct receipt client IDs")
        verify_reader(exchange(assertion, reader_id))
        exchange(assertion, publisher_id, reject_wrong_context=True)


if __name__ == "__main__":
    try:
        main()
    except Refused as error:
        raise SystemExit(str(error)) from None
