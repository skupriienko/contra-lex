"""Pure Python 1:1 parity fallback for Pure Safe Rust contra_lex_core."""

from __future__ import annotations

import math
from typing import Any

UNILATERAL_MARKERS: tuple[str, ...] = (
    "customer shall",
    "client shall",
    "user shall",
    "subscriber shall",
    "customer must",
    "client must",
    "user agrees",
    "customer agrees",
    "at customer's expense",
    "without notice",
    "without prior notice",
    "irrevocable",
    "perpetual",
    "waives all",
    "waives any",
)

BILATERAL_MARKERS: tuple[str, ...] = (
    "each party",
    "both parties",
    "either party",
    "mutually",
    "reciprocal",
    "mutual indemnification",
    "reasonable notice",
    "prior written notice",
    "capped at",
    "proportional",
)

DISCRETION_MARKERS: tuple[str, ...] = (
    "sole discretion",
    "sole and absolute discretion",
    "at its option",
    "in its opinion",
    "reserves the right",
    "at any time",
    "without cause",
    "for any reason",
)

LIABILITY_SKEW_MARKERS: tuple[str, ...] = (
    "indemnify and hold harmless",
    "without liability",
    "unlimited liability",
    "as-is",
    "as is",
    "no warranty",
    "disclaims all warranties",
    "not liable for any",
    "consequential damages",
)


def round4(val: float) -> float:
    """Round half-away-from-zero to 4 decimal places, matching Rust f64::round."""
    if not math.isfinite(val):
        return 0.0
    scaled = abs(val) * 10000.0
    rounded = math.copysign(math.floor(scaled + 0.5), val) / 10000.0
    return 0.0 if rounded == 0.0 else rounded


def _normalize_ws_lower(text: str) -> str:
    parts: list[str] = []
    cur: list[str] = []
    for ch in text:
        if ch.isspace():
            if cur:
                parts.append("".join(cur))
                cur.clear()
        else:
            cur.append(ch.lower() if ch.isascii() else ch)
    if cur:
        parts.append("".join(cur))
    return " ".join(parts)


def _count_markers(haystack: str, markers: tuple[str, ...]) -> int:
    return sum(haystack.count(m) for m in markers)


def score_contra_proferentem(text: str) -> dict[str, Any]:
    """Compute deterministic Contra Proferentem asymmetry score and risk grade."""
    norm = _normalize_ws_lower(text)
    unilateral_hits = _count_markers(norm, UNILATERAL_MARKERS)
    bilateral_hits = _count_markers(norm, BILATERAL_MARKERS)
    discretion_hits = _count_markers(norm, DISCRETION_MARKERS)
    liability_skew_hits = _count_markers(norm, LIABILITY_SKEW_MARKERS)
    obligation_hits = unilateral_hits

    total_signal = unilateral_hits + bilateral_hits + discretion_hits + liability_skew_hits
    if total_signal == 0:
        asymmetry_score = 0.0
    else:
        weighted = (
            float(unilateral_hits) + 1.5 * float(discretion_hits) + 1.5 * float(liability_skew_hits)
        )
        raw = (weighted / (float(total_signal) + 1.0)) * 100.0
        asymmetry_score = round4(min(raw, 100.0))

    if asymmetry_score >= 75.0:
        risk_grade = "CRITICAL"
    elif asymmetry_score >= 50.0:
        risk_grade = "HIGH"
    elif asymmetry_score >= 25.0:
        risk_grade = "MODERATE"
    else:
        risk_grade = "LOW"

    return {
        "unilateral_hits": unilateral_hits,
        "bilateral_hits": bilateral_hits,
        "discretion_hits": discretion_hits,
        "liability_skew_hits": liability_skew_hits,
        "obligation_hits": obligation_hits,
        "asymmetry_score": asymmetry_score,
        "risk_grade": risk_grade,
    }


def tokenize_ascii_lower(text: str) -> list[str]:
    """Tokenize into lowercase ASCII alphanumeric words, matching Rust core."""
    tokens: list[str] = []
    cur: list[str] = []
    for ch in text:
        if ch.isascii() and ch.isalnum():
            cur.append(ch.lower())
        elif cur:
            tokens.append("".join(cur))
            cur.clear()
    if cur:
        tokens.append("".join(cur))
    return tokens


def profile_zipf_mandelbrot(text: str) -> dict[str, Any]:
    """Compute Zipf-Mandelbrot token-frequency profile, matching Rust core 1:1."""
    tokens = tokenize_ascii_lower(text)
    total_tokens = len(tokens)
    if total_tokens == 0:
        return {
            "total_tokens": 0,
            "unique_types": 0,
            "type_token_ratio": 0.0,  # nosec B105
            "hapax_legomena": 0,
            "hapax_ratio": 0.0,
            "shannon_entropy": 0.0,
            "zipf_alpha": 0.0,
            "mandelbrot_b": 0.0,
            "top_tokens": [],
        }

    counts: dict[str, int] = {}
    for tok in tokens:
        counts[tok] = counts.get(tok, 0) + 1

    unique_types = len(counts)
    type_token_ratio = round4(unique_types / total_tokens)
    hapax_legomena = sum(1 for c in counts.values() if c == 1)
    hapax_ratio = round4(hapax_legomena / unique_types)

    entropy = 0.0
    for cnt in counts.values():
        p = cnt / total_tokens
        if p > 0.0:
            entropy -= p * math.log2(p)
    shannon_entropy = round4(entropy)

    sorted_items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    k = min(len(sorted_items), 50)
    if k < 2:
        zipf_alpha = 0.0
    else:
        sum_x = 0.0
        sum_y = 0.0
        sum_xx = 0.0
        sum_xy = 0.0
        for idx, (_tok, cnt) in enumerate(sorted_items[:k]):
            x = math.log(float(idx + 1))
            y = math.log(float(cnt))
            sum_x += x
            sum_y += y
            sum_xx += x * x
            sum_xy += x * y
        kf = float(k)
        denom = kf * sum_xx - sum_x * sum_x
        if abs(denom) < 1e-12:
            zipf_alpha = 0.0
        else:
            slope = (kf * sum_xy - sum_x * sum_y) / denom
            zipf_alpha = round4(max(-slope, 0.0))

    mandelbrot_b = round4(max(1.0 - type_token_ratio, 0.0) * 2.5)
    top_tokens: list[list[Any]] = [[tok, cnt] for tok, cnt in sorted_items[:10]]

    return {
        "total_tokens": total_tokens,
        "unique_types": unique_types,
        "type_token_ratio": type_token_ratio,
        "hapax_legomena": hapax_legomena,
        "hapax_ratio": hapax_ratio,
        "shannon_entropy": shannon_entropy,
        "zipf_alpha": zipf_alpha,
        "mandelbrot_b": mandelbrot_b,
        "top_tokens": top_tokens,
    }
