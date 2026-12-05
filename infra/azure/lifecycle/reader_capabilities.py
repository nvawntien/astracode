"""A v2 host must attest the separately approved, hash-bound reader installation."""
import hashlib
import json
from pathlib import Path
import re
import stat

from node_state import RecoveryRequired

CAPABILITIES = Path("/etc/astracode/reader-capabilities.json")
PREFIX = Path("/usr/local/libexec/astra")
FORMATS = ["application/vnd.astracode.release.v1+json", "application/vnd.astracode.release.v2+json"]
CRITICAL_APP = {
    "policy.py", "transport.py", "release_catalog.py", "configuration.py",
    "reader_capabilities.py", "telemetry_storage.py", "telemetry_runtime.py",
    "operator_access.py", "edge_lease.py", "host_services.py", "activation_record.py",
    "kube_rollout.py", "authority.py", "app_rollout.py", "components.lock.json",
}
CRITICAL_NODE = {"node_agent.py", "node_state.py", "permits.py", "configuration.py",
                 "telemetry_storage.py", "observer_proxy.py"}


def trusted(path):
    info = path.stat()
    if (path.is_symlink() or path.resolve(strict=True) != path
            or not stat.S_ISREG(info.st_mode) or info.st_uid != 0
            or info.st_mode & 0o022 or info.st_size > 1024 * 1024):
        raise RecoveryRequired("host reader file is not protected")
    return path.read_bytes()


def require_v2(path=None):
    path = path or CAPABILITIES
    try:
        value = json.loads(trusted(path))
        if (set(value) != {"format", "package_sha256", "formats", "files"}
                or type(value["format"]) is not int or value["format"] != 1
                or value["formats"] != FORMATS
                or not re.fullmatch("[a-f0-9]{64}", value["package_sha256"])):
            raise RecoveryRequired("compatible host reader capability required")
        application = PREFIX / ("app-" + value["package_sha256"])
        if (application.is_symlink() or application.stat().st_uid != 0
                or application.stat().st_mode & 0o022
                or (PREFIX / "app").resolve(strict=True) != application):
            raise RecoveryRequired("selected App reader package differs")
        required = {str(application / name) for name in CRITICAL_APP}
        required |= {str(PREFIX / name) for name in CRITICAL_NODE}
        if not required <= set(value["files"]):
            raise RecoveryRequired("incomplete v2 host reader installation")
        for name, expected in value["files"].items():
            target = Path(name)
            if (target.is_symlink() or not target.is_relative_to(PREFIX)
                    or not re.fullmatch("[a-f0-9]{64}", expected)
                    or hashlib.sha256(trusted(target)).hexdigest() != expected):
                raise RecoveryRequired("host reader hash differs")
        return value
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise RecoveryRequired("verified compatible host readers required before v2 selection") from error
