"""Contra Proferentem contract/SLA/DPA/ToS auditor (#109, #44)."""

from __future__ import annotations

import re

from contra_lex.models import ClauseFinding, ContractAuditReport
from contra_lex.rust_core.worker import (
    profile_zipf_mandelbrot_with_backend,
    score_contra_proferentem_with_backend,
)

AMBIGUITY_PHRASES: tuple[str, ...] = (
    "commercially reasonable",
    "promptly",
    "from time to time",
    "as appropriate",
    "including without limitation",
    "to the extent applicable",
    "materially",
    "reasonable efforts",
    "best efforts",
    "in due course",
    "etc.",
)

_STOP_CAP_WORDS: frozenset[str] = frozenset(
    {
        "The",
        "This",
        "That",
        "These",
        "Those",
        "If",
        "In",
        "On",
        "At",
        "By",
        "For",
        "To",
        "Of",
        "And",
        "Or",
        "But",
        "Not",
        "No",
        "Any",
        "All",
        "Each",
        "Both",
        "Either",
        "Neither",
        "When",
        "Where",
        "While",
        "Section",
        "Article",
        "Clause",
        "Schedule",
        "Exhibit",
        "Appendix",
        "Table",
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
        "United",
        "States",
        "European",
        "Union",
    }
)

_CAP_TERM_RE = re.compile(r"\b([A-Z][a-zA-Z]{2,}(?:\s+[A-Z][a-zA-Z]{2,}){0,2})\b")
_DEF_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r'"([A-Z][a-zA-Z0-9\s]{2,40})"\s+(?:means|shall mean|refers to|is defined as)'),
    re.compile(r"\(\s*\"([A-Z][a-zA-Z0-9\s]{2,40})\"\s*\)"),
    re.compile(r"\b([A-Z][a-zA-Z0-9\s]{2,40})\s+(?:means|shall mean|is defined as)\b"),
)


def _split_clauses(text: str) -> list[tuple[str, str]]:
    """Split Markdown or plain-text contract into (heading, body) pairs."""
    clauses: list[tuple[str, str]] = []
    current_heading = "Preamble"
    buf: list[str] = []

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("#"):
            if buf:
                clauses.append((current_heading, " ".join(buf)))
                buf.clear()
            current_heading = line.lstrip("#").strip() or "Untitled Section"
        elif not line:
            if buf:
                clauses.append((current_heading, " ".join(buf)))
                buf.clear()
        else:
            buf.append(line)
    if buf:
        clauses.append((current_heading, " ".join(buf)))
    return clauses


def _find_undefined_capitalized_terms(text: str) -> list[str]:
    defined: set[str] = set()
    for pat in _DEF_PATTERNS:
        for match in pat.findall(text):
            defined.add(match.strip())

    counts: dict[str, int] = {}
    for match in _CAP_TERM_RE.findall(text):
        term = match.strip()
        first_word = term.split()[0]
        if first_word in _STOP_CAP_WORDS or term in _STOP_CAP_WORDS:
            continue
        counts[term] = counts.get(term, 0) + 1

    undefined = [
        term
        for term, cnt in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
        if cnt >= 2 and term not in defined
    ]
    return undefined[:20]


def _classify_clause(idx: int, heading: str, body: str) -> list[ClauseFinding]:
    low = body.lower()
    excerpt = body[:180] + ("..." if len(body) > 180 else "")
    findings: list[ClauseFinding] = []

    if ("indemnify" in low or "hold harmless" in low) and "mutual" not in low:
        findings.append(
            ClauseFinding(
                clause_index=idx,
                heading=heading,
                category="one-sided-indemnity",
                severity="HIGH",
                excerpt=excerpt,
                reason="Indemnification obligation appears unilateral without mutual reciprocity.",
            )
        )

    if (
        any(
            tok in low
            for tok in (
                "terminate at any time",
                "without cause",
                "without prior notice",
                "without notice",
            )
        )
        and "each party" not in low
    ):
        findings.append(
            ClauseFinding(
                clause_index=idx,
                heading=heading,
                category="unilateral-termination",
                severity="HIGH",
                excerpt=excerpt,
                reason="Termination right is unilateral or lacks prior notice/cure period.",
            )
        )

    if any(
        tok in low
        for tok in (
            "without liability",
            "unlimited liability",
            "disclaims all warranties",
            "as-is",
            "as is",
        )
    ):
        findings.append(
            ClauseFinding(
                clause_index=idx,
                heading=heading,
                category="liability-asymmetry",
                severity="CRITICAL" if "unlimited liability" in low else "HIGH",
                excerpt=excerpt,
                reason="Liability or warranty disclaimer heavily skews risk onto counterparty.",
            )
        )

    if any(
        tok in low for tok in ("sole discretion", "sole and absolute discretion", "at its option")
    ):
        findings.append(
            ClauseFinding(
                clause_index=idx,
                heading=heading,
                category="unilateral-discretion",
                severity="MODERATE",
                excerpt=excerpt,
                reason="Drafter retains unilateral discretion without objective criteria.",
            )
        )

    return findings


def audit_contract(text: str) -> ContractAuditReport:
    """Audit a contract, SLA, DPA, or ToS for Contra Proferentem asymmetry and Zipf profile."""
    contra_res, backend = score_contra_proferentem_with_backend(text)
    zipf_res, _zipf_backend = profile_zipf_mandelbrot_with_backend(text)

    low = text.lower()
    ambiguity_markers = [phrase for phrase in AMBIGUITY_PHRASES if phrase in low]
    undefined_terms = _find_undefined_capitalized_terms(text)

    findings: list[ClauseFinding] = []
    for idx, (heading, body) in enumerate(_split_clauses(text), start=1):
        findings.extend(_classify_clause(idx, heading, body))

    return ContractAuditReport(
        asymmetry_score=float(contra_res["asymmetry_score"]),
        risk_grade=str(contra_res["risk_grade"]),
        unilateral_hits=int(contra_res["unilateral_hits"]),
        bilateral_hits=int(contra_res["bilateral_hits"]),
        discretion_hits=int(contra_res["discretion_hits"]),
        liability_skew_hits=int(contra_res["liability_skew_hits"]),
        undefined_terms=undefined_terms,
        ambiguity_markers=ambiguity_markers,
        findings=findings,
        zipf_profile=zipf_res,
        backend=backend,
    )
