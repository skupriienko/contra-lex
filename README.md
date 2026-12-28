# contra-lex

`contra-lex` is a zero-dependency Python and Pure Safe Rust auditor for adversarial contract review, cross-team semantic chirality detection, and RFC consensus analysis. It catches one-sided clauses, inverted operational definitions, and false-consensus hedging before teams sign or ship.

## The Problem
- **Hidden One-Sided Clauses (`#109`)**: Flags unilateral indemnity, termination without notice, sole-discretion traps, uncapped liability skew, drafter ambiguity, and undefined capitalized terms in contracts, SLAs, DPAs, and ToS.
- **Boilerplate & Vocabulary Collapse (`#44`)**: Profiles Zipf-Mandelbrot exponents, Shannon entropy, and hapax legomena to expose padded or copy-pasted legal text.
- **Cross-Team Semantic Chirality (`#96`, `#121`)**: Catches identical terms (such as `deletion`, `uptime`, `opt-out`, or `immutable`) used with opposite operational meanings across Engineering, Legal, and Product specs, and generates a Refraction glossary with canonical aliases.
- **Abilene-Paradox False Consensus (`#53`, `#80`)**: Surfaces unchallenged "everyone agrees" phrasing alongside passive-conflict hedging contours in RFCs and ADRs.

## Quickstart

See below for `contra-lex` details and runnable verification examples.


### CLI
```bash
pip install -e .
contra-lex contract path/to/sla.md
contra-lex chirality --spec engineering=eng.md --spec legal=dpa.md
contra-lex consensus path/to/rfc.md
contra-lex zipf path/to/document.txt
```

### Python SDK
```python
from contra_lex import audit_contract, detect_chirality, analyze_consensus_contour

report = audit_contract("Customer shall indemnify Provider without liability.")
chirality = detect_chirality(
    {
        "engineering": "Account deletion performs a soft-delete tombstone retained in backup.",
        "legal": "Account deletion must immediately purge personal data with zero-retention.",
    }
)
consensus = analyze_consensus_contour("Obviously everyone agrees, though concerns remain.")
```

### MCP Server (`contra-lex-mcp`)
`contra-lex-mcp` exposes 6 Stdio JSON-RPC 2.0 tools (`MAX_MCP_CHARS=8000`):
- `contra_audit_contract`
- `contra_detect_chirality`
- `contra_consensus_contour`
- `contra_zipf_profile`
- `contra_refract_glossary`
- `contra_full_report`

## Competitive Comparison Matrix

| Capability | `contra-lex` | `AWS Cedar` | `OPA / Rego` | `Z3 SMT` | `deonticProver` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Unilateral contract clause audit | Yes (`contract.py`) | No | No | No | No |
| Cross-team semantic chirality | Yes (`chirality.py`) | No | No | No | No |
| Abilene-paradox consensus contour | Yes (`consensus.py`) | No | No | No | No |
| Zipf-Mandelbrot boilerplate profile | Yes | No | No | No | No |
| Pure-Safe Rust + Python MCP server | Yes (6 tools) | Rust core | Go engine | C++ lib | Prototype |

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md).

## When NOT to Use

- **Codebase git-blame / authorship forensics**: Use [`lexblame`](https://github.com/skupriienko/lexblame) instead when you need git commit history, author-level blame attribution, or repository-scale code-ownership analysis rather than contract, specification, and RFC linguistic auditing.
- **Qualified legal representation**: `contra-lex` is a deterministic pre-review heuristic tool and does not replace qualified legal counsel.

## License

Open-core dual license: Apache-2.0 (`LICENSE`, `NOTICE`) for the core CLI, SDK, Rust worker, and Python engine, plus Common Paper v1.0 (`LICENSE-COMMERCIAL.md`) for enterprise control-plane deployments.
