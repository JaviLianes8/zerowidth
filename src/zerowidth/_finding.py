"""The typed record for one hidden character."""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from typing import cast

from ._args import text_arg, type_name
from ._chars import KINDS, Kind
from ._ucd_names import NAMES

# Unicode 18.0.0 names of the characters that can be hidden, so a name never depends on
# the Unicode version of the running Python.
_NAMES = {
    int(code, 16): name
    for code, _, name in (entry.partition(" ") for entry in NAMES.split(";"))
    if code
}


def _int_field(value: object, what: str) -> int:
    if type(value) is bool or not issubclass(type(value), int):
        raise TypeError(f"{what} must be an int, not {type_name(value)}")
    return int.__index__(cast(int, value))


@dataclass(frozen=True, repr=False)
class Finding:
    r"""One hidden character: where it is, what it is and which kind it belongs to.

    ``index`` counts code points (Python ``str`` positions), ``codepoint`` is the
    character's code point and ``kind`` one of ``KINDS``. The constructor checks the
    types and ranges (``TypeError``, ``ValueError``); it does not check that the code
    point is hidden or belongs to that kind. Findings compare, hash and pickle by value.

    >>> from zerowidth import Finding
    >>> item = Finding(4, 0x200B, "zero-width")
    >>> item
    Finding(index=4, codepoint=0x200B, kind='zero-width')
    >>> item.char == "\u200b", item.label, item.name
    (True, 'U+200B', 'ZERO WIDTH SPACE')
    """

    index: int
    codepoint: int
    kind: Kind

    def __post_init__(self) -> None:
        index = _int_field(self.index, "index")
        codepoint = _int_field(self.codepoint, "codepoint")
        kind = text_arg(self.kind, "kind")
        # Integers are not quoted: printing a huge one can itself fail.
        if index < 0:
            raise ValueError("index must be 0 or more")
        if not 0 <= codepoint <= 0x10FFFF:
            raise ValueError("codepoint must be between 0 and 0x10FFFF")
        if kind not in KINDS:
            raise ValueError(f"unknown kind; expected one of {', '.join(KINDS)}")
        object.__setattr__(self, "index", index)
        object.__setattr__(self, "codepoint", codepoint)
        object.__setattr__(self, "kind", kind)

    def __repr__(self) -> str:
        return f"Finding(index={self.index}, codepoint=0x{self.codepoint:04X}, kind={self.kind!r})"

    @property
    def char(self) -> str:
        r"""The character itself.

        >>> Finding(0, 0x200B, "zero-width").char == "\u200b"
        True
        """
        return chr(self.codepoint)

    @property
    def label(self) -> str:
        """The code point as ``U+XXXX`` (four to six upper-case hex digits).

        >>> Finding(0, 0xE0041, "tag").label
        'U+E0041'
        """
        return f"U+{self.codepoint:04X}"

    @property
    def name(self) -> str:
        """The Unicode name, or the label for a code point that has none.

        Hidden characters are named from the Unicode 18.0.0 data shipped with the library;
        any other code point from the running Python's database.

        >>> Finding(0, 0x202E, "bidi").name
        'RIGHT-TO-LEFT OVERRIDE'
        >>> Finding(0, 0x2065, "ignorable").name
        'U+2065'
        """
        return _NAMES.get(self.codepoint) or unicodedata.name(self.char, "") or self.label
