"""Structured dataclasses for Contra-Lex audit and analysis reports."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class ClauseFinding:
    """Single flagged clause or risk finding in a contract or policy."""

    clause_index: int
    heading: str
    category: str
    severity: str
    excerpt: str
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ContractAuditReport:
    """Complete Contra Proferentem and Zipf audit report for a contract."""

    asymmetry_score: float
    risk_grade: str
    unilateral_hits: int
    bilateral_hits: int
    discretion_hits: int
    liability_skew_hits: int
    undefined_terms: list[str]
    ambiguity_markers: list[str]
    findings: list[ClauseFinding]
    zipf_profile: dict[str, Any]
    backend: str

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["findings"] = [f.to_dict() for f in self.findings]
        return data


@dataclass(frozen=True)
class ChiralityConflict:
    """Semantic chirality conflict where two specs invert a shared term."""

    term: str
    domain_a: str
    polarity_a: str
    context_a: str
    domain_b: str
    polarity_b: str
    context_b: str
    severity: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class RefractionEntry:
    """Cross-team glossary translation entry for a chiral term."""

    term: str
    domain_meanings: dict[str, str]
    recommended_canonical_aliases: dict[str, str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ChiralityReport:
    """Cross-team Semantic Chirality and Refraction glossary report."""

    domains_analyzed: list[str]
    shared_terms: list[str]
    conflicts: list[ChiralityConflict]
    refraction_glossary: list[RefractionEntry]
    chirality_index: float
    risk_grade: str

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["conflicts"] = [c.to_dict() for c in self.conflicts]
        data["refraction_glossary"] = [r.to_dict() for r in self.refraction_glossary]
        return data


@dataclass(frozen=True)
class SectionContour:
    """Hedging and conflict contour for a single RFC/ADR section."""

    section: str
    hedging_hits: int
    passive_conflict_hits: int
    false_consensus_hits: int
    dissent_hits: int
    contour_tension: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ConsensusReport:
    """Abilene-paradox false consensus and passive-conflict contour report."""

    consensus_illusion_score: float
    passive_conflict_score: float
    abilene_risk: str
    hedging_hits: int
    dissent_markers: int
    false_consensus_markers: int
    contours: list[SectionContour]
    risk_grade: str

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["contours"] = [c.to_dict() for c in self.contours]
        return data
