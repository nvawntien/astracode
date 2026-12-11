#!/usr/bin/env python3
"""Fail-closed scoped kubeconfig certificate maintenance for M0-14.

This offline-prepared guest utility changes only the embedded client certificate
for the selected current-context identity. It never creates identities or edits
RBAC. The caller must keep protected services quiescent and verify scoped API
permissions after installation.
"""

import argparse
import base64
import copy
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import stat
import subprocess
import tempfile


RESULT_PREFIX = "M014_CERT_RESULT="
ALLOWED_SERVICES = {"astra-node-permits", "astra-activation", "astra-poller", "astra-attempt-secret"}
GATE_PREFIX = "M014_GATE_RESULT="


def _run(args, *, input_bytes=None):
    return subprocess.run(
        args,
        input=input_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
        timeout=15,
    ).stdout


def _view(kubectl, kubeconfig):
    raw = _run([
        *([kubectl] if isinstance(kubectl, str) else kubectl), "--kubeconfig", str(kubeconfig), "config", "view", "--raw",
        "--minify", "-o", "json",
    ])
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError("kubectl returned an invalid kubeconfig view")
    return value


def _selected_user(value, expected_user):
    current = value.get("current-context")
    contexts = [entry for entry in value.get("contexts", []) if entry.get("name") == current]
    if len(contexts) != 1:
        raise ValueError("current kubeconfig context is missing or ambiguous")
    context = contexts[0].get("context", {})
    if context.get("user") != expected_user:
        raise ValueError("current context does not select the approved scoped identity")
    users = [entry for entry in value.get("users", []) if entry.get("name") == expected_user]
    if len(users) != 1 or not isinstance(users[0].get("user"), dict):
        raise ValueError("approved kubeconfig identity is missing or ambiguous")
    user = users[0]["user"]
    if not user.get("client-key-data") or not user.get("client-certificate-data"):
        raise ValueError("embedded client key and certificate are required")
    clusters = [entry for entry in value.get("clusters", []) if entry.get("name") == context.get("cluster")]
    if len(clusters) != 1:
        raise ValueError("current kubeconfig cluster is missing or ambiguous")
    ca_data = clusters[0].get("cluster", {}).get("certificate-authority-data")
    if not ca_data:
        raise ValueError("embedded cluster trust root is required")
    return users[0], base64.b64decode(user["client-key-data"], validate=True), base64.b64decode(ca_data, validate=True)


def _openssl_text(openssl, args, *, input_bytes=None):
    return _run([openssl, *args], input_bytes=input_bytes).decode("utf-8", "strict").strip()


def _public_key_der(openssl, certificate_path, private_key):
    cert_pem = _run([openssl, "x509", "-in", str(certificate_path), "-pubkey", "-noout"])
    cert_der = _run([openssl, "pkey", "-pubin", "-outform", "DER"], input_bytes=cert_pem)
    key_der = _run([openssl, "pkey", "-passin", "pass:", "-pubout", "-outform", "DER"], input_bytes=private_key)
    return cert_der, key_der


def _preserve_owner(fd, uid, gid):
    if os.geteuid() == 0:
        os.fchown(fd, uid, gid)
        return
    if uid != os.geteuid() or gid not in {os.getegid(), *os.getgroups()}:
        raise ValueError("caller cannot preserve kubeconfig ownership")


def _service_state(systemctl, service):
    raw = _run([
        systemctl, "show", service + ".service", "-p", "LoadState", "-p", "ActiveState",
    ]).decode("utf-8", "strict")
    values = dict(line.split("=", 1) for line in raw.splitlines() if "=" in line)
    if values.get("LoadState") != "loaded" or values.get("ActiveState") not in {"active", "inactive"}:
        raise ValueError("protected maintenance service state is not loaded and stable")
    return values["ActiveState"]


