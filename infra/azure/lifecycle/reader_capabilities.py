"""Read-only proof of the separately approved, exact compatible host installation."""
from pathlib import Path

from node_state import RecoveryRequired
from reader_package import CAP, FORMATS, NODE_MODULES, APP_MODULES, capability

CAPABILITIES = Path('/') / CAP
PREFIX = Path('/usr/local/libexec/astra')
CRITICAL_APP = {name + '.py' for name in APP_MODULES} | {'policy.py', 'transport.py', 'components.lock.json'}
CRITICAL_NODE = {name + '.py' for name in NODE_MODULES}


def require_v2(path=None, *, root=Path('/'), role='app'):
    if path is not None and path != root / CAP:
        raise RecoveryRequired('unexpected host capability location')
    try:
        return capability(root, role)
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise RecoveryRequired('verified compatible host readers required before v2 selection') from error
