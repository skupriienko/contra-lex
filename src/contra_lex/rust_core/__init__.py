"""Pure Safe Rust worker bridge and 1:1 Python fallback parity exports."""

from __future__ import annotations

from contra_lex.rust_core.fallback import (
    profile_zipf_mandelbrot,
    score_contra_proferentem,
)
from contra_lex.rust_core.worker import (
    close_worker,
    find_worker_binary,
    is_rust_disabled,
    profile_zipf_mandelbrot_with_backend,
    score_contra_proferentem_with_backend,
)

__all__ = [
    "close_worker",
    "find_worker_binary",
    "is_rust_disabled",
    "profile_zipf_mandelbrot",
    "profile_zipf_mandelbrot_with_backend",
    "score_contra_proferentem",
    "score_contra_proferentem_with_backend",
]
