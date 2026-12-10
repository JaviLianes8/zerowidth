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
