"""The command line tool, driven in process with byte streams and real files."""

from __future__ import annotations

import io
import sys
from pathlib import Path
from typing import TYPE_CHECKING, BinaryIO, cast

import pytest

import zerowidth
from zerowidth import _cli
from zerowidth._cli import main

if TYPE_CHECKING:
    from _typeshed import ReadableBuffer


def run(args: list[str], stdin: bytes = b"") -> tuple[int, bytes]:
    out = io.BytesIO()
    status = main(args, stdin=io.BytesIO(stdin), stdout=out)
    return status, out.getvalue()


def test_check_reports_path_line_column_and_exits_one(tmp_path: Path) -> None:
    path = tmp_path / "notes.txt"
    path.write_bytes("ok\nab\u200bc \u202e\n".encode())
    status, out = run(["check", str(path)])
    assert status == 1
    assert out.decode().splitlines() == [
        f"{path}:2:3: U+200B ZERO WIDTH SPACE (zero-width)",
        f"{path}:2:6: U+202E RIGHT-TO-LEFT OVERRIDE (bidi)",
    ]


def test_check_columns_restart_on_every_line() -> None:
    status, out = run(["check"], "\u200b\n\n x\u200b\nyy\u2060".encode())
    assert out.decode().splitlines() == [
        "<stdin>:1:1: U+200B ZERO WIDTH SPACE (zero-width)",
        "<stdin>:3:3: U+200B ZERO WIDTH SPACE (zero-width)",
        "<stdin>:4:3: U+2060 WORD JOINER (zero-width)",
    ]
    assert status == 1


def test_check_clean_input_exits_zero_and_prints_nothing() -> None:
    assert run(["check", "-"], b"all clear\n") == (0, b"")


def test_check_options_reach_the_scan() -> None:
    heart = "\u2764\ufe0f".encode()
    assert run(["check", "--keep-emoji"], heart) == (0, b"")
    assert run(["check"], heart)[0] == 1
    assert run(["check", "--narrow"], heart) == (0, b"")
    assert run(["check", "--kind", "bidi"], "a\u200b".encode()) == (0, b"")
    assert run(["check", "--keep-joiners"], "\u0647\u200c\u0627".encode()) == (0, b"")


def test_check_bidi_reports_only_unpaired_controls() -> None:
    text = "a\u202eb\u202c c\u2067d\n\u200b".encode()
    status, out = run(["check", "--bidi"], text)
    assert status == 1
    assert out == b"<stdin>:1:7: U+2067 RIGHT-TO-LEFT ISOLATE (unpaired bidi)\n"
    assert run(["check", "--bidi"], "a\u202eb\u202c\u200b".encode()) == (0, b"")


def test_strip_and_reveal_write_bytes_and_keep_newlines() -> None:
    text = "a\u200bb\r\nc\U000e0041\n".encode()
    assert run(["strip"], text) == (0, b"ab\r\nc\n")
    assert run(["reveal"], text) == (0, b"a<U+200B>b\r\nc<U+E0041>\n")
    assert run(["reveal", "--style", "escape"], text) == (0, b"a\\u200bb\r\nc\\U000e0041\n")
    assert run(["strip", "--keep-emoji"], "\u2764\ufe0f\u200b".encode()) == (
        0,
        "\u2764\ufe0f".encode(),
    )


def test_byte_order_mark_is_reported_not_swallowed() -> None:
    status, out = run(["check"], b"\xef\xbb\xbfhi")
    assert status == 1 and b"U+FEFF" in out


def test_invalid_utf8_is_an_error(capsys: pytest.CaptureFixture[str]) -> None:
    assert run(["check"], b"ok \xff") == (2, b"")
    assert "not valid UTF-8 at byte 3" in capsys.readouterr().err


def test_missing_file_is_an_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert run(["strip", str(tmp_path / "nope.txt")]) == (2, b"")
    assert "nope.txt" in capsys.readouterr().err


def test_usage_errors_exit_two(capsys: pytest.CaptureFixture[str]) -> None:
    for args in ([], ["check", "--kind", "emoji"], ["reveal", "--style", "html"], ["fix"]):
        with pytest.raises(SystemExit) as raised:
            run(args)
        assert raised.value.code == 2


def test_version_and_help(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        run(["--version"])
    assert capsys.readouterr().out.strip() == f"zerowidth {zerowidth.__version__}"
    with pytest.raises(SystemExit):
        run(["--help"])
    assert "exit status" in capsys.readouterr().out


def test_check_counts_lines_ended_by_cr_lf_or_lone_cr() -> None:
    zwsp = chr(0x200B).encode()
    text = b"a\rb" + zwsp + b"\r\nc" + zwsp + b"\n" + zwsp
    _, out = run(["check"], text)
    rows = [row.split(": ")[0] for row in out.decode().splitlines()]
    assert rows == ["<stdin>:2:2", "<stdin>:3:2", "<stdin>:4:1"]


def test_bidi_refuses_the_scan_options(capsys: pytest.CaptureFixture[str]) -> None:
    for option in (["--kind", "joiner"], ["--narrow"], ["--keep-emoji"], ["--keep-joiners"]):
        with pytest.raises(SystemExit) as raised:
            run(["check", "--bidi", *option], chr(0x202E).encode())
        assert raised.value.code == 2
    assert "--bidi" in capsys.readouterr().err


def test_strip_and_reveal_exit_zero_even_when_they_change_the_text() -> None:
    assert run(["strip"], "a\u200b".encode()) == (0, b"a")
    assert run(["reveal"], "a\u200b".encode())[0] == 0


def test_invalid_arguments_are_not_echoed(capsys: pytest.CaptureFixture[str]) -> None:
    token = "private-note"
    with pytest.raises(SystemExit) as raised:
        run(["reveal", "--style", token])
    assert raised.value.code == 2
    diagnostic = capsys.readouterr().err
    assert "usage:" in diagnostic and "see --help" in diagnostic
    assert token not in diagnostic


def test_path_label_shows_nonprinting_characters_without_renaming(tmp_path: Path) -> None:
    path = tmp_path / "co\u00adoperate.txt"
    path.write_text("co\u00adoperate", encoding="utf-8")
    status, out = run(["check", str(path)])
    assert status == 1
    assert b"co\\xadoperate.txt:1:3:" in out
    assert f"{path.name}".encode() not in out


def test_path_error_shows_nonprinting_characters(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "co\u00adoperate.txt"
    assert run(["check", str(path)]) == (2, b"")
    assert r"co\xadoperate.txt" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("args", "status"),
    [(["--help"], 1), (["--version"], 1), (["check", "--help"], 1), (["invalid"], 2)],
)
def test_closed_stdout_exit_status(
    monkeypatch: pytest.MonkeyPatch, args: list[str], status: int
) -> None:
    with io.StringIO() as stdout:
        stdout.close()
        monkeypatch.setattr(sys, "stdout", stdout)
        with pytest.raises(SystemExit) as raised:
            run(args)
    assert raised.value.code == status


def test_interrupted_parser_setup_exits_130(monkeypatch: pytest.MonkeyPatch) -> None:
    def interrupted() -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr(_cli, "_parser", interrupted)
    assert run(["check"]) == (130, b"")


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
