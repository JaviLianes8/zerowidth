"""Argument checks shared by the public functions, with bounded error messages."""

from __future__ import annotations

from typing import cast

from ._chars import KINDS, Kind

_BUILTIN_TYPE_LABELS = (
    (bool, "bool"),
    (int, "int"),
    (float, "float"),
    (str, "str"),
    (bytes, "bytes"),
    (bytearray, "bytearray"),
    (type(None), "NoneType"),
)


def type_name(value: object) -> str:
    """Use a fixed label rather than a name supplied by the caller's class.

    >>> type_name(b"")
    'bytes'
    """
    actual = type(value)
    for builtin, label in _BUILTIN_TYPE_LABELS:
        if actual is builtin:
            return label
    return "object"


def text_arg(text: object, what: str = "text") -> str:
    """Return ``text`` as a plain ``str``, or raise ``TypeError``.

    The real type is checked, not ``__class__``, and a ``str`` subclass is read as its
    plain value, so an argument cannot change how it iterates, slices or compares.

    >>> text_arg("abc")
    'abc'
    """
    if not issubclass(type(text), str):
        raise TypeError(f"{what} must be str, not {type_name(text)}")
    return str.__str__(cast(str, text))


def flag_arg(value: object, what: str) -> bool:
    """Return ``value`` if it is ``True`` or ``False``, else raise ``TypeError``.

    >>> flag_arg(True, "broad")
    True
    """
    if type(value) is not bool:
        raise TypeError(f"{what} must be True or False, not {type_name(value)}")
    return value


def kinds_arg(kinds: object) -> frozenset[Kind] | None:
    """Return the requested kinds as a frozenset; ``None`` stands for every kind.

    >>> sorted(kinds_arg(["tag", "bidi"]))
    ['bidi', 'tag']
    """
    if kinds is None:
        return None
    if issubclass(type(kinds), (str, bytes, bytearray)):
        raise TypeError("kinds must be a collection of kind names, not a single string")
    try:
        items = iter(cast("list[object]", kinds))
    except TypeError:
        raise TypeError(
            f"kinds must be a collection of kind names, not {type_name(kinds)}"
        ) from None
    wanted: set[Kind] = set()
    for kind in items:
        name = text_arg(kind, "each kind")
        if name not in KINDS:
            raise ValueError(f"unknown kind; expected one of {', '.join(KINDS)}")
        wanted.add(name)
    return frozenset(wanted)
