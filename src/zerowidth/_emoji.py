"""Find the hidden characters that belong to emoji sequences (UTS #51)."""

from __future__ import annotations

from collections.abc import Iterable

from ._props import EMOJI, EMOJI_VS_BASE, prop

ZWJ = 0x200D
VS15 = 0xFE0E
VS16 = 0xFE0F
KEYCAP = 0x20E3
BLACK_FLAG = 0x1F3F4
CANCEL_TAG = 0xE007F
# The RGI_Emoji_Tag_Sequence lines of emoji-sequences.txt (Emoji 18.0). UTS #51 Annex C
# allows any CLDR subdivision id, but accepting every id of the right shape would leave
# room for a few hidden bytes per flag, so only the recommended flags count.
RGI_FLAG_TAGS = frozenset({"gbeng", "gbsct", "gbwls"})
# The hidden characters an emoji sequence can hold.
KEEPABLE = frozenset({ZWJ, VS15, VS16, *range(0xE0020, 0xE0080)})
# Every character of an element is an emoji character or one of these; any other character
# ends whatever sequence came before it.
_CONTINUATIONS = KEEPABLE | {KEYCAP}


def _tag_end(text: str, start: int) -> int:
    """Return the index after a flag tag spec and its cancel tag at ``start``, or -1."""
    end = start
    while end < len(text) and 0xE0020 <= ord(text[end]) <= 0xE007E:
        end += 1
    if end >= len(text) or ord(text[end]) != CANCEL_TAG:
        return -1
    spec = "".join(chr(ord(char) - 0xE0000) for char in text[start:end])
    return end + 1 if spec in RGI_FLAG_TAGS else -1


def _element(text: str, start: int, kept: set[int]) -> tuple[int, bool]:
    """Parse one emoji ZWJ element at ``start``.

    Returns the end index (``start`` when nothing parses) and whether a joiner may follow.
    The hidden characters of the element are added to ``kept``. An emoji modifier is an
    emoji character itself, so a modifier sequence parses as two elements.
    """
    base = ord(text[start])
    code = prop(base)
    after = ord(text[start + 1]) if start + 1 < len(text) else -1
    if base < 0x80:
        # A digit, '#' or '*' is an emoji character by property, but it only renders as
        # an emoji in a keycap; anywhere else a selector or joiner could hide beside it.
        keycap = after == VS16 and start + 2 < len(text) and ord(text[start + 2]) == KEYCAP
        if not (code & EMOJI and keycap):
            return start, False
        kept.add(start + 1)
        return start + 3, True
    if not code & EMOJI:
        return start, False
    end = start + 1
    if after in (VS15, VS16) and code & EMOJI_VS_BASE:
        kept.add(end)
        end += 1
        if after == VS15:
            return end, False
    if base == BLACK_FLAG and end == start + 1:
        tags = _tag_end(text, end)
        if tags > 0:
            kept.update(range(end, tags))
            end = tags
    return end, True


def _parse(text: str, index: int, until: int, kept: set[int]) -> int:
    """Parse left to right from ``index`` until past ``until``; return where the parse stands."""
    while index <= until:
        end, chainable = _element(text, index, kept)
        if end == index:
            index += 1
            continue
        while chainable and end < len(text) - 1 and ord(text[end]) == ZWJ:
            pending: set[int] = set()
            after, next_chainable = _element(text, end + 1, pending)
            if after == end + 1:
                break
            kept.add(end)
            kept |= pending
            end, chainable = after, next_chainable
        index = end
    return index


def _restart(text: str, index: int, floor: int) -> int:
    """Walk back from ``index``, no further than ``floor``, to where the parse must stand."""
    while index > floor:
        cp = ord(text[index - 1])
        if cp not in _CONTINUATIONS and not prop(cp) & EMOJI:
            break
        index -= 1
    return index


def emoji_kept(text: str, candidates: Iterable[int]) -> set[int]:
    """Return the indices of joiners, presentation selectors and tags inside emoji.

    Only the text around ``candidates`` (indices of hidden characters) is parsed: the parse
    of the whole text always stands right after a character that cannot belong to an
    emoji sequence, so it can start there with the same result.
    """
    kept: set[int] = set()
    position = 0
    for hidden in sorted(candidates):
        if hidden >= position:
            position = _parse(text, _restart(text, hidden, position), hidden, kept)
    return kept
