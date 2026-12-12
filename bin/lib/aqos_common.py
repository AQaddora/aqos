# SPDX-License-Identifier: Apache-2.0
"""aqos_common — small shared helpers for the AQOS tools (stdlib only).

State lives in $AQOS_HOME (default ~/.aqos). Every JSON write is atomic (temp file + rename) and callers that
read-modify-write take `locked(path)` around it, so two tools (or two copies of one tool) never lose an update.
Tools import this with:  sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "lib"))
"""
import contextlib
import fcntl
import importlib.machinery
import importlib.util
import json
import os
import shlex
import subprocess
import sys
import time

BIN = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))


def home(*parts):
    """Path under $AQOS_HOME (created on demand for the directory part)."""
    base = os.path.expanduser(os.environ.get("AQOS_HOME") or "~/.aqos")
    p = os.path.join(base, *parts)
    os.makedirs(os.path.dirname(p) if parts else p, exist_ok=True)
    return p


def env_str(name, default=""):
    v = os.environ.get(name)
    return default if v is None or v == "" else v


def env_int(name, default):
    try:
        return int(env_str(name, str(default)))
    except ValueError:
        return default


def env_float(name, default):
    try:
        return float(env_str(name, str(default)))
    except ValueError:
        return default


def env_path(name, *default_parts):
    """An env var holding a path, or a default under $AQOS_HOME."""
    v = env_str(name)
    return os.path.expanduser(v) if v else home(*default_parts)


def load_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save_json(path, obj):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = "%s.tmp.%d" % (path, os.getpid())
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    os.replace(tmp, path)


@contextlib.contextmanager
def locked(path):
    """Exclusive advisory lock on <path>.lock for a read-modify-write of <path>."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path + ".lock", "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def log(tool, msg):
    """One UTC-stamped line in $AQOS_HOME/logs/<tool>.log. Never pass secrets here."""
    try:
        with open(home("logs", tool + ".log"), "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), msg))
    except OSError:
        pass


def run_hook(env_name, *args, timeout=60):
    """Run the command in $<env_name> (shell-words) with args appended. Returns (ok, detail); unset hook -> (False, 'unset')."""
    cmd = env_str(env_name)
    if not cmd:
        return False, "%s is not set" % env_name
    try:
        r = subprocess.run(shlex.split(cmd) + [str(a) for a in args], capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, "%s failed: %s" % (env_name, e.__class__.__name__)
    return r.returncode == 0, (r.stdout + r.stderr).strip()[-300:]


def notify_thread(thread, text):
    """Tell an agent thread something through $AQOS_NOTIFY_THREAD_CMD <thread> <text>."""
    return run_hook("AQOS_NOTIFY_THREAD_CMD", thread, text)


def tool_path(name):
    """Absolute path of a sibling tool in bin/."""
    return os.path.join(BIN, name)


def load_tool(name):
    """Import a sibling tool (a script without .py) as a module, e.g. load_tool('aqos-kb')."""
    mod = name.replace("-", "_")
    if mod in sys.modules:
        return sys.modules[mod]
    loader = importlib.machinery.SourceFileLoader(mod, tool_path(name))
    spec = importlib.util.spec_from_loader(mod, loader)
    m = importlib.util.module_from_spec(spec)
    sys.modules[mod] = m
    loader.exec_module(m)
    return m


def parse_time(v):
    """Epoch seconds from an epoch number or an ISO-8601 string (Z allowed); None if empty/unparseable."""
    if v in (None, ""):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    try:
        return float(s)
    except ValueError:
        pass
    from datetime import datetime, timezone
    try:
        d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.timestamp()


def iso(ts=None):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() if ts is None else ts))
