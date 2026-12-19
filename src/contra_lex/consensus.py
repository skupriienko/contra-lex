"""Abilene-paradox false-consensus and passive-conflict contour detector (#53, #80)."""

from __future__ import annotations

from contra_lex.models import ConsensusReport, SectionContour

FALSE_CONSENSUS_MARKERS: tuple[str, ...] = (
    "everyone agrees",
    "no objections",
    "rough consensus",
    "goes without saying",
    "as we all know",
    "unanimous",
    "obviously",
    "clearly",
    "settled",
    "fully aligned",
)

HEDGING_MARKERS: tuple[str, ...] = (
    "might",
    "could potentially",
    "perhaps",
    "supposedly",
    "in theory",
    "hopefully",
    "tentatively",
    "for now",
    "placeholder",
    "tbd",
    "open question",
    "we'll see",
)

PASSIVE_CONFLICT_MARKERS: tuple[str, ...] = (
    "with all due respect",
    "as previously noted",
    "per my last",
    "interesting approach",
    "concerns remain",
    "not convinced",
    "revisit later",
    "out of scope",
    "defer to",
)

EXPLICIT_DISSENT_MARKERS: tuple[str, ...] = (
    "objection",
    "disagree",
    "alternative",
    "rejected",
    "tradeoff",
    "downside",
    "risk:",
    "con:",
)


def _split_sections(text: str) -> list[tuple[str, str]]:
    sections: list[tuple[str, str]] = []
    heading = "Overview"
    buf: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("#"):
            if buf:
                sections.append((heading, " ".join(buf)))
                buf.clear()
            heading = line.lstrip("#").strip() or "Section"
        elif line:
            buf.append(line)
    if buf:
        sections.append((heading, " ".join(buf)))
    if not sections and text.strip():
        sections.append(("Overview", text.strip()))
    return sections


def _count_phrases(low: str, markers: tuple[str, ...]) -> int:
    return sum(low.count(m) for m in markers)


def analyze_consensus_contour(text: str) -> ConsensusReport:
    """Detect Abilene-paradox false consensus and passive-conflict hedging contours in RFCs/ADRs."""
    sections = _split_sections(text)
    contours: list[SectionContour] = []

    total_hedging = 0
    total_passive = 0
    total_false_consensus = 0
    total_dissent = 0

    for sec_name, body in sections:
        low = body.lower()
        h_hits = _count_phrases(low, HEDGING_MARKERS)
        p_hits = _count_phrases(low, PASSIVE_CONFLICT_MARKERS)
        fc_hits = _count_phrases(low, FALSE_CONSENSUS_MARKERS)
        d_hits = _count_phrases(low, EXPLICIT_DISSENT_MARKERS)

        total_hedging += h_hits
        total_passive += p_hits
        total_false_consensus += fc_hits
        total_dissent += d_hits

        tension = round(
            min(100.0, (h_hits * 12.0 + p_hits * 22.0 + fc_hits * 18.0) / (d_hits + 1.0)), 2
        )
        contours.append(
            SectionContour(
                section=sec_name,
                hedging_hits=h_hits,
                passive_conflict_hits=p_hits,
                false_consensus_hits=fc_hits,
                dissent_hits=d_hits,
                contour_tension=tension,
            )
        )

    illusion_raw = (total_false_consensus * 25.0 + total_hedging * 8.0) / (total_dissent + 1.0)
    consensus_illusion_score = round(min(100.0, illusion_raw), 2)

    passive_raw = (total_passive * 28.0 + total_hedging * 6.0) / (total_dissent + 1.0)
    passive_conflict_score = round(min(100.0, passive_raw), 2)

    combined = max(consensus_illusion_score, passive_conflict_score)
    if combined >= 75.0:
        abilene_risk = "CRITICAL"
    elif combined >= 50.0:
        abilene_risk = "HIGH"
    elif combined >= 25.0:
        abilene_risk = "MODERATE"
    else:
        abilene_risk = "LOW"

    return ConsensusReport(
        consensus_illusion_score=consensus_illusion_score,
        passive_conflict_score=passive_conflict_score,
        abilene_risk=abilene_risk,
        hedging_hits=total_hedging,
        dissent_markers=total_dissent,
        false_consensus_markers=total_false_consensus,
        contours=contours,
        risk_grade=abilene_risk,
    )
