"""Property-based tests verifying Rust/Python 1:1 parity and invariants."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from contra_lex.rust_core.fallback import (
    profile_zipf_mandelbrot,
    score_contra_proferentem,
)
from contra_lex.rust_core.worker import (
    find_worker_binary,
    profile_zipf_mandelbrot_with_backend,
    score_contra_proferentem_with_backend,
)


@given(st.text(max_size=500))
@settings(max_examples=40, deadline=None)
def test_contra_rust_python_parity(text: str) -> None:
    py_res = score_contra_proferentem(text)
    assert 0.0 <= py_res["asymmetry_score"] <= 100.0
    assert py_res["risk_grade"] in {"LOW", "MODERATE", "HIGH", "CRITICAL"}
    if find_worker_binary() is not None:
        rust_res, backend = score_contra_proferentem_with_backend(text)
        assert backend == "rust"
        assert rust_res == py_res


@given(st.text(max_size=500))
@settings(max_examples=40, deadline=None)
def test_zipf_rust_python_parity(text: str) -> None:
    py_res = profile_zipf_mandelbrot(text)
    assert 0.0 <= py_res["type_token_ratio"] <= 1.0
    assert py_res["shannon_entropy"] >= 0.0
    if find_worker_binary() is not None:
        rust_res, backend = profile_zipf_mandelbrot_with_backend(text)
        assert backend == "rust"
        assert rust_res == py_res
