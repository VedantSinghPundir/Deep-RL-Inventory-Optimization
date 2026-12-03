"""Record code version, package versions and config hash next to every result."""

import datetime
import json
import platform
import socket
import subprocess
import sys
from pathlib import Path

from configs.experiment import config_hash

_PACKAGES = [
    "numpy", "scipy", "pandas", "sklearn", "joblib",
    "gymnasium", "stable_baselines3", "torch",
]


def _git(*args):
    try:
        out = subprocess.run(
            ["git", *args], capture_output=True, text=True, timeout=10
        )
        return out.stdout.strip() if out.returncode == 0 else None
    except Exception:
        return None


def package_versions():
    versions = {}
    for name in _PACKAGES:
        try:
            mod = __import__(name)
            versions[name] = getattr(mod, "__version__", "unknown")
        except Exception:
            versions[name] = None
    return versions


def collect_meta(extra=None):
    # Generated outputs must not count as "uncommitted code", otherwise writing the first
    # final-test CSV would block the next scenario.
    status = _git("status", "--porcelain", "--", ".",
                  ":(exclude)results", ":(exclude)runs", ":(exclude)logs", ":(exclude)models")
    meta = {
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "git_commit": _git("rev-parse", "HEAD"),
        "git_tag": _git("describe", "--tags", "--exact-match"),
        "git_dirty": bool(status) if status is not None else None,
        "config_hash": config_hash(),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "hostname": socket.gethostname(),
        "packages": package_versions(),
    }
    if extra:
        meta.update(extra)
    return meta


def write_meta(path, extra=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    meta = collect_meta(extra)
    path.write_text(json.dumps(meta, indent=2, default=str))
    return meta


def frozen_tag_exists(tag="v1-frozen"):
    out = _git("tag", "-l", tag)
    return bool(out)
