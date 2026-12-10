"""Command line plumbing: bounded messages and a quiet stop when the reader goes away."""

from __future__ import annotations

import argparse
import os
import sys
from typing import TYPE_CHECKING, BinaryIO, NoReturn

if TYPE_CHECKING:
    from _typeshed import SupportsWrite

# Usage and input error messages are cut here, so a huge argument is never echoed back.
MESSAGE_LIMIT = 300


def cut(text: str, limit: int = MESSAGE_LIMIT) -> str:
    """Return ``text``, cut to ``limit`` characters with ``...`` when longer.

    >>> cut("abcdef", 3)
    'abc...'
    """
    return text if len(text) <= limit else text[:limit] + "..."


def visible(text: str) -> str:
    """Keep printable characters and make controls visible in a diagnostic label."""
    return "".join(char if char.isprintable() else ascii(char)[1:-1] for char in text)


def silence(stream: object) -> None:
    """Point ``stream``'s descriptor at the null device once its reader went away.

    Python flushes the standard streams at exit; on a closed pipe that flush fails with a
    warning, and on Windows with ``OSError`` 22. With the descriptor redirected every later
    write and flush succeeds. Only the failing stream changes.
    """
    try:
        fd = stream.fileno()  # type: ignore[attr-defined]
    except (AttributeError, OSError, ValueError):
        return
    null = os.open(os.devnull, os.O_WRONLY)
    if null != fd:  # a closed descriptor gets reused by open(): it already is the null device
        os.dup2(null, fd)
        os.close(null)


class Output:
    """Bytes for stdout that stop quietly when the reader goes away."""

    def __init__(self, stream: BinaryIO | None) -> None:
        self.stream = stream
        self.lost = stream is None

    def write(self, data: bytes) -> bool:
        """Write ``data``; return False once the output is lost."""
        if self.stream is None or self.lost:
            return False
        pending = memoryview(data)
        try:
            while pending:
                written = self.stream.write(pending)
                if type(written) is not int or not 0 < written <= len(pending):
                    self.lost = True
                    break
                pending = pending[written:]
        except (OSError, ValueError):
            self.lost = True
            silence(self.stream)
        return not self.lost

    def flush(self) -> None:
        """Flush, marking the output lost when that fails."""
        if self.stream is not None and not self.lost:
            try:
                self.stream.flush()
            except (OSError, ValueError):
                self.lost = True
                silence(self.stream)


def write_text(stream: SupportsWrite[str] | None, text: str) -> bool:
    """Write ``text`` to a text stream; return False when that is impossible."""
    try:
        if stream is None:
            return False
        stream.write(text)
        getattr(stream, "flush", lambda: None)()
    except (AttributeError, OSError, ValueError):
        silence(stream)
        return False
    return True


def error(message: str) -> None:
    """Report ``zerowidth: error: <message>`` on stderr, cut to ``MESSAGE_LIMIT``."""
    write_text(sys.stderr, f"zerowidth: error: {cut(visible(message))}\n")


class PlainHelpFormatter(argparse.RawDescriptionHelpFormatter):
    """Format help without checking terminal capabilities."""

    def __init__(self, prog: str) -> None:
        if sys.version_info >= (3, 14):
            super().__init__(prog, color=False)
        else:
            super().__init__(prog)


class Parser(argparse.ArgumentParser):
    """An argument parser with bounded errors that survives closed streams."""

    lost_output = False  # set when help or version text could not be written

    def _get_formatter(self) -> argparse.HelpFormatter:
        # Use the configured class without argparse's second color probe.
        return self.formatter_class(prog=self.prog)

    def error(self, message: str) -> NoReturn:
        # argparse's message can include a copy of the value it rejected.
        self.usage_error("invalid arguments (see --help)")

    def usage_error(self, message: str) -> NoReturn:
        """Show usage followed by a fixed message supplied by the command."""
        self.exit(2, f"{self.format_usage()}{self.prog}: error: {message}\n")

    def exit(self, status: int = 0, message: str | None = None) -> NoReturn:
        if message:
            write_text(sys.stderr, message)
        raise SystemExit(1 if status == 0 and self.lost_output else status)

    def _print_message(self, message: str, file: SupportsWrite[str] | None = None) -> None:
        # argparse passes stdout for help and version text, and means stderr by None.
        if message and not write_text(file if file is not None else sys.stderr, message):
            self.lost_output = True
