"""Cross-team Semantic Chirality detector (#96) and Refraction glossary (#121)."""

from __future__ import annotations

import re

from contra_lex.models import ChiralityConflict, ChiralityReport, RefractionEntry

_TRACKED_TERMS: tuple[str, ...] = (
    "deletion",
    "delete",
    "retention",
    "anonymization",
    "anonymize",
    "sla",
    "uptime",
    "downtime",
    "incident",
    "consent",
    "opt-out",
    "encryption",
    "ownership",
    "finality",
    "deprecation",
    "backup",
    "immutable",
    "guaranteed",
    "realtime",
    "audit",
)

_POLARITY_AXES: tuple[tuple[str, tuple[str, ...], str, tuple[str, ...]], ...] = (
    (
        "permanent-irreversible",
        (
            "irreversible",
            "permanent",
            "immediately purge",
            "hard delete",
            "hard-delete",
            "zero-retention",
            "erased",
            "destroyed",
        ),
        "soft-reversible",
        (
            "soft delete",
            "soft-delete",
            "tombstone",
            "retained in backup",
            "retained for",
            "recoverable",
            "grace period",
            "archive",
        ),
    ),
    (
        "hard-guarantee",
        (
            "guaranteed",
            "strictly",
            "100%",
            "zero downtime",
            "always",
            "mandatory",
            "must never",
            "hard cap",
        ),
        "best-effort",
        (
            "best effort",
            "best-effort",
            "target",
            "approximately",
            "may",
            "subject to",
            "eventual",
            "soft cap",
        ),
    ),
    (
        "opt-in-restrictive",
        ("opt-in", "explicit consent", "prohibited", "blocked", "denied", "disabled by default"),
        "opt-out-permissive",
        ("opt-out", "implied consent", "enabled by default", "allowed", "permitted", "automatic"),
    ),
    (
        "synchronous-immediate",
        ("synchronous", "real-time", "realtime", "immediate", "instant", "blocking"),
        "asynchronous-delayed",
        ("asynchronous", "eventual", "batch", "queued", "delayed", "within 30 days"),
    ),
)

_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")


def _extract_term_contexts(text: str) -> dict[str, list[str]]:
    contexts: dict[str, list[str]] = {}
    for raw_sent in _SENTENCE_SPLIT_RE.split(text):
        sent = raw_sent.strip()
        if not sent:
            continue
        low = sent.lower()
        for term in _TRACKED_TERMS:
            if re.search(rf"\b{re.escape(term)}\b", low):
                contexts.setdefault(term, []).append(sent)
    return contexts


def _classify_polarity(snippets: list[str]) -> str:
    joined = " ".join(snippets).lower()
    for pos_label, pos_markers, neg_label, neg_markers in _POLARITY_AXES:
        pos_hits = sum(1 for m in pos_markers if m in joined)
        neg_hits = sum(1 for m in neg_markers if m in joined)
        if pos_hits > neg_hits and pos_hits > 0:
            return pos_label
        if neg_hits > pos_hits and neg_hits > 0:
            return neg_label
    return "neutral"


def _are_opposite_polarities(pol_a: str, pol_b: str) -> bool:
    for pos_label, _, neg_label, _ in _POLARITY_AXES:
        if {pol_a, pol_b} == {pos_label, neg_label}:
            return True
    return False


def _alias_for_polarity(term: str, polarity: str) -> str:
    safe_term = term.replace("-", "_")
    suffix_map = {
        "permanent-irreversible": "hard_purge",
        "soft-reversible": "logical_tombstone",
        "hard-guarantee": "strict_slo",
        "best-effort": "target_best_effort",
        "opt-in-restrictive": "explicit_opt_in",
        "opt-out-permissive": "default_opt_out",
        "synchronous-immediate": "sync_blocking",
        "asynchronous-delayed": "async_eventual",
    }
    suffix = suffix_map.get(polarity, "scoped")
    return f"{safe_term}__{suffix}"


def detect_chirality(docs: dict[str, str]) -> ChiralityReport:
    """Detect Semantic Chirality conflicts and build a Refraction glossary across team specs."""
    domains = sorted(docs.keys())
    per_domain_contexts: dict[str, dict[str, list[str]]] = {
        dom: _extract_term_contexts(docs[dom]) for dom in domains
    }

    term_domains: dict[str, list[str]] = {}
    for dom in domains:
        for term in per_domain_contexts[dom]:
            term_domains.setdefault(term, []).append(dom)

    shared_terms = sorted(t for t, doms in term_domains.items() if len(doms) >= 2)
    conflicts: list[ChiralityConflict] = []
    refraction_glossary: list[RefractionEntry] = []

    for term in shared_terms:
        doms = term_domains[term]
        polarities: dict[str, str] = {
            d: _classify_polarity(per_domain_contexts[d][term]) for d in doms
        }
        term_had_conflict = False
        for i, dom_a in enumerate(doms):
            for dom_b in doms[i + 1 :]:
                pol_a = polarities[dom_a]
                pol_b = polarities[dom_b]
                if _are_opposite_polarities(pol_a, pol_b):
                    term_had_conflict = True
                    conflicts.append(
                        ChiralityConflict(
                            term=term,
                            domain_a=dom_a,
                            polarity_a=pol_a,
                            context_a=per_domain_contexts[dom_a][term][0][:180],
                            domain_b=dom_b,
                            polarity_b=pol_b,
                            context_b=per_domain_contexts[dom_b][term][0][:180],
                            severity="HIGH",
                        )
                    )
        if term_had_conflict:
            domain_meanings = {d: per_domain_contexts[d][term][0][:160] for d in doms}
            aliases = {d: _alias_for_polarity(term, polarities[d]) for d in doms}
            refraction_glossary.append(
                RefractionEntry(
                    term=term,
                    domain_meanings=domain_meanings,
                    recommended_canonical_aliases=aliases,
                )
            )

    if not shared_terms:
        chirality_index = 0.0
    else:
        chirality_index = round(
            min(100.0, (len(refraction_glossary) / len(shared_terms)) * 100.0), 2
        )

    if chirality_index >= 60.0 or len(conflicts) >= 3:
        risk_grade = "CRITICAL"
    elif chirality_index >= 35.0 or len(conflicts) >= 2:
        risk_grade = "HIGH"
    elif len(conflicts) >= 1:
        risk_grade = "MODERATE"
    else:
        risk_grade = "LOW"

    return ChiralityReport(
        domains_analyzed=domains,
        shared_terms=shared_terms,
        conflicts=conflicts,
        refraction_glossary=refraction_glossary,
        chirality_index=chirality_index,
        risk_grade=risk_grade,
    )
