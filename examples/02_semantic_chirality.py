"""Example 2: Detect cross-team Semantic Chirality and build a Refraction glossary."""

from __future__ import annotations

import json

from contra_lex import detect_chirality

DOCS = {
    "engineering": (
        "Account deletion performs a soft-delete tombstone and user records "
        "remain retained in backup snapshots for 90 days. Telemetry uses opt-out "
        "by default and uptime is a best effort target."
    ),
    "legal": (
        "Upon user deletion request, all personal data is erased and immediately purge "
        "must occur with zero-retention. Telemetry requires explicit consent (opt-in) "
        "and 99.9% uptime is strictly guaranteed."
    ),
}


def main() -> None:
    report = detect_chirality(DOCS)
    print(json.dumps(report.to_dict(), indent=2))


if __name__ == "__main__":
    main()
