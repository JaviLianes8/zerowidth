# zerowidth 1.0.0 certification report

The 1.0.0 certification bar applied to zerowidth. Nothing has been published on PyPI
(`https://pypi.org/pypi/zerowidth/json` answered 404 on 2026-10-18) and the repository has
no tags or releases, so 1.0.0 is the first published release. The changes are described
against 0.2.0, the last version in the CHANGELOG (`main` at 40da1c1).

Progress:
- [x] Branch `release/1.0.0` created from `main` (40da1c1, 0.2.0)
- [x] Baseline gates on 0.2.0
- [ ] Ground truth: Unicode data, standards and reference implementations fetched (item 7)
- [ ] API review and 1.0.0 changes (item 1)
- [ ] Errors, typing, docstrings and doctests (items 2 to 5)
- [ ] Contract, fuzz and hostile input tests (items 6, 9)
- [ ] Docs: README, GUIDE, CHANGELOG (items 11, 12)
- [ ] Packaging, e2e from the built wheel, every Python (items 8, 10, 13, 14)
- [ ] Author mutation round (item 18)
- [ ] Gates (item 15)
- [ ] PR and trace guard
- [ ] Independent reviewer (item 16) and five QA lenses (item 19)

## Baseline on 0.2.0 (before any change)

`ruff format --check .`, `ruff check .`, `mypy --strict src tests` and `mypy --strict src`
exit 0. There were no doctests, no fuzz or property tests, no GUIDE, and the installed-wheel
test was opt-in (`-m e2e`).

Defects found by reading and then reproducing on 0.2.0:

- `keep_joiners=True` was quadratic on a run of viramas that no letter precedes: one ZWJ
  after 2,000 viramas took 0.15 s, four times the time for 1,000.
- `unpaired_bidi` was quadratic on embeddings followed by PDIs (each PDI searched the whole
  stack): 4,000 LRE then 4,000 PDI took 0.74 s, 0.19 s for half as many.
- Error messages quoted the whole input: an unknown kind or style of 100,000 characters
  gave a message of about 100,000 characters.
- The command crashed with a traceback when its reader closed the pipe early
  (`zerowidth strip big.txt | head`): `BrokenPipeError`, and on Windows
  `OSError: [Errno 22]` followed by "Exception ignored on flushing sys.stdout".
- A `reveal` style callable returning a non-string raised the join's own `TypeError`; a
  style that is neither a name nor a callable raised `ValueError`, not `TypeError`.
- `broad`, `keep_emoji` and `keep_joiners` accepted any value and used its truth value, so
  `broad="no"` meant broad mode.
- `Finding(-1, 0x110000, "nope")` was accepted, and its `name` then raised
  `ValueError: chr() arg not in range(0x110000)`.
- Public objects reported private modules (`zerowidth._finding.Finding`), so a pickled
  `Finding` depended on a private module name.
