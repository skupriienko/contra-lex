"""Mutation-grade boundary tests for scoring thresholds and polarity flips."""

from __future__ import annotations

from contra_lex.chirality import detect_chirality
from contra_lex.consensus import analyze_consensus_contour
from contra_lex.rust_core.fallback import score_contra_proferentem


def test_bilateral_reduces_asymmetry_vs_unilateral() -> None:
    uni = score_contra_proferentem(
        "Customer shall pay. Customer must comply. Provider may terminate at any time."
    )
    bi = score_contra_proferentem(
        "Each party shall pay. Both parties mutually agree. Either party may give reasonable notice."
    )
    assert uni["asymmetry_score"] > bi["asymmetry_score"]
    assert bi["risk_grade"] == "LOW"


def test_explicit_dissent_lowers_abilene_illusion() -> None:
    no_dissent = analyze_consensus_contour("Everyone agrees, obviously settled, no objections.")
    with_dissent = analyze_consensus_contour(
        "Everyone agrees, obviously settled. Objection: disagree with tradeoff and downside risk: latency."
    )
    assert no_dissent.consensus_illusion_score > with_dissent.consensus_illusion_score


def test_same_polarity_is_not_chiral_conflict() -> None:
    aligned = detect_chirality(
        {
            "engineering": "User deletion is permanent and irreversible hard-delete.",
            "legal": "User deletion must immediately purge data and is irreversible.",
        }
    )
    assert aligned.conflicts == []
    assert aligned.risk_grade == "LOW"
