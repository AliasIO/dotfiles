"""Private, per-user discovery state. Never store issue bodies or credentials."""

import fcntl
import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path

HOME = Path.home() / ".codex/audits/wappalyzer/catalog-discovery"
EXTENSION = Path.home() / "Projects/wappalyzer/extension"


def load(path, default=None):
    if default is not None and not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, value):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        dir=path.parent, mode="w", encoding="utf-8", delete=False
    ) as f:
        json.dump(value, f, ensure_ascii=False, separators=(",", ":"))
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


@contextmanager
def locked():
    os.umask(0o077)
    HOME.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (HOME / ".lock").open("a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
