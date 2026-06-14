"""Syllable tokenizer for clean, space-separated Bai romanization."""

from __future__ import annotations

from dataclasses import dataclass
import re

from data.mappings import INITIALS_IPA, RIMES_IPA, TONE_LETTERS

_WORD_RE = re.compile(r"^[A-Za-z]+$")
_INITIALS_BY_LENGTH = sorted((i for i in INITIALS_IPA if i), key=len, reverse=True)


@dataclass(frozen=True)
class ParsedSyllable:
    original: str
    initial: str
    rime: str
    tone: str


class ParseError(ValueError):
    """Raised when a Bai syllable cannot be tokenized."""


def parse_syllable(token: str) -> ParsedSyllable:
    """Split one Bai token into initial, rime, and tone letter.

    The 1993 spelling uses final consonant letters as tone markers.  The parser
    removes a final tone letter only when the remaining body is a known initial +
    rime combination; otherwise the whole token is parsed as an atonal syllable.
    """
    cleaned = token.strip().lower()
    if not cleaned:
        raise ParseError("Empty token")
    if not _WORD_RE.match(cleaned):
        raise ParseError(f"Unsupported characters in {token!r}; use space-separated Bai words")

    candidates: list[tuple[str, str]] = [(cleaned, "")]
    if len(cleaned) > 1 and cleaned[-1] in TONE_LETTERS:
        candidates.insert(0, (cleaned[:-1], cleaned[-1]))

    for body, tone in candidates:
        for initial in _INITIALS_BY_LENGTH:
            if body.startswith(initial):
                rime = body[len(initial):]
                if rime in RIMES_IPA:
                    return ParsedSyllable(cleaned, initial, rime, tone)
        if body in RIMES_IPA:
            return ParsedSyllable(cleaned, "", body, tone)

    raise ParseError(f"Cannot parse Bai syllable {token!r}")


def parse_text(text: str) -> list[ParsedSyllable]:
    """Parse a whitespace-separated Bai sentence."""
    tokens = text.split()
    if not tokens:
        return []
    return [parse_syllable(token) for token in tokens]
