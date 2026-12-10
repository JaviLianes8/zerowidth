"""Contract tests for incremental command output streams."""

from __future__ import annotations

import io
from typing import TYPE_CHECKING, BinaryIO, cast

import pytest

from zerowidth._cli import main

if TYPE_CHECKING:
    from _typeshed import ReadableBuffer


class LimitedWriter(io.RawIOBase):
    def __init__(self, limit: int | None) -> None:
        self.limit = limit
        self.data = bytearray()
        self.calls = 0

    def write(self, data: ReadableBuffer, /) -> int | None:
        self.calls += 1
        if self.limit is None:
            return None
        chunk = memoryview(data)[: self.limit]
        self.data.extend(chunk)
        return len(chunk)


def test_cli_completes_short_writes() -> None:
    output = LimitedWriter(1)
    status = main(["strip"], stdin=io.BytesIO("café".encode()), stdout=cast(BinaryIO, output))
    assert status == 0
    assert output.data == "café".encode()
    assert output.calls == len(output.data)


@pytest.mark.parametrize("limit", [0, None])
def test_cli_stops_when_output_does_not_progress(limit: int | None) -> None:
    output = LimitedWriter(limit)
    status = main(["strip"], stdin=io.BytesIO("café".encode()), stdout=cast(BinaryIO, output))
    assert status == 1
    assert output.data == b""
    assert output.calls == 1


@pytest.mark.parametrize("reply", [True, 1.0, "1"])
def test_cli_rejects_an_invalid_write_count(reply: object) -> None:
    class InvalidWriter(LimitedWriter):
        def write(self, data: ReadableBuffer, /) -> int:
            self.calls += 1
            return cast(int, reply)

    output = InvalidWriter(1)
    status = main(["strip"], stdin=io.BytesIO("café".encode()), stdout=cast(BinaryIO, output))
    assert status == 1
    assert output.calls == 1
