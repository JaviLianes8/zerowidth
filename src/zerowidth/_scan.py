"""Find hidden characters: ``scan``, ``has_invisible`` and ``find_invisible``."""

from __future__ import annotations

from collections.abc import Collection

from ._args import flag_arg, kinds_arg, text_arg
from ._chars import Kind, kind_of
from ._emoji import KEEPABLE, emoji_kept
from ._finding import Finding
from ._joiners import ZWJ, ZWNJ, joiners_kept
from ._pattern import pattern

Options = tuple[str, bool, bool, bool, "frozenset[Kind] | None"]


def options(text: object, broad: object, emoji: object, joiners: object, kinds: object) -> Options:
    """Check the arguments every function shares and return them in plain form."""
    return (
        text_arg(text),
        flag_arg(broad, "broad"),
        flag_arg(emoji, "keep_emoji"),
        flag_arg(joiners, "keep_joiners"),
        kinds_arg(kinds),
    )


def find(
    text: str, broad: bool, emoji: bool, joiners: bool, kinds: frozenset[Kind] | None
) -> list[Finding]:
    """The findings for checked arguments (see ``scan``)."""
    found = [
        Finding(m.start(), ord(m[0]), kind_of(ord(m[0])))
        for m in pattern(broad, kinds).finditer(text)
    ]
    if found and (emoji or joiners):
        kept: set[int] = set()
        if emoji:
            kept |= emoji_kept(text, [f.index for f in found if f.codepoint in KEEPABLE])
        if joiners:
            kept |= joiners_kept(text, [f.index for f in found if f.codepoint in (ZWNJ, ZWJ)])
        found = [item for item in found if item.index not in kept]
    return found


def scan(
    text: str,
    *,
    broad: bool = True,
    keep_emoji: bool = False,
    keep_joiners: bool = False,
    kinds: Collection[Kind] | None = None,
) -> list[Finding]:
    r"""Return a ``Finding`` for every hidden character of ``text``, in text order.

    ``broad`` (default) counts the curated set plus every Unicode 18.0 default-ignorable
    code point and every format character except the visible Prepended_Concatenation_Mark
    ones; ``broad=False`` counts the curated set only. ``keep_emoji`` leaves out the
    joiners, presentation selectors and tags that belong to an emoji sequence;
    ``keep_joiners`` leaves out the joiners UTS #39 allows inside words. ``kinds`` (a
    collection of names from ``KINDS``) keeps only those kinds. Raises ``TypeError`` for a
    ``text`` that is not a ``str``, a flag that is not ``True`` or ``False`` or ``kinds``
    given as one string, and ``ValueError`` for an unknown kind.

    >>> from zerowidth import scan
    >>> scan("pass\u200bword")
    [Finding(index=4, codepoint=0x200B, kind='zero-width')]
    >>> [(f.index, f.kind) for f in scan("a\u202eb\ufe0fc", kinds={"bidi"})]
    [(1, 'bidi')]
    >>> scan("\u2764\ufe0f", keep_emoji=True), scan("\ufe0f", broad=False)
    ([], [])
    """
    return find(*options(text, broad, keep_emoji, keep_joiners, kinds))


def has_invisible(
    text: str,
    *,
    broad: bool = True,
    keep_emoji: bool = False,
    keep_joiners: bool = False,
    kinds: Collection[Kind] | None = None,
) -> bool:
    r"""Report whether ``text`` holds a hidden character (same options and errors as ``scan``).

    >>> from zerowidth import has_invisible
    >>> has_invisible("in\u200bvoice"), has_invisible("invoice")
    (True, False)
    >>> has_invisible("\u0600\u0661")  # ARABIC NUMBER SIGN draws a visible sign
    False
    """
    text, broad, keep_emoji, keep_joiners, wanted = options(
        text, broad, keep_emoji, keep_joiners, kinds
    )
    if keep_emoji or keep_joiners:
        return bool(find(text, broad, keep_emoji, keep_joiners, wanted))
    return pattern(broad, wanted).search(text) is not None


def find_invisible(
    text: str,
    *,
    broad: bool = True,
    keep_emoji: bool = False,
    keep_joiners: bool = False,
    kinds: Collection[Kind] | None = None,
) -> list[tuple[int, int]]:
    r"""List ``(index, code point)`` for each hidden character (same options as ``scan``).

    >>> from zerowidth import find_invisible
    >>> find_invisible("in\u200bvo\ufeffice")
    [(2, 8203), (5, 65279)]
    """
    found = find(*options(text, broad, keep_emoji, keep_joiners, kinds))
    return [(item.index, item.codepoint) for item in found]
