# Inspecting text before changing it

Use `scan` when you need offsets. It counts Python string positions, not UTF-8 bytes.
Use `reveal` for a printable view that leaves the input string alone.

```pycon
>>> from zerowidth import reveal, scan, strip_invisible
>>> word = "co" + chr(0x00AD) + "operate"
>>> [(f.index, f.label) for f in scan(word)]
[(2, 'U+00AD')]
>>> reveal(word)
'co<U+00AD>operate'
>>> strip_invisible(word)
'cooperate'

```

A joiner or variation selector is not necessarily a mistake. Keep the original text
when reviewing typography. Select `keep_emoji=True` to preserve the components of
recognised emoji sequences; use `keep_joiners=True` for word joiners in context.


## Errors and compatibility

| Operation | Error |
| --- | --- |
| Scan, check, strip or reveal with a non-string input | `TypeError` |
| Scan or transform with a non-boolean flag, or an invalid kind collection or item type | `TypeError` |
| Scan or transform with an unknown kind name | `ValueError` |
| Reveal with neither a supported style name nor a callable | `ValueError` |
| Reveal with a callable returning something other than a string | `TypeError` |
| Construct a finding with an invalid field type | `TypeError` |
| Construct a finding with a negative index, invalid code point or unknown kind | `ValueError` |

The public names from 0.2.0 remain available. Pass actual booleans rather than
truthy values to the three scan flags. Findings now validate their fields at
construction. Existing valid calls keep the same defaults and signatures.

`unpaired_bidi` checks matching controls within each paragraph. It is not a layout
engine or a verdict that a string is safe; it does not report paired controls or all
invisible characters. Use `scan` to see which controls are present.
