"""6-tool Stdio JSON-RPC 2.0 MCP server for Contra-Lex (MAX_MCP_CHARS=8000)."""

from __future__ import annotations

import json
import sys
from typing import Any

from contra_lex.chirality import detect_chirality
from contra_lex.consensus import analyze_consensus_contour
from contra_lex.contract import audit_contract
from contra_lex.rust_core.worker import profile_zipf_mandelbrot_with_backend

MAX_MCP_CHARS = 8000
PROTOCOL_VERSION = "2024-11-05"

TOOLS: list[dict[str, Any]] = [
    {
        "name": "contra_audit_contract",
        "description": "Audit a contract, SLA, DPA, or ToS for Contra Proferentem asymmetry and undefined terms.",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string", "description": "Contract text or Markdown."}},
            "required": ["text"],
        },
    },
    {
        "name": "contra_detect_chirality",
        "description": "Detect cross-team Semantic Chirality where specs invert shared operational terms.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "docs": {
                    "type": "object",
                    "additionalProperties": {"type": "string"},
                    "description": "Mapping of domain name to spec text.",
                }
            },
            "required": ["docs"],
        },
    },
    {
        "name": "contra_consensus_contour",
        "description": "Detect Abilene-paradox false consensus and passive-conflict hedging contours in RFCs/ADRs.",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string", "description": "RFC or ADR text."}},
            "required": ["text"],
        },
    },
    {
        "name": "contra_zipf_profile",
        "description": "Profile token frequencies, Shannon entropy, and Zipf-Mandelbrot exponents.",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string", "description": "Input document text."}},
            "required": ["text"],
        },
    },
    {
        "name": "contra_refract_glossary",
        "description": "Generate a cross-team Refraction glossary mapping chiral terms to canonical aliases.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "docs": {
                    "type": "object",
                    "additionalProperties": {"type": "string"},
                    "description": "Mapping of domain name to spec text.",
                }
            },
            "required": ["docs"],
        },
    },
    {
        "name": "contra_full_report",
        "description": "Run combined contract, Zipf, chirality, and consensus audit in one call.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "contract_text": {"type": "string"},
                "rfc_text": {"type": "string"},
                "docs": {"type": "object", "additionalProperties": {"type": "string"}},
            },
        },
    },
]


def _truncate_text(payload: str, limit: int = MAX_MCP_CHARS) -> str:
    if len(payload) <= limit:
        return payload
    suffix = "\n...[truncated to MAX_MCP_CHARS=8000]"
    return payload[: limit - len(suffix)] + suffix


def call_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Execute one of the 6 Contra-Lex MCP tools and return bounded JSON."""
    if name == "contra_audit_contract":
        text = str(arguments.get("text", ""))
        result: Any = audit_contract(text).to_dict()
    elif name == "contra_detect_chirality":
        docs_raw = arguments.get("docs", {})
        docs = {str(k): str(v) for k, v in docs_raw.items()} if isinstance(docs_raw, dict) else {}
        result = detect_chirality(docs).to_dict()
    elif name == "contra_consensus_contour":
        text = str(arguments.get("text", ""))
        result = analyze_consensus_contour(text).to_dict()
    elif name == "contra_zipf_profile":
        text = str(arguments.get("text", ""))
        profile, backend = profile_zipf_mandelbrot_with_backend(text)
        result = {"backend": backend, "zipf_profile": profile}
    elif name == "contra_refract_glossary":
        docs_raw = arguments.get("docs", {})
        docs = {str(k): str(v) for k, v in docs_raw.items()} if isinstance(docs_raw, dict) else {}
        rep = detect_chirality(docs)
        result = {
            "domains_analyzed": rep.domains_analyzed,
            "refraction_glossary": [r.to_dict() for r in rep.refraction_glossary],
        }
    elif name == "contra_full_report":
        c_text = str(arguments.get("contract_text", ""))
        r_text = str(arguments.get("rfc_text", ""))
        docs_raw = arguments.get("docs", {})
        docs = {str(k): str(v) for k, v in docs_raw.items()} if isinstance(docs_raw, dict) else {}
        result = {
            "contract": audit_contract(c_text).to_dict() if c_text else None,
            "consensus": analyze_consensus_contour(r_text).to_dict() if r_text else None,
            "chirality": detect_chirality(docs).to_dict() if len(docs) >= 2 else None,
        }
    else:
        raise ValueError(f"Unknown tool: {name}")

    rendered = _truncate_text(json.dumps(result, indent=2))
    return {"content": [{"type": "text", "text": rendered}]}


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    """Handle a single JSON-RPC 2.0 request object."""
    req_id = req.get("id")
    method = str(req.get("method", ""))
    params = req.get("params") or {}

    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "contra-lex-mcp", "version": "1.0.1"},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        tool_name = str(params.get("name", ""))
        args = params.get("arguments") or {}
        try:
            res = call_tool(tool_name, args if isinstance(args, dict) else {})
            return {"jsonrpc": "2.0", "id": req_id, "result": res}
        except ValueError as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": str(exc)},
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> int:
    """Run the Stdio JSON-RPC 2.0 MCP server loop."""
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError as exc:
            err = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
            sys.stdout.write(json.dumps(err) + "\n")
            sys.stdout.flush()
            continue
        if isinstance(req, dict):
            resp = handle_rpc_request(req)
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
