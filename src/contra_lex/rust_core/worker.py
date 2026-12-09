"""Leak-free hex-framed stdio client for Pure Safe Rust contra-lex-worker --worker."""
from __future__ import annotations

import atexit
import contextlib
import json
import os
import shutil
import subprocess  # nosec B404
import sys
import threading
import weakref
from pathlib import Path
from typing import Any

from contra_lex.rust_core.fallback import (
    profile_zipf_mandelbrot as _py_zipf,
)
from contra_lex.rust_core.fallback import (
    score_contra_proferentem as _py_contra,
)

_BIN_NAME = "contra-lex-worker"


def is_rust_disabled() -> bool:
    """Return True if CONTRA_LEX_DISABLE_RUST is enabled."""
    val = os.environ.get("CONTRA_LEX_DISABLE_RUST", "").strip().lower()
    return val in {"1", "true", "yes", "on"}


def find_worker_binary() -> Path | None:
    """Locate the compiled contra-lex-worker binary unless disabled."""
    if is_rust_disabled():
        return None
    exe = ".exe" if sys.platform == "win32" else ""
    bin_name = f"{_BIN_NAME}{exe}"
    here = Path(__file__).resolve()
    pkg_dir = here.parents[1]
    repo_root = here.parents[3] if len(here.parents) > 3 else pkg_dir.parent
    candidates = [
        pkg_dir / bin_name,
        repo_root / "rust" / "target" / "release" / bin_name,
        repo_root / "rust" / "target" / "debug" / bin_name,
    ]
    for cand in candidates:
        if cand.is_file():
            return cand
    found = shutil.which(bin_name)
    return Path(found) if found else None


def _terminate_proc_safely(
    proc: subprocess.Popen[str] | None, *, force_kill: bool = False
) -> None:
    if proc is None:
        return
    for stream in (proc.stdin, proc.stdout):
        if stream is not None:
            with contextlib.suppress(BrokenPipeError, OSError):
                stream.close()
    if proc.poll() is None:
        try:
            if force_kill:
                proc.kill()
            else:
                proc.terminate()
            proc.wait(timeout=2.0)
        except (OSError, subprocess.SubprocessError):
            with contextlib.suppress(OSError, subprocess.SubprocessError):
                proc.kill()
                proc.wait(timeout=1.0)
    else:
        with contextlib.suppress(OSError, subprocess.SubprocessError):
            proc.wait(timeout=2.0)


def _terminate_proc_box(proc_box: list[subprocess.Popen[str] | None]) -> None:
    proc = proc_box[0]
    proc_box[0] = None
    _terminate_proc_safely(proc)


class _RustWorkerClient:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._proc_box: list[subprocess.Popen[str] | None] = [None]
        self._bin_path: Path | None = None
        self._finalizer = weakref.finalize(self, _terminate_proc_box, self._proc_box)

    @property
    def _proc(self) -> subprocess.Popen[str] | None:
        return self._proc_box[0]

    @_proc.setter
    def _proc(self, value: subprocess.Popen[str] | None) -> None:
        self._proc_box[0] = value

    def close(self) -> None:
        with self._lock:
            _terminate_proc_box(self._proc_box)
            self._bin_path = None

    def _ensure_proc(self) -> subprocess.Popen[str] | None:
        binary = find_worker_binary()
        if binary is None:
            if self._proc is not None:
                _terminate_proc_box(self._proc_box)
            self._bin_path = None
            return None
        if self._proc is not None:
            if self._proc.poll() is None and self._bin_path == binary:
                return self._proc
            _terminate_proc_box(self._proc_box)
        try:
            proc = subprocess.Popen(  # nosec B603
                [str(binary), "--worker"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                encoding="utf-8",
            )
        except OSError:
            self._proc = None
            self._bin_path = None
            return None
        self._proc = proc
        self._bin_path = binary
        return proc

    def call(self, op: str, text: str) -> dict[str, Any] | None:
        payload_hex = text.encode("utf-8").hex()
        line = f"{op}:{payload_hex}\n"
        with self._lock:
            proc = self._ensure_proc()
            if proc is None or proc.stdin is None or proc.stdout is None:
                return None
            try:
                proc.stdin.write(line)
                proc.stdin.flush()
                resp = proc.stdout.readline()
            except (BrokenPipeError, OSError, ValueError):
                _terminate_proc_box(self._proc_box)
                self._bin_path = None
                return None
            if not resp:
                _terminate_proc_box(self._proc_box)
                self._bin_path = None
                return None
            resp_str = resp.strip()
            if not resp_str.startswith("OK:"):
                return None
            try:
                raw_json = bytes.fromhex(resp_str[3:]).decode("utf-8")
                parsed = json.loads(raw_json)
                if isinstance(parsed, dict):
                    return parsed
                return None
            except (ValueError, json.JSONDecodeError):
                return None


_CLIENT = _RustWorkerClient()
atexit.register(_CLIENT.close)


def close_worker() -> None:
    """Terminate the persistent Rust worker subprocess if running."""
    _CLIENT.close()


def score_contra_proferentem_with_backend(text: str) -> tuple[dict[str, Any], str]:
    """Run Contra Proferentem scorer via Rust worker or Python fallback."""
    rust_res = _CLIENT.call("contra_score", text)
    if rust_res is not None:
        return rust_res, "rust"
    return _py_contra(text), "python"


def profile_zipf_mandelbrot_with_backend(text: str) -> tuple[dict[str, Any], str]:
    """Run Zipf-Mandelbrot profiler via Rust worker or Python fallback."""
    rust_res = _CLIENT.call("zipf_profile", text)
    if rust_res is not None:
        return rust_res, "rust"
    return _py_zipf(text), "python"
