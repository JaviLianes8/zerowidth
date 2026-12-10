"""Compiled character classes of the hidden characters, so the scanning runs inside ``re``."""

from __future__ import annotations

import re
from functools import cache

from ._chars import INVISIBLE, Kind, is_hidden, kind_of
from ._props import CF, DICP, code_points


def char_class(cps: list[int]) -> str:
    r"""Return a regular expression matching exactly the code points ``cps`` (sorted).

    >>> print(char_class([0x200B, 0x200C, 0x200D, 0xFEFF]))
    [\U0000200b-\U0000200d\U0000feff]
    >>> re.fullmatch(char_class([]), "a") is None
    True
    """
    if not cps:
        return "(?!)"
    parts: list[str] = []
    first = last = cps[0]
    for cp in [*cps[1:], -1]:
        if cp == last + 1:
            last = cp
            continue
        parts.append(f"\\U{first:08x}" if first == last else f"\\U{first:08x}-\\U{last:08x}")
        first = last = cp
    return "[" + "".join(parts) + "]"


def hidden_code_points(broad: bool) -> list[int]:
    """Return, in order, every code point that is hidden in narrow or broad mode."""
    # Only the curated set and the default-ignorable or format runs can be hidden;
    # ``is_hidden`` stays the one definition.
    candidates = set(INVISIBLE) | (set(code_points(DICP | CF)) if broad else set())
    return sorted(cp for cp in candidates if is_hidden(cp, broad))


@cache
def pattern(broad: bool, kinds: frozenset[Kind] | None) -> re.Pattern[str]:
    """Return the compiled class of the hidden characters of the given kinds (``None``: all)."""
    cps = [cp for cp in hidden_code_points(broad) if kinds is None or kind_of(cp) in kinds]
    return re.compile(char_class(cps))
