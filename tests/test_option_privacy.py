"""Invalid option names do not belong in diagnostic messages."""

from __future__ import annotations

from collections.abc import Collection
from typing import cast

import pytest

from zerowidth import Finding, Kind, Style, reveal, scan


def test_unknown_options_are_not_echoed() -> None:
    name = "private-note"
    with pytest.raises(ValueError) as style_error:
        reveal("report", style=cast(Style, name))
    with pytest.raises(ValueError) as kinds_error:
        scan("report", kinds=[cast(Kind, name)])
    with pytest.raises(ValueError) as finding_error:
        Finding(0, 0x200B, cast(Kind, name))
    for error in (style_error, kinds_error, finding_error):
        assert name not in str(error.value)


def test_user_class_names_are_not_echoed() -> None:
    name = "SyntheticPrivateLabel"
    value = type(name, (), {})()
    with pytest.raises(TypeError, match="text must be str, not object") as text_error:
        scan(cast(str, value))
    with pytest.raises(TypeError, match="broad must be True or False, not object") as flag_error:
        scan("caption", broad=cast(bool, value))
    with pytest.raises(TypeError, match="kinds must be a collection") as kinds_error:
        scan("caption", kinds=cast(Collection[Kind], value))
    with pytest.raises(TypeError, match="each kind must be str, not object") as item_error:
        scan("caption", kinds=[cast(Kind, value)])
    with pytest.raises(TypeError, match="codepoint must be an int, not object") as finding_error:
        Finding(0, cast(int, value), "zero-width")
    for error in (text_error, flag_error, kinds_error, item_error, finding_error):
        assert name not in str(error.value)
