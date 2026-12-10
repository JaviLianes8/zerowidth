"""Bidi controls left open or closing nothing, the raw material of Trojan Source."""

from __future__ import annotations

import re

from ._args import text_arg
from ._finding import Finding
from ._pattern import char_class
from ._props import PARAGRAPH, code_points

_EMBEDDINGS = frozenset({0x202A, 0x202B, 0x202D, 0x202E})  # LRE, RLE, LRO, RLO
_ISOLATES = frozenset({0x2066, 0x2067, 0x2068})  # LRI, RLI, FSI
PDF = 0x202C
PDI = 0x2069
# The characters that matter: the controls and the paragraph separators (Bidi_Class B).
_RELEVANT = re.compile(
    char_class(sorted({*_EMBEDDINGS, *_ISOLATES, PDF, PDI, *code_points(PARAGRAPH)}))
)


def unpaired_bidi(text: str) -> list[Finding]:
    r"""Return the bidi controls that are not paired within their paragraph, in text order.

    An opener (LRE, RLE, LRO, RLO, LRI, RLI, FSI) is unpaired when its paragraph or the
    text ends before it is closed; a closer (PDF, PDI) is unpaired when there is nothing
    for it to close. Matching follows UAX #9: a PDF closes the latest embedding or
    override only when no isolate was opened after it (X7), and a PDI closes the latest
    isolate and cuts short every embedding opened inside it, which is reported because it
    never got its PDF (X6a). Paragraphs end at the characters of Bidi_Class B (line feed,
    carriage return, U+001C..U+001E, U+0085, U+2029), where every control is terminated
    (X8). The depth limit of 125 changes the levels UAX #9 assigns, not which closer
    matches which opener, so it plays no part here. Each finding has kind ``"bidi"``.

    >>> from zerowidth import unpaired_bidi
    >>> [f.label for f in unpaired_bidi("\u2067caption\n")]
    ['U+2067']
    >>> unpaired_bidi("a\u202eb\u202c and \u2067c\u2069")
    []
    >>> unpaired_bidi("\u202c")
    [Finding(index=0, codepoint=0x202C, kind='bidi')]
    """
    text = text_arg(text)
    found: list[Finding] = []
    stack: list[tuple[int, int]] = []  # open controls: (index, code point)
    isolates: list[int] = []  # positions in ``stack`` of the open isolates
    for match in _RELEVANT.finditer(text):
        index, cp = match.start(), ord(match.group())
        if cp in _EMBEDDINGS:
            stack.append((index, cp))
        elif cp in _ISOLATES:
            isolates.append(len(stack))
            stack.append((index, cp))
        elif cp == PDF:
            if stack and stack[-1][1] in _EMBEDDINGS:
                stack.pop()
            else:
                found.append(Finding(index, cp, "bidi"))
        elif cp == PDI:
            if isolates:
                top = isolates.pop()
                # X6a: embeddings still open inside the isolate end here without their PDF.
                found.extend(Finding(n, c, "bidi") for n, c in stack[top + 1 :])
                del stack[top:]
            else:
                found.append(Finding(index, cp, "bidi"))
        else:  # a paragraph separator: X8 terminates everything still open
            found.extend(Finding(n, c, "bidi") for n, c in stack)
            stack.clear()
            isolates.clear()
    found.extend(Finding(n, c, "bidi") for n, c in stack)
    found.sort(key=lambda item: item.index)
    return found
