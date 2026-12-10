# zerowidth 1.0.0 certification report

Reviewed revision: `1b411df05bf064723623a119124cc65c689b9390`. The release archives do not include this report.

## Final scorecard

| Item | Result | Evidence |
| --- | --- | --- |
| 1 | PASS | Twelve public names, seven callable signatures, enum members, return shapes and a persisted Finding compared with the official 0.2.0 wheel. Deliberate changes are in the changelog. |
| 2 | PASS | All twelve exports resolve from `zerowidth`; public examples import from that package. |
| 3 | PASS | 36 public doctests and five GUIDE examples. Exact wheel reviewed with ordinary Unicode text. |
| 4 | PASS | Strict mypy passed on source and tests; installed wheel includes `py.typed`. |
| 5 | PASS | Fixed validation and usage messages do not repeat rejected values or custom class names. Short output writes complete; invalid counts fail without retrying. |
| 6 | PASS | Public contracts cover offsets, Unicode names and classifications, option boundaries, preserved text, output and the installed command. |
| 7 | PASS | Fifteen exact source pins verified by hash and size. Independent Unicode data comparisons cover category membership, code point names, ordinary typography and pairing. |
| 8 | PASS | Fresh installed wheel and actual PyPI 0.2.0 upgrade passed outside the working tree. Both CLI entry routes, imports, version, dependency checks and persisted values were verified. |
| 9 | PASS | Seeded ordinary Unicode properties, scale checks, invalid arguments and UTF-8, partial output and real closed pipes on Windows and Ubuntu. |
| 10 | PASS | Eight native Windows interpreters and Ubuntu 3.14.4 ran 119 cases each. Opt-in installed cases ran separately; details follow. |
| 11 | PASS | Both exact artifacts passed strict Twine. README and GUIDE describe the Unicode scope, usage, limits and compatibility. |
| 12 | PASS | Dated 1.0.0 changelog records deliberate API, formatting, output and diagnostic behavior. |
| 13 | PASS | Version 1.0.0, Production/Stable, Python 3.10 through 3.14, MIT metadata, project links and no runtime dependencies. |
| 14 | PASS | All 24 wheel RECORD rows, 18 package blobs and 31 sdist files inspected. Both notices and typing marker included; no scratch files or copied source data. |
| 15 | PASS | Ruff format and lint, strict mypy and pytest passed independently. |
| 16 | PASS | Independent reviewer inspected exact archives, 11 test reports including opt-in runs, the two distinct mutation rounds and ordinary stream contracts. No findings remain. |
| 17 | Ready | Release branch `release/1.0.0`; merge and registry verification are recorded separately. |
| 18 | PASS | All 11 author mutations failed the named tests with a green baseline and restoration. |
| 19 | PASS | Five independent lenses converged on the reviewed revision; their evidence follows. |

## Interpreter results

| Platform and CPython | Passed | Skipped | Time |
| --- | ---: | ---: | ---: |
| Windows 3.10.19 | 119 | 0 | 13.83 s |
| Windows 3.11.9 | 119 | 0 | 11.80 s |
| Windows 3.11.11 (Blender) | 119 | 0 | 15.75 s |
| Windows 3.12.12 | 119 | 0 | 12.26 s |
| Windows 3.13.2 | 119 | 0 | 11.06 s |
| Windows 3.13.17 | 119 | 0 | 11.47 s |
| Windows 3.14.2 | 119 | 0 | 10.79 s |
| Windows 3.14.2t (free-threaded) | 119 | 0 | 13.65 s |
| Ubuntu 3.14.4 (WSL) | 119 | 0 | 8.42 s |

The opt-in installed-wheel case ran separately on Windows 3.13.17 and Ubuntu 3.14.4, passing once in each environment (10.70 s and 4.67 s). The independent same-environment upgrade ran on Windows 3.13.17.

## Distribution and upgrade

The baseline wheel from PyPI 0.2.0 had SHA-256 `5c5272465cde85d822accb22f1bb96921ab4fb4721a5e1d0b7c0e9c978c4a5c5`. The audited 1.0.0 wheel had SHA-256 `9fcfb35b3494294fc06f46f91669b4acbc6cc034e0ed38effdae2ce5f3174300`; the sdist had SHA-256 `a9e2df59e56fcd7bcf80458de7c290b4b3fbb5cf85912e3562de8235eb998f30`.

## Independent QA

| Lens | Result | Evidence |
| --- | --- | --- |
| A: API and docs | PASS | Twelve exports, seven signatures and 48 ordinary Unicode option combinations. Sixteen short-write controls on the exact wheel and six source output tests. |
| B: Correctness and references | PASS | Eight independently fetched Unicode pins, 4,194 source-derived positives, 467 controls, 12 bidi and 260 variation selectors, five names, 1,836 naturally qualified emoji and ordinary text pairing. |
| C: Robustness | PASS | Both operating systems checked 21 invalid write results and three short writes, 1,200 Unicode property sets, 12 closed pipes, healthy streams and UTF-8 diagnostics. The R8 file split keeps the same six output contracts, which passed again. |
| D: Packaging and end to end | PASS | Exact archives, separate clean venv and actual upgrade, Python 3.13.17 CLI and eight native Windows interpreter results independently verified. |
| E: Contract strength | PASS | Eleven independent mutations detected in a separate round. All 18 package files restored after each mutation; baseline and final checks passed. |

## Author mutations (item 18)

The unmodified version passed each named test. Each mutation was applied alone in a
clean clone and the same test then failed. The original source was restored after
each run. Tested on Windows CPython 3.14.2 at commit `1b411df`.

| Mutation | Test that failed |
| --- | --- |
| label uses lower-case hex | `tests/test_scan_reveal.py::test_finding_exposes_char_label_and_name_and_is_frozen` |
| label prefix is incorrect | `tests/test_scan_reveal.py::test_finding_exposes_char_label_and_name_and_is_frozen` |
| scan offsets start at one | `tests/test_zerowidth.py::test_find_counts_code_points_not_utf16_units` |
| find tuple fields are swapped | `tests/test_zerowidth.py::test_find_reports_positions_and_code_points` |
| reveal retains the original replaced position | `tests/test_scan_reveal.py::test_reveal_styles` |
| reveal defaults to names | `tests/test_scan_reveal.py::test_reveal_styles` |
| strip inserts a space for a removed formatting mark | `tests/test_zerowidth.py::test_strip_removes_invisibles` |
| CLI columns start at zero | `tests/test_cli.py::test_check_counts_lines_ended_by_cr_lf_or_lone_cr` |
| CLI decoding accepts a non-UTF-8 byte | `tests/test_cli.py::test_invalid_utf8_is_an_error` |
| CLI discards the suffix after a short write | `tests/test_cli_output.py::test_cli_completes_short_writes` |
| CLI interprets boolean as bytes written | `tests/test_cli_output.py::test_cli_rejects_an_invalid_write_count[True]` |
