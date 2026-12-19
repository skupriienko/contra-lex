"""Example 3: Detect Abilene-paradox false consensus in an RFC."""

from __future__ import annotations

import json

from contra_lex import analyze_consensus_contour

SAMPLE_RFC = """# RFC-042: Zero-Downtime Queue Migration

## Summary
Obviously, everyone agrees this migration is trivial and there are no objections.

## Rollout Plan
With all due respect to the storage team, concerns remain about backpressure,
so we might revisit later and defer to the platform lead for now (TBD).
"""


def main() -> None:
    report = analyze_consensus_contour(SAMPLE_RFC)
    print(json.dumps(report.to_dict(), indent=2))


if __name__ == "__main__":
    main()