def with_services_quiesced(services, action, *, systemctl="systemctl"):
    """Stop only listed M0-14 units and restore their original active states."""
    services = list(services)
    if not services or len(set(services)) != len(services) or set(services) - ALLOWED_SERVICES:
        raise ValueError("an exact, unique M0-14 service list is required")
    before = {service: _service_state(systemctl, service) for service in services}
    active = [service for service in services if before[service] == "active"]
    result = None
    operation_error = None
    try:
        for service in reversed(active):
            _run([systemctl, "stop", service + ".service"])
            if _service_state(systemctl, service) != "inactive":
                raise RuntimeError("protected service did not stop cleanly")
        result = action()
    except BaseException as error:
        operation_error = error

    restore_errors = []
    for service in active:
        try:
            _run([systemctl, "start", service + ".service"])
            if _service_state(systemctl, service) != "active":
                raise RuntimeError("protected service did not return to its original active state")
        except BaseException as error:
            restore_errors.append(type(error).__name__)
    for service in services:
        if service in active:
            continue
        try:
            if _service_state(systemctl, service) != "inactive":
                restore_errors.append("originally-inactive-service-state-changed")
        except BaseException as error:
            restore_errors.append(type(error).__name__)
    if operation_error and restore_errors:
        raise RuntimeError(
            f"maintenance failed ({type(operation_error).__name__}); service restoration failed ({','.join(restore_errors)})"
        ) from operation_error
    if operation_error:
        raise operation_error
    if restore_errors:
        raise RuntimeError(f"service restoration failed ({','.join(restore_errors)})")
    return result


def _certificate_identity(openssl, certificate_path, ca_bytes, expected_subject,
                          deadline, minimum_remaining_seconds, now=None):
    now = now or datetime.now(timezone.utc)
    subject = _openssl_text(openssl, ["x509", "-in", str(certificate_path), "-noout", "-subject", "-nameopt", "RFC2253"])
    subject = subject.removeprefix("subject=")
    if subject != expected_subject:
        raise ValueError("issued certificate subject differs from the approved identity")
    eku = _openssl_text(openssl, ["x509", "-in", str(certificate_path), "-noout", "-ext", "extendedKeyUsage"])
    if "TLS Web Client Authentication" not in eku and "clientAuth" not in eku:
        raise ValueError("issued certificate lacks client-auth usage")
    not_before_text = _openssl_text(openssl, ["x509", "-in", str(certificate_path), "-noout", "-startdate"])
    not_after_text = _openssl_text(openssl, ["x509", "-in", str(certificate_path), "-noout", "-enddate"])
    date_format = "%b %d %H:%M:%S %Y %Z"
    not_before = datetime.strptime(not_before_text.split("=", 1)[1], date_format).replace(tzinfo=timezone.utc)
    not_after = datetime.strptime(not_after_text.split("=", 1)[1], date_format).replace(tzinfo=timezone.utc)
    if not_before > now:
        raise ValueError("issued certificate is not valid yet")
    if not_after <= now + timedelta(seconds=minimum_remaining_seconds):
        raise ValueError("issued certificate does not cover the required maintenance interval")
    if not_after > deadline:
        raise ValueError("issued certificate exceeds the approved expiry cutoff")
    with tempfile.TemporaryDirectory(prefix="m014-cert-verify-") as scratch:
        ca_path = Path(scratch) / "cluster-ca.pem"
        ca_path.write_bytes(ca_bytes)
        ca_path.chmod(0o600)
        _run([openssl, "verify", "-purpose", "sslclient", "-CAfile", str(ca_path), str(certificate_path)])
    return not_before, not_after


def _same_except_certificate(before, after, expected_user, certificate_bytes):
    expected = copy.deepcopy(before)
    entry = next(item for item in expected["users"] if item["name"] == expected_user)
    entry["user"]["client-certificate-data"] = base64.b64encode(certificate_bytes).decode("ascii")
    if after != expected:
        raise ValueError("candidate kubeconfig changed fields outside the selected client certificate")


