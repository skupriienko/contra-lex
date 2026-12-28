# Architecture: contra-lex

This document specifies the internal architecture, contract asymmetry auditor, cross-team semantic chirality detector, Abilene-paradox consensus analyzer, Zipf-Mandelbrot boilerplate profiler, dual-plane Python/Rust core, MCP server (`contra-lex-mcp`), and AIAG-VDA FMEA for `contra-lex` (`v1.0.1`).

---

## 1. Architectural Overview

`contra-lex` is a **zero-runtime-dependency Python (`>=3.10`) and Pure Safe Rust auditor** (`dependencies = []` in `pyproject.toml`) for adversarial contract review, cross-team specification alignment, and RFC consensus diagnostics. It exposes four deterministic analysis modules over CLI (`contra-lex`), Python SDK, and a 6-tool Stdio JSON-RPC 2.0 MCP server (`contra-lex-mcp`, bounded at `MAX_MCP_CHARS=8000`).

---

## 2. End-to-End Auditing Pipeline

```text
  +----------------------------+     +----------------------------+
  | Contracts / Multi-Team     | --> | cli.py (contra-lex) /      |
  | Specs / RFCs / Prose       |     | mcp_server.py (6 tools)    |
  +----------------------------+     +----------------------------+
                                                  |
          +-------------------+-------------------+-------------------+
          v                   v                   v                   v
  +---------------+   +---------------+   +---------------+   +---------------+
  | contract.py   |   | chirality.py  |   | consensus.py  |   | rust_core/    |
  | Unilateral    |   | Inverted term |   | Abilene-      |   | Safe Rust     |
  | clause & Zipf |   | definitions & |   | paradox false |   | accelerator + |
  | profiling     |   | Refraction    |   | consensus     |   | Python parity |
  +-------+-------+   +-------+-------+   +-------+-------+   +-------+-------+
          |                   |                   |                   |
          +-------------------+-------------------+-------------------+
                                                  |
                                                  v
                                     +----------------------------+
                                     | models.py                  |
                                     | Deterministic JSON Reports |
                                     | (MAX_MCP_CHARS=8000 guard) |
                                     +----------------------------+
```

---

## 3. Core Module Responsibilities (`src/contra_lex/`)

| Module | Key Symbols / Responsibility |
| :--- | :--- |
| `src/contra_lex/contract.py` | `audit_contract()` — flags unilateral indemnity, termination without notice, sole-discretion traps, uncapped liability skew, drafter ambiguity, undefined capitalized terms, and Zipf-Mandelbrot/Shannon-entropy boilerplate profiles. |
| `src/contra_lex/chirality.py` | `detect_chirality()` — detects identical terms (`deletion`, `uptime`, `opt-out`, `immutable`) used with opposite operational meanings across Engineering, Legal, and Product specs, and builds Refraction glossaries. |
| `src/contra_lex/consensus.py` | `analyze_consensus_contour()` — surfaces unchallenged `"everyone agrees"` phrasing alongside passive-conflict hedging contours in RFCs and ADRs. |
| `src/contra_lex/models.py` | Typed dataclasses representing contract findings, chirality pairs, consensus contours, and composite reports. |
| `src/contra_lex/cli.py` | `contra-lex` CLI entrypoint (`contract`, `chirality`, `consensus`, `zipf`). |
| `src/contra_lex/mcp_server.py` | `contra-lex-mcp` Stdio JSON-RPC 2.0 server (`MAX_MCP_CHARS=8000`) exposing `contra_audit_contract`, `contra_detect_chirality`, `contra_consensus_contour`, `contra_zipf_profile`, `contra_refract_glossary`, and `contra_full_report`. |
| `src/contra_lex/rust_core/` | Bridge to the Pure Safe Rust worker with 1:1 pure-Python fallback parity. |

---

## 4. Analytical & Safety Invariants

1. **Zero Cloud Egress:** Sensitive contracts, DPAs, SLAs, and internal RFCs are analyzed 100% locally with zero external API calls.
2. **Bounded MCP Payloads (`MAX_MCP_CHARS=8000`):** Prevents context-window truncation in coding-agent harnesses.
3. **Deterministic Refraction Glossaries:** Identical multi-team spec inputs produce identical chirality pairs and canonical alias recommendations.
4. **Dual-Plane Parity:** Pure Safe Rust core and pure-Python fallback return matching scores and findings on shared fixtures.

---

## 5. AIAG-VDA Failure Mode & Effects Analysis (FMEA)

| Failure Mode | Potential Effect | Root Cause | Severity | Mitigation | Verification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Hidden unilateral clause | Asymmetric liability | One-sided indemnity wording | High | `audit_contract()` in `contract.py` | Contract unit tests |
| Cross-team term inversion | Legal/Eng compliance breach | Soft-delete vs purge mismatch | Critical | `detect_chirality()` + Refraction | Chirality fixtures |
| False RFC consensus | Unchallenged flawed design | Abilene-paradox phrasing | Medium | `analyze_consensus_contour()` | Consensus tests |
| Oversized MCP response | Harness truncation | Large legal document | Medium | `MAX_MCP_CHARS=8000` ceiling | MCP boundary test |
| Boilerplate padding | Missed buried clauses | Copy-pasted legal text | Low | Zipf-Mandelbrot & entropy profile | Profiler tests |
| Missing Rust worker | Slightly higher latency | Release crate unbuilt | Low | Automatic Python fallback | Parity tests |

---

## 6. Exit Codes & Integration

| Exit Code | Meaning | Action |
| :--- | :--- | :--- |
| `0` | Audit completed cleanly | Consume JSON findings / Refraction glossary |
| `1` | High-severity contract skew, chirality, or consensus findings | Escalate for human/legal review |
| `2` | Invalid CLI flag or unreadable document path | Run `contra-lex --help` |

---

## 7. Related Documentation

- [README](../README.md) — overview, quickstart, MCP tools, and competitive matrix
- [Competitive Research](COMPETITIVE_RESEARCH.md) — comparison vs AWS Cedar, OPA/Rego, Z3 SMT, and `deonticProver`

## 8. Operational Constraints

- Deterministic pre-review heuristic tool: does **not** replace qualified legal counsel.
- Not a git-blame / authorship forensics tool (use `lexblame` for repository commit history analysis).
- Dual-licensed: Apache-2.0 (`LICENSE`, `NOTICE`) + Common Paper v1.0 (`LICENSE-COMMERCIAL.md`).

## 9. Verification Summary

- Run `pytest -W error` and `mypy src/contra_lex` to verify all analyzers and typing.
- Run `contra-lex contract`, `chirality`, `consensus`, and `zipf` on sample docs as quick smoke checks.

## 10. MCP Tool Surface (`MAX_MCP_CHARS=8000`)

- `contra_audit_contract`, `contra_detect_chirality`, `contra_consensus_contour`
- `contra_zipf_profile`, `contra_refract_glossary`, `contra_full_report`
- Pure-Python fallback executes identically when the compiled Rust worker binary is absent.
- All outputs remain strictly local with zero outbound network requests.
- Refer to `README.md` for full CLI flags and Python SDK usage examples.
