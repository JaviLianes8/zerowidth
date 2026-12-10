r"""Detect, reveal and strip zero-width and invisible characters in text.

``KINDS`` names the eight kinds of hidden character, in the order the classification
tries them; ``Kind`` is the matching ``Literal`` type. ``Style`` is the ``Literal`` of the
built-in ``reveal`` styles and ``Marker`` what ``reveal`` accepts as ``style``: a ``Style``
or a callable from ``Finding`` to ``str``. ``UNICODE_VERSION`` is the Unicode version of
the embedded tables.

>>> import zerowidth
>>> zerowidth.KINDS
('bidi', 'joiner', 'zero-width', 'tag', 'variation-selector', 'filler', 'format', 'ignorable')
>>> zerowidth.UNICODE_VERSION
'18.0.0'
>>> from typing import get_args
>>> get_args(zerowidth.Kind) == zerowidth.KINDS, get_args(zerowidth.Style)
(True, ('codepoint', 'escape', 'name'))
>>> marker: zerowidth.Marker = lambda item: f"[{item.label}]"
>>> zerowidth.reveal("a\u2060b", style=marker)
'a[U+2060]b'
"""

from __future__ import annotations

from ._bidi import unpaired_bidi
from ._chars import KINDS, Kind
from ._finding import Finding
from ._props import UNICODE_VERSION
from ._reveal import Marker, Style, reveal, strip_invisible
from ._scan import find_invisible, has_invisible, scan

__version__ = "1.0.0"

# The public class and functions show and pickle as zerowidth.<name>, so nothing depends
# on the private module that defines them (doctest then finds their examples here too).
for _public in (
    Finding,
    find_invisible,
    has_invisible,
    reveal,
    scan,
    strip_invisible,
    unpaired_bidi,
):
    _public.__module__ = __name__
del _public

__all__ = [
    "KINDS",
    "UNICODE_VERSION",
    "Finding",
    "Kind",
    "Marker",
    "Style",
    "find_invisible",
    "has_invisible",
    "reveal",
    "scan",
    "strip_invisible",
    "unpaired_bidi",
]
