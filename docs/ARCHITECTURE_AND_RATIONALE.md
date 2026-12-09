# Architecture and Rationale

## Design Principles
`contra-lex` is built around three invariants:
1. **Zero Runtime Dependencies**: The Python package (`src/contra_lex/`) uses only the Python standard library so it can run in air-gapped legal, security, and CI environments without supply-chain bloat.
2. **Pure Safe Rust Core with 1:1 Python Parity**: Performance-sensitive scoring (`score_contra_proferentem` and `profile_zipf_mandelbrot`) runs in `contra-lex-worker --worker` (`#![forbid(unsafe_code)]`, zero external crates) over a hex-framed single-line stdin/stdout protocol, with an exact 1:1 Python fallback (`src/contra_lex/rust_core/fallback.py`).
3. **No FFI / No Unsafe Code**: By avoiding `pyo3`, `ctypes`, `cdylib`, and `extern "C"`, the package eliminates memory-safety and ABI-compatibility risks across Python versions.

## Composed Capabilities
- **#109 Contra Proferentem**: Scores unilateral obligations, sole-discretion clauses, and liability skew, and flags undefined capitalized terms.
- **#44 Zipf-Mandelbrot Profiler**: Computes token-type ratios, hapax legomena, Shannon entropy, and Zipf power-law slope.
- **#96 Semantic Chirality & #121 Refraction**: Detects identical operational terms with inverted polarities across Engineering, Legal, and Product specs and emits canonical disambiguation aliases.
- **#53 Consensus & #80 Contour**: Surfaces Abilene-paradox false consensus and passive-conflict hedging contours in RFCs and ADRs.
