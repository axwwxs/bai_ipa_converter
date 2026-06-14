"""Context-aware Bai romanization to IPA conversion."""

from __future__ import annotations

from data.mappings import (
    DENTAL_SIBILANTS,
    DIALECT_CENTRAL,
    DIALECT_SOUTHERN,
    INITIALS_IPA,
    NASAL_INITIALS,
    PALATAL_INITIALS,
    RIMES_IPA,
    SOUTHERN_ERHUA_RIMES,
    TONE_IPA,
)
from src.parser import ParsedSyllable, parse_text

COMBINING_TILDE = "\u0303"


class ConversionError(ValueError):
    """Raised when conversion cannot continue."""


def _nasalize(ipa: str) -> str:
    """Apply a combining tilde to vowel symbols in an IPA rime."""
    vowels = set("aeiouyvɛəɯɿʅ")
    out: list[str] = []
    applied = False
    for char in ipa:
        out.append(char)
        if char in vowels:
            out.append(COMBINING_TILDE)
            applied = True
    return "".join(out) if applied else ipa + COMBINING_TILDE


def convert_syllable(parsed: ParsedSyllable, dialect: str = DIALECT_SOUTHERN) -> str:
    """Convert a parsed syllable to IPA with tone superscripts."""
    if dialect not in TONE_IPA:
        raise ConversionError(f"Unknown dialect: {dialect}")

    initial_ipa = INITIALS_IPA.get(parsed.initial)
    if initial_ipa is None:
        raise ConversionError(f"Unknown initial {parsed.initial!r} in {parsed.original!r}")

    rime = parsed.rime
    if rime not in RIMES_IPA:
        raise ConversionError(f"Unknown rime {rime!r} in {parsed.original!r}")

    # Rule ②: palatal initials force orthographic ui to high-front rounded [y].
    if rime == "ui" and parsed.initial in PALATAL_INITIALS:
        rime_ipa = "y"
    # Rule ④: dental sibilants before i take the apical dental vowel.
    elif rime == "i" and parsed.initial in DENTAL_SIBILANTS:
        rime_ipa = "ɿ"
    else:
        rime_ipa = RIMES_IPA[rime]

    # Southern erhua values are lexical rimes in the scheme.
    if dialect == DIALECT_SOUTHERN and rime in SOUTHERN_ERHUA_RIMES:
        rime_ipa = RIMES_IPA[rime]

    # Central nasalized-vowel system: final n nasalizes the preceding vowel,
    # except isolated syllabic n and after nasal initials m/n/ng.
    if (
        dialect == DIALECT_CENTRAL
        and rime.endswith("n")
        and rime != "n"
        and parsed.initial not in NASAL_INITIALS
    ):
        oral_rime = RIMES_IPA.get(rime, rime[:-1])
        rime_ipa = _nasalize(oral_rime)

    tone = TONE_IPA[dialect].get(parsed.tone)
    if tone is None:
        raise ConversionError(f"Unknown tone {parsed.tone!r} in {parsed.original!r}")
    return f"{initial_ipa}{rime_ipa}{tone}"


def convert_text(text: str, dialect: str = DIALECT_SOUTHERN) -> list[str]:
    """Convert whitespace-separated Bai words into IPA syllable strings."""
    return [convert_syllable(parsed, dialect) for parsed in parse_text(text)]


def format_ipa(tokens: list[str]) -> str:
    """Format IPA tokens for display in the GUI."""
    if not tokens:
        return "/ /"
    return "/ " + " ".join(f"[{token}]" for token in tokens) + " /"
