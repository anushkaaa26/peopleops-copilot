"""Presidio-compatible Indian & Global PII Redactor for PeopleOps Copilot."""
from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class RecognizerResult:
    """Presidio-compatible recognition span."""
    entity_type: str
    start: int
    end: int
    score: float
    placeholder: str


@dataclass
class RedactionResult:
    redacted_text: str
    pii_redacted_count: int
    pii_entities: list[str] = field(default_factory=list)
    spans: list[RecognizerResult] = field(default_factory=list)


# Ordered carefully so more specific patterns match before generic digit sequences.
_PII_PATTERNS: list[tuple[str, str, re.Pattern[str], float]] = [
    (
        "IN_PAN",
        "[IN_PAN]",
        re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b"),
        0.98,
    ),
    (
        "IFSC",
        "[IFSC_CODE]",
        re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b"),
        0.95,
    ),
    (
        "EMAIL",
        "[EMAIL]",
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
        0.99,
    ),
    (
        "IN_AADHAAR",
        "[IN_AADHAAR]",
        re.compile(r"(?<!\d)[2-9]\d{3}[\s-]?\d{4}[\s-]?\d{4}(?!\d)"),
        0.95,
    ),
    (
        "PHONE",
        "[PHONE]",
        re.compile(r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)|(?<!\d)\+\d{1,3}[\s-]?\d{3}[\s.-]?\d{3}[\s.-]?\d{4}(?!\d)"),
        0.93,
    ),
    (
        "SALARY_CTC",
        "[SALARY_CTC]",
        re.compile(
            r"(?i)(?:"
            r"(?:current\s+|expected\s+|annual\s+)?(?:ctc|salary|package|compensation)\s*(?:is|of|:|=|-)?\s*(?:₹|Rs\.?|INR|\$)?\s*\d[\d,]*(?:\.\d+)?\s*(?:LPA|Lakhs?|Lacs?|Cr|Crores?|K|per\s+annum|pa)?"
            r"|(?:₹|Rs\.?|INR)\s*\d[\d,]*(?:\.\d+)?\s*(?:LPA|Lakhs?\s*per\s*annum|Crores?\s*per\s*annum)"
            r"|\b\d+(?:\.\d+)?\s*LPA\b"
            r")"
        ),
        0.92,
    ),
    (
        "BANK_ACCOUNT",
        "[BANK_ACCOUNT]",
        re.compile(
            r"(?i)(?:(?:bank\s+)?(?:account|acct|a/c)(?:\s*(?:no\.?|number|#))?\s*(?:is|:|=|-)?\s*\d{9,18}\b|\b\d{11,18}\b)"
        ),
        0.90,
    ),
]


class PIIRedactor:
    """Deterministic + Presidio-compatible scrubber for Indian & global PII."""

    def analyze(self, text: str) -> list[RecognizerResult]:
        if not text:
            return []

        raw_matches: list[RecognizerResult] = []
        for entity_type, placeholder, pattern, score in _PII_PATTERNS:
            for m in pattern.finditer(text):
                raw_matches.append(
                    RecognizerResult(
                        entity_type=entity_type,
                        start=m.start(),
                        end=m.end(),
                        score=score,
                        placeholder=placeholder,
                    )
                )

        # Resolve overlapping spans: prefer earlier start, then higher score, then longer span
        raw_matches.sort(key=lambda r: (r.start, -r.score, -(r.end - r.start)))
        non_overlapping: list[RecognizerResult] = []
        last_end = -1
        for span in raw_matches:
            if span.start >= last_end:
                non_overlapping.append(span)
                last_end = span.end
        return non_overlapping

    def redact(self, text: str) -> RedactionResult:
        if not text:
            return RedactionResult(redacted_text="", pii_redacted_count=0)

        spans = self.analyze(text)
        if not spans:
            return RedactionResult(redacted_text=text, pii_redacted_count=0)

        chunks: list[str] = []
        cursor = 0
        entities_seen: list[str] = []
        for span in spans:
            chunks.append(text[cursor : span.start])
            chunks.append(span.placeholder)
            cursor = span.end
            if span.entity_type not in entities_seen:
                entities_seen.append(span.entity_type)
        chunks.append(text[cursor:])

        return RedactionResult(
            redacted_text="".join(chunks),
            pii_redacted_count=len(spans),
            pii_entities=entities_seen,
            spans=spans,
        )


_default_redactor = PIIRedactor()


def redact_pii(text: str) -> RedactionResult:
    """Convenience helper to redact PII before LLM inference and audit logging."""
    return _default_redactor.redact(text)
