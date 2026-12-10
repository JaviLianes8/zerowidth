"""Readers for the fetched Unicode data files, shared by the table generator and the tests."""

from __future__ import annotations

import re
from pathlib import Path

_LINE = re.compile(r"^([0-9A-F]{4,6})(?:\.\.([0-9A-F]{4,6}))?\s*;\s*([^#]+?)\s*(?:#|$)")
DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"


def ranges(path: Path) -> list[tuple[int, int, str]]:
    """Return ``(first, last, value)`` for every data line of a UCD property file."""
    found: list[tuple[int, int, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = _LINE.match(line)
        if match:
            first = int(match.group(1), 16)
            last = int(match.group(2) or match.group(1), 16)
            found.append((first, last, match.group(3)))
    return found


def unicode_version(ucd_dir: Path) -> str:
    """Read the Unicode version from the DerivedCoreProperties.txt header."""
    head = (ucd_dir / "DerivedCoreProperties.txt").read_text(encoding="utf-8")[:500]
    match = re.search(r"DerivedCoreProperties-(\d+\.\d+\.\d+)\.txt", head)
    if match is None:
        raise ValueError("cannot find the Unicode version in DerivedCoreProperties.txt")
    return match.group(1)


def script_names(ucd_dir: Path) -> list[str]:
    """Return ``Unknown`` followed by every script of Scripts.txt in sorted order."""
    names = sorted({value for _, _, value in ranges(ucd_dir / "Scripts.txt")})
    return ["Unknown", *names]


def character_names(ucd_dir: Path) -> dict[int, str]:
    """Return the Name of every code point UnicodeData.txt names (not the ``<...>`` ranges)."""
    names: dict[int, str] = {}
    for line in (ucd_dir / "UnicodeData.txt").read_text(encoding="utf-8").splitlines():
        fields = line.split(";")
        if len(fields) > 1 and not fields[1].startswith("<"):
            names[int(fields[0], 16)] = fields[1]
    return names


def base36(number: int) -> str:
    """Write a non-negative integer in base 36 with lower-case digits."""
    return DIGITS[number] if number < 36 else base36(number // 36) + DIGITS[number % 36]


def wrap(items: list[str], sep: str, width: int) -> list[str]:
    """Join ``items``, each followed by ``sep``, into lines of at most ``width`` characters."""
    lines: list[str] = []
    current = ""
    for item in items:
        if current and len(current) + len(item) + len(sep) > width:
            lines.append(current)
            current = ""
        current += item + sep
    return [*lines, current] if current else lines
