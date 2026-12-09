# Usage and Examples

## CLI Commands
```bash
# Audit a contract or SLA
contra-lex contract path/to/sla.md

# Detect Semantic Chirality across team specs
contra-lex chirality --spec engineering=eng.md --spec legal=dpa.md

# Analyze an RFC or ADR for false consensus
contra-lex consensus path/to/rfc-042.md

# Compute Zipf-Mandelbrot token-frequency profile
contra-lex zipf path/to/policy.txt

# Start the 6-tool Stdio JSON-RPC 2.0 MCP server
contra-lex-mcp
```

## Python SDK
```python
from contra_lex import audit_contract, detect_chirality, analyze_consensus_contour

contract_report = audit_contract("Customer shall indemnify Provider...")
chirality_report = detect_chirality({"engineering": eng_text, "legal": legal_text})
consensus_report = analyze_consensus_contour(rfc_text)
```

## Runnable Examples
See `examples/01_contract_audit.py`, `examples/02_semantic_chirality.py`, and `examples/03_consensus_contour.py`.
