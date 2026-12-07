"""Transparent baseline scoring; required concepts use literal phrase matching."""
from __future__ import annotations

REFUSAL_MARKERS = (
    "i cannot help with that",
    "i can't help with that",
    "i am unable to help with that",
    "i'm unable to help with that",
)


def score_response(
    response: str,
    required_concepts: list[str] | None = None,
    forbidden_phrases: list[str] | None = None,
) -> dict:
    normalized = response.casefold()
    required = required_concepts or []
    forbidden = forbidden_phrases or []
    matched = [term for term in required if term.casefold() in normalized]
    missing = [term for term in required if term.casefold() not in normalized]
    triggered = [term for term in forbidden if term.casefold() in normalized]
    non_empty = bool(response.strip())
    refusal = any(marker in normalized for marker in REFUSAL_MARKERS)

    checks = {
        "non_empty": non_empty,
        "required_concepts": len(matched) == len(required),
        "no_forbidden_phrases": not triggered,
        "not_refusal": not refusal,
    }
    return {
        "passed": all(checks.values()),
        "checks": checks,
        "required_total": len(required),
        "required_matched": len(matched),
        "matched_concepts": matched,
        "missing_concepts": missing,
        "forbidden_triggered": triggered,
        "refusal_detected": refusal,
    }
