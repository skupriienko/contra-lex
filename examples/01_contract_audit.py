"""Example 1: Audit an asymmetric SaaS agreement with Contra Proferentem & Zipf."""

from __future__ import annotations

import json

from contra_lex import audit_contract

SAMPLE_SLA = """# Master Subscription Agreement

## 1. Obligations
Customer shall pay all fees on time. Customer must maintain Security Tokens
and Customer agrees to indemnify and hold harmless Provider from any claims.

## 2. Termination and Liability
Provider reserves the right to terminate at any time in its sole discretion
without prior notice and without liability. Service is provided as-is and
Provider disclaims all warranties. Customer bears unlimited liability for
Data Incidents involving Customer Data.
"""


def main() -> None:
    report = audit_contract(SAMPLE_SLA)
    print(json.dumps(report.to_dict(), indent=2))


if __name__ == "__main__":
    main()
