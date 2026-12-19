"""Command-line interface for Contra-Lex."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from contra_lex.chirality import detect_chirality
from contra_lex.consensus import analyze_consensus_contour
from contra_lex.contract import audit_contract
from contra_lex.rust_core.worker import profile_zipf_mandelbrot_with_backend


def _read_text_arg(file_path: str | None, inline_text: str | None) -> str:
    if inline_text is not None:
        return inline_text
    if file_path is not None:
        return Path(file_path).read_text(encoding="utf-8")
    return sys.stdin.read()


def build_parser() -> argparse.ArgumentParser:
    """Construct the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="contra-lex",
        description="Adversarial contract, semantic chirality, and RFC consensus auditor.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_contract = sub.add_parser("contract", help="Audit a contract, SLA, DPA, or ToS.")
    p_contract.add_argument("file", nargs="?", help="Path to contract Markdown/text file.")
    p_contract.add_argument("--text", help="Inline contract text.")

    p_chirality = sub.add_parser(
        "chirality",
        help="Detect cross-team Semantic Chirality and generate a Refraction glossary.",
    )
    p_chirality.add_argument(
        "--spec",
        action="append",
        required=True,
        metavar="DOMAIN=PATH",
        help="Domain spec mapping, e.g. --spec engineering=eng.md --spec legal=dpa.md",
    )

    p_consensus = sub.add_parser(
        "consensus",
        help="Detect Abilene-paradox false consensus and hedging contours in RFCs/ADRs.",
    )
    p_consensus.add_argument("file", nargs="?", help="Path to RFC/ADR Markdown/text file.")
    p_consensus.add_argument("--text", help="Inline RFC/ADR text.")

    p_zipf = sub.add_parser("zipf", help="Run Zipf-Mandelbrot token-frequency profiler.")
    p_zipf.add_argument("file", nargs="?", help="Path to text file.")
    p_zipf.add_argument("--text", help="Inline text.")

    sub.add_parser("mcp", help="Run the 6-tool Stdio JSON-RPC 2.0 MCP server.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint for contra-lex."""
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.command == "contract":
        text = _read_text_arg(args.file, args.text)
        report = audit_contract(text)
        print(json.dumps(report.to_dict(), indent=2))
        return 0

    if args.command == "chirality":
        docs: dict[str, str] = {}
        for item in args.spec:
            if "=" not in item:
                parser.error(f"Invalid --spec '{item}'; expected DOMAIN=PATH")
            dom, path_str = item.split("=", 1)
            docs[dom.strip()] = Path(path_str.strip()).read_text(encoding="utf-8")
        report_c = detect_chirality(docs)
        print(json.dumps(report_c.to_dict(), indent=2))
        return 0

    if args.command == "consensus":
        text = _read_text_arg(args.file, args.text)
        report_r = analyze_consensus_contour(text)
        print(json.dumps(report_r.to_dict(), indent=2))
        return 0

    if args.command == "zipf":
        text = _read_text_arg(args.file, args.text)
        profile, backend = profile_zipf_mandelbrot_with_backend(text)
        print(json.dumps({"backend": backend, "zipf_profile": profile}, indent=2))
        return 0

    if args.command == "mcp":
        from contra_lex.mcp_server import main as mcp_main

        return mcp_main()

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
