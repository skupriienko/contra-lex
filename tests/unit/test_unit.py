"""Unit tests for Contra-Lex core modules."""

from __future__ import annotations

from contra_lex.chirality import detect_chirality
from contra_lex.consensus import analyze_consensus_contour
from contra_lex.contract import audit_contract
from contra_lex.rust_core.fallback import (
    profile_zipf_mandelbrot,
    score_contra_proferentem,
)


def test_contra_proferentem_asymmetry() -> None:
    skewed = (
        "Customer shall indemnify and hold harmless Provider. "
        "Provider may terminate at any time in its sole discretion without notice "
        "and without liability. Service is provided as-is."
    )
    res = score_contra_proferentem(skewed)
    assert res["unilateral_hits"] >= 2
    assert res["discretion_hits"] >= 2
    assert res["liability_skew_hits"] >= 3
    assert res["asymmetry_score"] >= 50.0
    assert res["risk_grade"] in {"HIGH", "CRITICAL"}


def test_zipf_profile_empty_and_nonempty() -> None:
    empty = profile_zipf_mandelbrot("")
    assert empty["total_tokens"] == 0
    assert empty["shannon_entropy"] == 0.0

    prof = profile_zipf_mandelbrot("alpha beta alpha gamma alpha beta delta")
    assert prof["total_tokens"] == 7
    assert prof["unique_types"] == 4
    assert prof["top_tokens"][0] == ["alpha", 3]
    assert prof["shannon_entropy"] > 1.5


def test_contract_audit_undefined_terms_and_ambiguity() -> None:
    doc = """# Service Agreement
Customer shall promptly notify Provider of any Security Incident.
Security Incident reports must be delivered from time to time.
Provider disclaims all warranties and provides the Platform as-is.
"""
    report = audit_contract(doc)
    assert "promptly" in report.ambiguity_markers
    assert "from time to time" in report.ambiguity_markers
    assert "Security Incident" in report.undefined_terms
    assert len(report.findings) >= 1


def test_chirality_and_refraction() -> None:
    docs = {
        "engineering": "User deletion uses soft-delete tombstone retained in backup for 90 days.",
        "legal": "User deletion must immediately purge all personal data and is irreversible.",
    }
    report = detect_chirality(docs)
    assert "deletion" in report.shared_terms
    assert len(report.conflicts) == 1
    assert len(report.refraction_glossary) == 1
    assert (
        report.refraction_glossary[0].recommended_canonical_aliases["engineering"]
        != (report.refraction_glossary[0].recommended_canonical_aliases["legal"])
    )


def test_consensus_contour_abilene() -> None:
    rfc = """# RFC-101
## Proposal
Obviously everyone agrees this is settled and there are no objections.
## Risks
With all due respect, concerns remain and we might revisit later (TBD).
"""
    report = analyze_consensus_contour(rfc)
    assert report.false_consensus_markers >= 2
    assert report.hedging_hits >= 2
    assert report.consensus_illusion_score >= 50.0
    assert len(report.contours) == 2
