"""Fuzz tests for resilience against arbitrary text and malformed RPC inputs."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from contra_lex.chirality import detect_chirality
from contra_lex.consensus import analyze_consensus_contour
from contra_lex.contract import audit_contract
from contra_lex.mcp_server import handle_rpc_request


@given(st.text(max_size=400))
@settings(max_examples=30, deadline=None)
def test_fuzz_contract_and_consensus(text: str) -> None:
    c_rep = audit_contract(text)
    r_rep = analyze_consensus_contour(text)
    assert 0.0 <= c_rep.asymmetry_score <= 100.0
    assert 0.0 <= r_rep.consensus_illusion_score <= 100.0


@given(st.dictionaries(st.text(min_size=1, max_size=20), st.text(max_size=200), max_size=4))
@settings(max_examples=25, deadline=None)
def test_fuzz_chirality(docs: dict[str, str]) -> None:
    rep = detect_chirality(docs)
    assert 0.0 <= rep.chirality_index <= 100.0


@given(st.text(max_size=100))
@settings(max_examples=25, deadline=None)
def test_fuzz_mcp_unknown_method(method: str) -> None:
    resp = handle_rpc_request({"jsonrpc": "2.0", "id": 99, "method": method, "params": {}})
    if method != "notifications/initialized":
        assert resp is not None
        assert "jsonrpc" in resp