def install(kubeconfig, certificate, *, expected_user, expected_subject,
            expiry_cutoff, minimum_remaining_seconds, backup, kubectl="kubectl",
            openssl="openssl", apply=False, now=None, client_ca=None,
            client_ca_sha256=None, expected_issuer=None):
    kubeconfig = Path(kubeconfig)
    certificate = Path(certificate)
    backup = Path(backup)
    if not kubeconfig.is_file() or kubeconfig.is_symlink():
        raise ValueError("regular non-symlink kubeconfig required")
    if not certificate.is_file() or certificate.is_symlink():
        raise ValueError("regular non-symlink issued certificate required")
    info = kubeconfig.stat()
    if info.st_nlink != 1 or info.st_mode & 0o027:
        raise ValueError("private kubeconfig with a single link is required")
    if backup.parent.resolve() != kubeconfig.parent.resolve() or backup.exists() or backup.is_symlink():
        raise ValueError("new unique backup path in the kubeconfig directory is required")
    if minimum_remaining_seconds <= 0:
        raise ValueError("positive certificate lifetime reserve is required")
    original = kubeconfig.read_bytes()
    original_sha = hashlib.sha256(original).hexdigest()
    before = _view(kubectl, kubeconfig)
    user, private_key, ca_bytes = _selected_user(before, expected_user)
    if client_ca is not None:
        client_ca_path = Path(client_ca)
        if client_ca_path.is_symlink() or not client_ca_path.is_file():
            raise ValueError("regular client CA certificate required")
        ca_bytes = client_ca_path.read_bytes()
        if not re.fullmatch(r"[0-9a-f]{64}", client_ca_sha256 or "") or hashlib.sha256(ca_bytes).hexdigest() != client_ca_sha256:
            raise ValueError("client CA certificate does not match its verified fingerprint")
    elif client_ca_sha256 is not None:
        raise ValueError("client CA path is required with its fingerprint")
    certificate_bytes = certificate.read_bytes()
    if not certificate_bytes.endswith(b"\n"):
        raise ValueError("issued certificate must be a complete PEM file ending in newline")
    deadline = datetime.fromisoformat(expiry_cutoff.replace("Z", "+00:00"))
    if deadline.tzinfo is None:
        raise ValueError("expiry cutoff must include a timezone")
    not_before, not_after = _certificate_identity(
        openssl, certificate, ca_bytes, expected_subject, deadline.astimezone(timezone.utc),
        minimum_remaining_seconds, now=now,
    )
    if expected_issuer is not None:
        issuer = _openssl_text(openssl, ['x509', '-in', str(certificate), '-noout', '-issuer', '-nameopt', 'RFC2253']).removeprefix('issuer=')
        if issuer != expected_issuer:
            raise ValueError('issued certificate issuer differs')
    cert_der, key_der = _public_key_der(openssl, certificate, private_key)
    if cert_der != key_der:
        raise ValueError("issued certificate public key does not match the existing private key")
    expected_cert = base64.b64encode(certificate_bytes).decode("ascii")
    if user["user"].get("client-certificate-data") == expected_cert:
        return {
            "status": "already-installed",
            "username": expected_user,
            "certificate_sha256": hashlib.sha256(certificate_bytes).hexdigest(),
            "not_after": not_after.isoformat().replace("+00:00", "Z"),
            "kubeconfig_sha256": original_sha,
        }
    if not apply:
        return {
            "status": "validated",
            "username": expected_user,
            "certificate_sha256": hashlib.sha256(certificate_bytes).hexdigest(),
            "not_after": not_after.isoformat().replace("+00:00", "Z"),
            "kubeconfig_sha256": original_sha,
        }

    candidate_name = None
    backup_created = False
    replaced = False
    try:
        with tempfile.NamedTemporaryFile(prefix=f".{kubeconfig.name}.m014-", dir=kubeconfig.parent, delete=False) as output:
            candidate = Path(output.name)
            candidate_name = output.name
            output.write(original)
            output.flush()
            os.fchmod(output.fileno(), stat.S_IMODE(info.st_mode))
            _preserve_owner(output.fileno(), info.st_uid, info.st_gid)
            os.fsync(output.fileno())
        subprocess.run(
            [*([kubectl] if isinstance(kubectl, str) else kubectl), "--kubeconfig", str(candidate), "config", "set-credentials", expected_user,
             "--client-certificate=" + str(certificate), "--embed-certs=true"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True, timeout=15,
        )
        os.chmod(candidate, stat.S_IMODE(info.st_mode))
        if os.geteuid() == 0:
            os.chown(candidate, info.st_uid, info.st_gid)
        elif candidate.stat().st_uid != info.st_uid or candidate.stat().st_gid != info.st_gid:
            raise ValueError("temporary kubeconfig ownership differs")
        after = _view(kubectl, candidate)
        _same_except_certificate(before, after, expected_user, certificate_bytes)
        if hashlib.sha256(kubeconfig.read_bytes()).hexdigest() != original_sha:
            raise ValueError("kubeconfig changed during maintenance")

        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        fd = os.open(backup, flags, stat.S_IMODE(info.st_mode))
        backup_created = True
        try:
            _preserve_owner(fd, info.st_uid, info.st_gid)
            os.fchmod(fd, stat.S_IMODE(info.st_mode))
            with os.fdopen(fd, "wb", closefd=False) as stream:
                stream.write(original)
                stream.flush()
                os.fsync(stream.fileno())
        finally:
            os.close(fd)

        os.replace(candidate, kubeconfig)
        candidate_name = None
        replaced = True
        directory_fd = os.open(kubeconfig.parent, os.O_DIRECTORY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
        installed = _view(kubectl, kubeconfig)
        _same_except_certificate(before, installed, expected_user, certificate_bytes)
        installed_info = kubeconfig.stat()
        if (installed_info.st_uid, installed_info.st_gid, stat.S_IMODE(installed_info.st_mode)) != (
            info.st_uid, info.st_gid, stat.S_IMODE(info.st_mode)
        ):
            raise ValueError("installed kubeconfig ownership or mode changed")
        result = {
            "status": "installed",
            "username": expected_user,
            "certificate_sha256": hashlib.sha256(certificate_bytes).hexdigest(),
            "not_after": not_after.isoformat().replace("+00:00", "Z"),
            "kubeconfig_sha256": hashlib.sha256(kubeconfig.read_bytes()).hexdigest(),
            "backup": str(backup),
        }
        return result
    except Exception:
        if candidate_name:
            Path(candidate_name).unlink(missing_ok=True)
        if replaced and backup_created:
            if hashlib.sha256(backup.read_bytes()).hexdigest() != original_sha:
                raise RuntimeError("atomic rollback backup failed verification")
            with tempfile.NamedTemporaryFile(prefix=f".{kubeconfig.name}.m014-rollback-", dir=kubeconfig.parent, delete=False) as restore:
                restore_name = restore.name
                restore.write(original)
                restore.flush()
                os.fchmod(restore.fileno(), stat.S_IMODE(info.st_mode))
                _preserve_owner(restore.fileno(), info.st_uid, info.st_gid)
                os.fsync(restore.fileno())
            os.replace(restore_name, kubeconfig)
            rollback_fd = os.open(kubeconfig.parent, os.O_DIRECTORY)
            try:
                os.fsync(rollback_fd)
            finally:
                os.close(rollback_fd)
        elif backup_created and hashlib.sha256(kubeconfig.read_bytes()).hexdigest() == original_sha:
            backup.unlink(missing_ok=True)
        raise


def _response_texts(raw):
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8", "strict")
    if isinstance(raw, str):
        candidate = raw.strip()
        if candidate.startswith(("{", "[")):
            try:
                return _response_texts(json.loads(candidate))
            except json.JSONDecodeError:
                pass
        return [raw]
    if isinstance(raw, dict):
        texts = []
        for key in ("message", "stdout", "value"):
            if key in raw:
                texts.extend(_response_texts(raw[key]))
        return texts
    if isinstance(raw, (list, tuple)):
        return [text for item in raw for text in _response_texts(item)]
    raise ValueError("guest response must contain bytes, text, or Azure command result fields")


def parse_operation_marker(raw, *, prefix, expected_operation_id, allowed_statuses, expected_csr_name=None):
    """Require one exact operation marker and reject Azure guest errors."""
    parsed = raw
    if isinstance(parsed, bytes):
        parsed = parsed.decode('utf-8', 'strict')
    if isinstance(parsed, str) and parsed.lstrip().startswith('{'):
        parsed = json.loads(parsed)
    if isinstance(parsed, dict) and 'value' in parsed:
        rows = parsed['value']
        if not isinstance(rows, list) or not rows or any(
            not isinstance(row, dict) or row.get('level') != 'Info' or
            row.get('code') != 'ProvisioningState/succeeded' for row in rows
        ):
            raise ValueError('Azure Run Command did not report successful guest execution')
    matches = [
        line[len(prefix):]
        for text in _response_texts(raw)
        for line in text.splitlines()
        if line.startswith(prefix)
    ]
    if len(matches) != 1:
        raise ValueError("guest response must contain exactly one maintenance result marker")
    value = json.loads(matches[0])
    if not isinstance(value, dict):
        raise ValueError("guest maintenance result must be a JSON object")
    if value.get("status") not in set(allowed_statuses):
        raise ValueError("guest maintenance did not report a successful terminal state")
    if expected_operation_id is not None and value.get("operation_id") != expected_operation_id:
        raise ValueError("guest result is bound to a different maintenance operation")
    if expected_csr_name is not None and value.get('csr_name') != expected_csr_name:
        raise ValueError('guest result is bound to a different CSR')
    return value


def parse_guest_result(raw, *, expected_operation_id=None,
                       allowed_statuses=("installed", "already-installed")):
    """Require one successful guest marker from Azure CLI bytes, text, or JSON."""
    return parse_operation_marker(raw, prefix=RESULT_PREFIX, expected_operation_id=expected_operation_id,
                                  allowed_statuses=allowed_statuses)


def deadline_gate(cutoff, phase_seconds, cleanup_reserve_seconds, *, now=None):
    now = now or datetime.now(timezone.utc)
    deadline = datetime.fromisoformat(cutoff.replace("Z", "+00:00"))
    if (deadline.tzinfo is None or now.tzinfo is None or
        type(phase_seconds) is not int or phase_seconds <= 0 or
        type(cleanup_reserve_seconds) is not int or cleanup_reserve_seconds < 1200):
        raise ValueError("timezone-bound cutoff, integer phase and at least twenty minutes of cleanup are required")
    remaining = (deadline.astimezone(timezone.utc) - now.astimezone(timezone.utc)).total_seconds()
    required = phase_seconds + cleanup_reserve_seconds
    if remaining < required:
        raise ValueError("insufficient authorized time for this phase and reserved cleanup")
    return {"status": "continue", "remaining_seconds": int(remaining),
            "phase_seconds": phase_seconds, "cleanup_reserve_seconds": cleanup_reserve_seconds}


def build_run_command_payload(source_path, install_arguments, operation_id):
    """Build a single noninteractive shell payload for Azure CLI's @file input."""
    if not re.fullmatch(r"[A-Za-z0-9._-]{8,80}", operation_id):
        raise ValueError("unique maintenance operation ID is invalid")
    arguments = list(install_arguments)
    if not arguments or arguments[0] != "--kubeconfig" or "--apply" not in arguments:
        raise ValueError("payload must contain the approved kubeconfig install arguments and --apply")
    if "--operation-id" in arguments or ("--service" not in arguments and "--already-quiesced" not in arguments):
        raise ValueError("payload must bind its operation and protected-service quiescence")
    for flag in ("--client-ca", "--client-ca-sha256", "--expected-issuer"):
        if arguments.count(flag) != 1 or arguments.index(flag) + 1 >= len(arguments) or arguments[arguments.index(flag) + 1].startswith('--'):
            raise ValueError("payload must bind the client signer CA and issuer")
    if any("\x00" in item or "\n" in item or "\r" in item for item in arguments):
        raise ValueError("payload arguments must be single-line values")
    source = Path(source_path).read_text(encoding="utf-8")
    token = "M014_GUEST_SOURCE_" + hashlib.sha256((operation_id + source).encode()).hexdigest()[:24]
    if any(line == token for line in source.splitlines()):
        raise ValueError("guest source conflicts with the generated heredoc delimiter")
    argv = ["install", *arguments, "--operation-id", operation_id]
    return "set -eu\npython3 - " + shlex.join(argv) + " <<'" + token + "'\n" + source + "\n" + token + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    command = sub.add_parser("install")
    command.add_argument("--kubeconfig", required=True)
    command.add_argument("--certificate", required=True)
    command.add_argument("--username", required=True)
    command.add_argument("--operation-id", required=True)
    command.add_argument("--subject", required=True)
    command.add_argument("--expiry-cutoff", required=True)
    command.add_argument("--minimum-remaining-seconds", required=True, type=int)
    command.add_argument("--backup", required=True)
    command.add_argument("--kubectl", default="kubectl")
    command.add_argument("--k3s", action="store_true")
    command.add_argument("--openssl", default="openssl")
    command.add_argument("--client-ca")
    command.add_argument("--client-ca-sha256")
    command.add_argument("--expected-issuer")
    command.add_argument("--systemctl", default="systemctl")
    command.add_argument("--service", action="append", default=[])
    command.add_argument("--already-quiesced", action="store_true")
    command.add_argument("--apply", action="store_true")
    gate = sub.add_parser("gate")
    gate.add_argument("--cutoff", required=True)
    gate.add_argument("--phase-seconds", required=True, type=int)
    gate.add_argument("--cleanup-reserve-seconds", required=True, type=int)
    package = sub.add_parser("package")
    package.add_argument("--output", required=True)
    package.add_argument("--operation-id", required=True)
    package.add_argument("install_arguments", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    try:
        if args.command == "gate":
            result = deadline_gate(args.cutoff, args.phase_seconds, args.cleanup_reserve_seconds)
            print(GATE_PREFIX + json.dumps(result, sort_keys=True, separators=(",", ":")))
            return 0
        if not re.fullmatch(r"[A-Za-z0-9._-]{8,80}", args.operation_id):
            raise ValueError("unique maintenance operation ID is invalid")
        if args.command == "package":
            install_args = args.install_arguments
            if install_args and install_args[0] == "--":
                install_args = install_args[1:]
            payload = build_run_command_payload(Path(__file__).resolve(), install_args, args.operation_id).encode()
            output = Path(args.output)
            fd = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            try:
                os.fchmod(fd, 0o600)
                with os.fdopen(fd, "wb", closefd=False) as stream:
                    stream.write(payload)
                    stream.flush()
                    os.fsync(stream.fileno())
            finally:
                os.close(fd)
            print("M014_PACKAGE_RESULT=" + json.dumps({
                "status": "prepared", "operation_id": args.operation_id,
                "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
            }, sort_keys=True, separators=(",", ":")))
            return 0
        if args.apply and not args.service and not args.already_quiesced:
            raise ValueError("installation requires an explicit protected-service quiescence assertion")
        operation = lambda: install(
            args.kubeconfig, args.certificate, expected_user=args.username,
            expected_subject=args.subject, expiry_cutoff=args.expiry_cutoff,
            minimum_remaining_seconds=args.minimum_remaining_seconds,
            backup=args.backup, kubectl=[args.kubectl, 'kubectl'] if args.k3s else args.kubectl, openssl=args.openssl,
            apply=args.apply, client_ca=args.client_ca,
            client_ca_sha256=args.client_ca_sha256, expected_issuer=args.expected_issuer,
        )
        result = with_services_quiesced(args.service, operation, systemctl=args.systemctl) if args.service else operation()
        result["operation_id"] = args.operation_id
        print(RESULT_PREFIX + json.dumps(result, sort_keys=True, separators=(",", ":")))
        return 0
    except Exception as error:
        prefix = GATE_PREFIX if args.command == "gate" else ("M014_PACKAGE_RESULT=" if args.command == "package" else RESULT_PREFIX)
        status = "blocked" if args.command == "gate" else ("refused" if args.command == "package" else "failed")
        print(prefix + json.dumps({"status": status, "error": type(error).__name__}, separators=(",", ":")))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
