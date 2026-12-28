# Contra-Lex (`contra-lex`) — Specification v1.0.0

## 1. Purpose & Scope
`contra-lex` is a zero-dependency Python + Pure Safe Rust package for **adversarial contract, specification, and RFC linguistic auditing**. It composes six core capabilities into a deterministic, offline-first toolkit:
1. **#109 Contra Proferentem Auditor**: Detects unilateral obligation/discretion/liability asymmetry, drafter ambiguity risk, and undefined capitalized terms in Contracts, SLAs, DPAs, and ToS.
2. **#44 Zipf-Mandelbrot Analyzer**: Computes lexical concentration, Shannon entropy, hapax legomena ratio, and Zipf-Mandelbrot power-law exponents (`alpha`, `b`) to detect boilerplate padding or vocabulary collapse.
3. **#96 Semantic Chirality Detector**: Identifies identical operational terms used with inverted or conflicting semantics across Engineering, Legal, and Product specifications.
4. **#121 Refraction Glossary Translator**: Generates cross-team disambiguation tables mapping chiral terms to explicit per-domain definitions.
5. **#53 Consensus & #80 Contour Detector**: Surfaces Abilene-paradox false consensus and passive-conflict hedging contours in RFCs and ADRs.

## 2. Architecture
- **Pure Safe Rust Core (`rust/`)**: `#![forbid(unsafe_code)]`, zero external crates, compiled as `contra-lex-worker --worker` using hex-framed single-line stdin/stdout IPC.
- **Python Fallback & Engine (`src/contra_lex/`)**: 1:1 parity fallback (`rust_core/fallback.py`) + high-level auditors (`contract.py`, `chirality.py`, `consensus.py`), CLI (`contra-lex`), and 6-tool Stdio JSON-RPC 2.0 MCP server (`contra-lex-mcp`, `MAX_MCP_CHARS = 8000`).

## 3. Non-Goals & Boundaries
- Not a replacement for qualified legal counsel or courtroom e-discovery.
- Zero network calls, zero LLM dependencies, zero `unsafe` Rust or FFI (`ctypes`/`pyo3`/`cdylib`).
