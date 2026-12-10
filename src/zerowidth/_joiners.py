"""Find the joiners that UTS #39 section 3.1.1.1 allows (contexts A1, A2 and B)."""

from __future__ import annotations

import unicodedata
from collections.abc import Iterable

from ._props import (
    COMBINING,
    JOIN_DUAL,
    JOIN_LEFT,
    JOIN_RIGHT,
    LETTER,
    NONSPACING,
    TRANSPARENT,
    VIRAMA,
    VOWEL_DEPENDENT,
    joining,
    prop,
    script,
)

ZWNJ = 0x200C
ZWJ = 0x200D


class _Codes:
    """The property codes of a text, looked up on first use."""

    __slots__ = ("cache", "text")

    def __init__(self, text: str) -> None:
        self.text = text
        self.cache: dict[int, int] = {}

    def __len__(self) -> int:
        return len(self.text)

    def __getitem__(self, index: int) -> int:
        code = self.cache.get(index)
        if code is None:
            code = self.cache[index] = prop(ord(self.text[index]))
        return code


def _mark1(code: int) -> bool:
    # $M1 of UTS #39: a nonspacing mark with a non-zero combining class.
    return bool(code & NONSPACING and code & COMBINING)


def _letter_before(codes: _Codes, index: int) -> int:
    """Skip ``$M*`` back from ``index``; return the index of the ``$L`` there, or -1."""
    while index >= 0 and codes[index] & NONSPACING:
        index -= 1
    return index if index >= 0 and codes[index] & LETTER else -1


def _conjunct_start(codes: _Codes, joiner: int) -> int:
    """Match ``$L $M* $V $M1*`` ending just before ``joiner``; return its start or -1."""
    first = joiner
    virama = False
    while first > 0 and _mark1(codes[first - 1]):
        first -= 1
        virama = virama or bool(codes[first] & VIRAMA)
    # Every virama inside the $M1* run has the same $M* $L before it, so one look decides.
    if virama:
        start = _letter_before(codes, first - 1)
        if start >= 0:
            return start
    # A spacing virama (not $M1) can still be the $V right before the run.
    if first > 0 and codes[first - 1] & VIRAMA:
        return _letter_before(codes, first - 2)
    return -1


def _a1(codes: _Codes, joiner: int) -> int:
    """Match ``$LJ $T* ZWNJ $RJ`` around ``joiner``; return the start of the match or -1."""
    after = joiner + 1
    if after >= len(codes) or joining(codes[after]) not in (JOIN_RIGHT, JOIN_DUAL):
        return -1
    before = joiner - 1
    while before >= 0 and codes[before] & TRANSPARENT:
        before -= 1
    if before < 0 or joining(codes[before]) not in (JOIN_LEFT, JOIN_DUAL):
        return -1
    return before


def _a2_end(codes: _Codes, joiner: int) -> int:
    """The ``$M1* $L`` tail after a ZWNJ; return the index after the letter or -1."""
    after = joiner + 1
    while after < len(codes) and _mark1(codes[after]):
        after += 1
    return after + 1 if after < len(codes) and codes[after] & LETTER else -1


def _acceptable(codes: _Codes, start: int, end: int) -> bool:
    """The global conditions: a single script (Common and Inherited aside) and NFC."""
    scripts = {script(codes[index]) for index in range(start, end)} - {-1}
    return len(scripts) <= 1 and unicodedata.is_normalized("NFC", codes.text[start:end])


def joiners_kept(text: str, candidates: Iterable[int]) -> set[int]:
    """Return the indices among ``candidates`` of the ZWNJ and ZWJ in an allowed context."""
    codes = _Codes(text)
    kept: set[int] = set()
    for index in candidates:
        cp = ord(text[index])
        spans: list[tuple[int, int]] = []
        if cp == ZWNJ:
            spans.append((_a1(codes, index), index + 2))
            start = _conjunct_start(codes, index)
            if start >= 0:
                spans.append((start, _a2_end(codes, index)))
        elif cp == ZWJ:
            follows = index + 1 < len(codes) and codes[index + 1] & VOWEL_DEPENDENT
            spans.append((_conjunct_start(codes, index), -1 if follows else index + 1))
        if any(s >= 0 and e >= 0 and _acceptable(codes, s, e) for s, e in spans):
            kept.add(index)
    return kept
