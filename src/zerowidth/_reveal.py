"""Remove or show hidden characters: ``strip_invisible`` and ``reveal``."""

from __future__ import annotations

from collections.abc import Callable, Collection
from typing import Literal, cast

from ._args import type_name
from ._chars import Kind
from ._finding import Finding
from ._pattern import pattern
from ._scan import find, options

Style = Literal["codepoint", "escape", "name"]
Marker = Style | Callable[[Finding], str]


def replace(text: str, found: list[Finding], marker: Callable[[Finding], str]) -> str:
    """Return ``text`` with each finding replaced by ``marker(finding)``."""
    parts: list[str] = []
    last = 0
    for item in found:
        parts.append(text[last : item.index])
        parts.append(marker(item))
        last = item.index + 1
    parts.append(text[last:])
    return "".join(parts)


def strip_invisible(
    text: str,
    *,
    broad: bool = True,
    keep_emoji: bool = False,
    keep_joiners: bool = False,
    kinds: Collection[Kind] | None = None,
) -> str:
    r"""Return ``text`` without its hidden characters (same options and errors as ``scan``).

    >>> from zerowidth import strip_invisible
    >>> strip_invisible("in\u200bvo\ufeffice")
    'invoice'
    >>> strip_invisible("line one\tword\r\n\xa0end") == "line one\tword\r\n\xa0end"
    True
    """
    text, broad, keep_emoji, keep_joiners, wanted = options(
        text, broad, keep_emoji, keep_joiners, kinds
    )
    if not (keep_emoji or keep_joiners):
        return pattern(broad, wanted).sub("", text)
    return replace(text, find(text, broad, keep_emoji, keep_joiners, wanted), lambda item: "")


def _escape(item: Finding) -> str:
    return f"\\u{item.codepoint:04x}" if item.codepoint <= 0xFFFF else f"\\U{item.codepoint:08x}"


_STYLES: dict[str, Callable[[Finding], str]] = {
    "codepoint": lambda item: f"<{item.label}>",
    "escape": _escape,
    "name": lambda item: f"<{item.name}>",
}


def _marker(style: object) -> Callable[[Finding], str]:
    if issubclass(type(style), str):
        name = str.__str__(cast(str, style))
        if name not in _STYLES:
            raise ValueError("unknown style; expected codepoint, escape or name")
        return _STYLES[name]
    if not callable(style):
        raise ValueError("unknown style; expected a style name or a callable")
    call = cast(Callable[[Finding], object], style)

    def checked(item: Finding) -> str:
        shown = call(item)
        if not issubclass(type(shown), str):
            raise TypeError(f"the style callable must return str, not {type_name(shown)}")
        return str.__str__(shown)

    return checked


def reveal(
    text: str,
    *,
    style: Marker = "codepoint",
    broad: bool = True,
    keep_emoji: bool = False,
    keep_joiners: bool = False,
    kinds: Collection[Kind] | None = None,
) -> str:
    r"""Return ``text`` with each hidden character replaced by a visible marker.

    ``style`` is ``"codepoint"`` (``<U+200B>``), ``"escape"`` (``\u200b``, or ``\U000e0041``
    past U+FFFF), ``"name"`` (``<ZERO WIDTH SPACE>``, ``<U+XXXX>`` for an unnamed one) or a
    callable that receives the ``Finding`` and returns a ``str``; whatever it raises
    propagates. The other options and errors are those of ``scan``; a ``style`` that is
    neither a recognised name nor a callable raises ``ValueError``. A callable
    that returns a non-string raises ``TypeError``.

    >>> from zerowidth import reveal
    >>> reveal("in\u200bvoice")
    'in<U+200B>voice'
    >>> print(reveal("in\u200bvoice", style="escape"))
    in\u200bvoice
    >>> reveal("in\u200bvoice", style="name")
    'in<ZERO WIDTH SPACE>voice'
    >>> reveal("a\u202eb", style=lambda item: f"[{item.kind}]")
    'a[bidi]b'
    """
    checked = options(text, broad, keep_emoji, keep_joiners, kinds)
    marker = _marker(style)
    return replace(checked[0], find(*checked), marker)
