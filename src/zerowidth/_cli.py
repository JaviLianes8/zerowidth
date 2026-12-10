"""The ``zerowidth`` command: check, strip or reveal hidden characters in files."""

from __future__ import annotations

import argparse
import re
import sys
from bisect import bisect_right
from collections.abc import Iterator, Sequence
from typing import BinaryIO

from . import __version__
from ._bidi import unpaired_bidi
from ._chars import KINDS
from ._cli_io import Output, Parser, PlainHelpFormatter, error, visible
from ._finding import Finding
from ._reveal import reveal, strip_invisible
from ._scan import scan

EPILOG = """examples:
  zerowidth check notes.txt main.py      report hidden characters, exit 1 if any
  zerowidth check --bidi main.c           only bidi controls left unpaired
  zerowidth strip --keep-emoji < in.txt   copy stdin to stdout without them
  zerowidth reveal --style name in.txt    show them as <ZERO WIDTH SPACE>

exit status: check gives 0 when nothing is found and 1 when something is; strip and
reveal give 0; every command gives 2 on a usage or input error, and 1 when the reader
of its output goes away early, or 130 on keyboard interruption"""
_LINE_END = re.compile(r"\r\n|\r|\n")
# File names quoted in error messages are cut to this many characters.
NAME_LIMIT = 80


class InputError(Exception):
    """A file that cannot be read or is not UTF-8."""


def _parser() -> Parser:
    parser = Parser(
        prog="zerowidth",
        description="Check, strip or reveal zero-width and invisible characters (UTF-8 input).",
        epilog=EPILOG,
        formatter_class=PlainHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"zerowidth {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in (
        ("check", "report each hidden character as path:line:col"),
        ("strip", "write the text without hidden characters to stdout"),
        ("reveal", "write the text with hidden characters shown as markers"),
    ):
        sub = commands.add_parser(
            name, help=text, description=text, formatter_class=PlainHelpFormatter
        )
        sub.add_argument("files", nargs="*", metavar="FILE", help="files to read; '-' is stdin")
        sub.add_argument("--narrow", action="store_true", help="only the curated set")
        sub.add_argument("--keep-emoji", action="store_true", help="keep emoji sequences")
        sub.add_argument("--keep-joiners", action="store_true", help="keep joiners in words")
        sub.add_argument("--kind", action="append", choices=KINDS, help="only this kind")
        if name == "check":
            sub.add_argument("--bidi", action="store_true", help="only unpaired bidi controls")
        if name == "reveal":
            sub.add_argument(
                "--style", choices=("codepoint", "escape", "name"), default="codepoint"
            )
    return parser


def _read(name: str, stdin: BinaryIO | None) -> str:
    shown = name if len(name) <= NAME_LIMIT else "..." + name[-(NAME_LIMIT - 3) :]
    try:
        if name == "-":
            if stdin is None:
                raise InputError("<stdin>: not available")
            data = stdin.read()
        else:
            with open(name, "rb") as handle:
                data = handle.read()
    except OSError as problem:
        raise InputError(f"{shown}: {problem.strerror or 'cannot read input'}") from problem
    except ValueError as problem:
        raise InputError(f"{shown}: invalid input path") from problem
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as problem:
        raise InputError(f"{shown}: not valid UTF-8 at byte {problem.start}") from problem


def _rows(name: str, text: str, found: list[Finding], unpaired: bool) -> Iterator[bytes]:
    # Lines end at CR LF, CR or LF; columns count code points from 1.
    starts = [0, *(match.end() for match in _LINE_END.finditer(text))]
    what = "unpaired " if unpaired else ""
    for item in found:
        line = bisect_right(starts, item.index)
        column = item.index - starts[line - 1] + 1
        row = f"{name}:{line}:{column}: {item.label} {item.name} ({what}{item.kind})\n"
        yield row.encode("utf-8", "replace")


def main(
    argv: Sequence[str] | None = None,
    stdin: BinaryIO | None = None,
    stdout: BinaryIO | None = None,
) -> int:
    """Run the command line tool and return its exit status.

    Usage errors, ``--help`` and ``--version`` end through ``SystemExit`` as with argparse.
    """
    try:
        parser = _parser()
        args = parser.parse_args(argv)
        if getattr(args, "bidi", False) and (
            args.narrow or args.keep_emoji or args.keep_joiners or args.kind
        ):
            parser.usage_error("--bidi checks bidi pairing only and takes no other option")
        source = stdin if stdin is not None else getattr(sys.stdin, "buffer", None)
        out = Output(stdout if stdout is not None else getattr(sys.stdout, "buffer", None))
        return _run(args, source, out)
    except KeyboardInterrupt:
        return 130


def _run(args: argparse.Namespace, source: BinaryIO | None, out: Output) -> int:
    options = {
        "broad": not args.narrow,
        "keep_emoji": args.keep_emoji,
        "keep_joiners": args.keep_joiners,
        "kinds": args.kind,
    }
    try:
        texts = [(name, _read(name, source)) for name in args.files or ["-"]]
    except InputError as problem:
        error(str(problem))
        return 2
    found_any = False
    for name, text in texts:
        if args.command == "strip":
            out.write(strip_invisible(text, **options).encode("utf-8"))
        elif args.command == "reveal":
            out.write(reveal(text, style=args.style, **options).encode("utf-8"))
        else:
            found = unpaired_bidi(text) if args.bidi else scan(text, **options)
            found_any = found_any or bool(found)
            shown = "<stdin>" if name == "-" else visible(name)
            for row in _rows(shown, text, found, args.bidi):
                if not out.write(row):
                    break
        if out.lost:
            break
    out.flush()
    return 1 if found_any or out.lost else 0
