"""Integration tests for CLI, Rust worker, and 6-tool MCP server."""

from __future__ import annotations

import json
from pathlib import Path

from contra_lex.cli import main as cli_main
from contra_lex.mcp_server import MAX_MCP_CHARS, TOOLS, handle_rpc_request
from contra_lex.rust_core.worker import (
    close_worker,
    find_worker_binary,
    profile_zipf_mandelbrot_with_backend,
    score_contra_proferentem_with_backend,
)


def test_rust_worker_and_fallback_switch(monkeypatch: object) -> None:
    text = "Customer shall pay fees. Provider may terminate at any time in its sole discretion."
    res_rust, backend_rust = score_contra_proferentem_with_backend(text)
    if find_worker_binary() is not None:
        assert backend_rust == "rust"
    close_worker()

    monkeypatch.setenv("CONTRA_LEX_DISABLE_RUST", "1")  # type: ignore[attr-defined]
    res_py, backend_py = score_contra_proferentem_with_backend(text)
    zipf_py, zipf_backend = profile_zipf_mandelbrot_with_backend(text)
    assert backend_py == "python"
    assert zipf_backend == "python"
    assert res_rust == res_py
    assert zipf_py["total_tokens"] > 0


def test_cli_subcommands(tmp_path: Path, capsys: object) -> None:
    sla = tmp_path / "sla.md"
    sla.write_text("Customer shall indemnify Provider without liability.", encoding="utf-8")
    assert cli_main(["contract", str(sla)]) == 0
    out = capsys.readouterr().out  # type: ignore[attr-defined]
    assert "asymmetry_score" in out

    eng = tmp_path / "eng.md"
    leg = tmp_path / "leg.md"
    eng.write_text("Deletion is soft-delete tombstone.", encoding="utf-8")
    leg.write_text("Deletion is permanent irreversible purge.", encoding="utf-8")
    assert cli_main(["chirality", "--spec", f"engineering={eng}", "--spec", f"legal={leg}"]) == 0
    assert cli_main(["consensus", "--text", "Everyone agrees, no objections."]) == 0
    assert cli_main(["zipf", "--text", "one two two three three three"]) == 0


def test_mcp_six_tools_and_truncation() -> None:
    init_resp = handle_rpc_request(
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}
    )
    assert init_resp is not None
    assert init_resp["result"]["serverInfo"]["name"] == "contra-lex-mcp"

    list_resp = handle_rpc_request(
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
    )
    assert list_resp is not None
    assert len(list_resp["result"]["tools"]) == 6
    names = {t["name"] for t in TOOLS}
    assert names == {
        "contra_audit_contract",
        "contra_detect_chirality",
        "contra_consensus_contour",
        "contra_zipf_profile",
        "contra_refract_glossary",
        "contra_full_report",
    }

    big_text = " ".join(f"ClauseTerm{i} shall indemnify Provider." for i in range(400))
    call_resp = handle_rpc_request(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "contra_audit_contract", "arguments": {"text": big_text}},
        }
    )
    assert call_resp is not None
    payload = call_resp["result"]["content"][0]["text"]
    assert len(payload) <= MAX_MCP_CHARS
    assert (
        json.loads(
            handle_rpc_request(
                {
                    "jsonrpc": "2.0",
                    "id": 4,
                    "method": "tools/call",
                    "params": {
                        "name": "contra_zipf_profile",
                        "arguments": {"text": "hello world hello"},
                    },
                }
            )["result"]["content"][0]["text"]
        )["zipf_profile"]["total_tokens"]
        == 3
    )
