"""Lookup tables for the 1993 Bai phonetic alphabet converter.

The tables intentionally keep orthographic parsing separate from contextual
phonological rules.  Dialect-specific behavior is applied in ``src.converter``.
"""

from __future__ import annotations

DIALECT_SOUTHERN = "southern"
DIALECT_CENTRAL = "central"

DIALECT_LABELS = {
    DIALECT_SOUTHERN: "Southern Dialect (南部方言 - 大理喜洲)",
    DIALECT_CENTRAL: "Central Dialect (中部方言 - 剑川金华)",
}

# Longest-match parsing is used, so multi-letter initials must be present here.
INITIALS_IPA = {
    "": "",
    "b": "p",
    "p": "pʰ",
    "m": "m",
    "f": "f",
    "d": "t",
    "t": "tʰ",
    "n": "n",
    "l": "l",
    "g": "k",
    "k": "kʰ",
    "ng": "ŋ",
    "h": "x",
    "j": "tɕ",
    "q": "tɕʰ",
    "x": "ɕ",
    "zh": "tʂ",
    "ch": "tʂʰ",
    "sh": "ʂ",
    "r": "ʐ",
    "z": "ts",
    "c": "tsʰ",
    "s": "s",
    "ss": "s",
    "y": "j",
    "w": "w",
    "v": "v",
}

# Base rimes.  Context-sensitive exceptions and dialectal transformations are
# handled by the converter so this table stays reusable and auditable.
RIMES_IPA = {
    "": "",
    "a": "a",
    "ai": "ai",
    "ao": "au",
    "e": "e",
    "ei": "ei",
    "er": "e",
    "i": "i",
    "ia": "ia",
    "iai": "iai",
    "iao": "iau",
    "ie": "ie",
    "ier": "ie",
    "io": "io",
    "iu": "iu",
    "o": "o",
    "ou": "ou",
    "u": "u",
    "ua": "ua",
    "uai": "uai",
    "ue": "ue",
    "uer": "ue",
    "ui": "ui",
    "uo": "uo",
    "v": "v",
    "va": "va",
    "ve": "ve",
    "vi": "vi",
    "vn": "ṽ",
    "an": "a",
    "ain": "ai",
    "en": "e",
    "ein": "ei",
    "in": "i",
    "ian": "ia",
    "ien": "ie",
    "on": "o",
    "uan": "ua",
    "uen": "ue",
    "uin": "ui",
    "un": "u",
    "n": "n",
}

TONE_IPA = {
    DIALECT_SOUTHERN: {
        "": "³³",
        "x": "³³",
        "l": "⁵⁵",
        "t": "³¹",
        "p": "⁴²",
        "f": "²¹",
        "z": "⁴³²",
    },
    DIALECT_CENTRAL: {
        "": "³³",
        "x": "³³",
        "l": "⁵⁵",
        "t": "³¹",
        "p": "⁴²",
        "f": "²¹",
        "z": "⁴²",
    },
}

TONE_LETTERS = frozenset({"x", "l", "t", "p", "f", "z"})
PALATAL_INITIALS = frozenset({"j", "q", "x", "y"})
DENTAL_SIBILANTS = frozenset({"z", "c", "s", "ss"})
NASAL_INITIALS = frozenset({"m", "n", "ng"})
SOUTHERN_ERHUA_RIMES = frozenset({"er", "ier", "uer"})
