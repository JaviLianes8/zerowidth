"""Invalid option names do not belong in diagnostic messages."""

from __future__ import annotations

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
