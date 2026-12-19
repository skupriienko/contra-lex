"""Contra-Lex: Adversarial contract, semantic chirality, and RFC consensus auditor."""

from __future__ import annotations

from contra_lex.chirality import detect_chirality
from contra_lex.consensus import analyze_consensus_contour
from contra_lex.contract import audit_contract
from contra_lex.models import (
    ChiralityConflict,
    ChiralityReport,
    ClauseFinding,
    ConsensusReport,
    ContractAuditReport,
    RefractionEntry,
    SectionContour,
)
from contra_lex.rust_core import (
    profile_zipf_mandelbrot,
    profile_zipf_mandelbrot_with_backend,
    score_contra_proferentem,
    score_contra_proferentem_with_backend,
)

__version__ = "1.0.1"

__all__ = [
    "ChiralityConflict",
    "ChiralityReport",
    "ClauseFinding",
    "ConsensusReport",
    "ContractAuditReport",
    "RefractionEntry",
    "SectionContour",
    "__version__",
    "analyze_consensus_contour",
    "audit_contract",
    "detect_chirality",
    "profile_zipf_mandelbrot",
    "profile_zipf_mandelbrot_with_backend",
    "score_contra_proferentem",
    "score_contra_proferentem_with_backend",
]
