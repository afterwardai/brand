# Brand fonts

All three typefaces are free under the SIL Open Font License 1.1, so you can commit them here.

| Typeface | Get it | Files to drop in this folder |
|---|---|---|
| Plus Jakarta Sans | https://fonts.google.com/specimen/Plus+Jakarta+Sans · https://github.com/tokotype/PlusJakartaSans | `PlusJakartaSans[wght].ttf` (variable) **or** `PlusJakartaSans-Bold.ttf` + `PlusJakartaSans-ExtraBold.ttf` |
| Inter | https://rsms.me/inter/ · https://fonts.google.com/specimen/Inter | not needed by the build script, but install it for design work |
| JetBrains Mono | https://www.jetbrains.com/lp/mono/ · https://fonts.google.com/specimen/JetBrains+Mono | `JetBrainsMono[wght].ttf` (variable) **or** `JetBrainsMono-SemiBold.ttf` |

## Why this matters

Logo SVGs in `logos/svg/` set "afterward.ai" as live text, exactly like the brand kit. They display correctly only on machines that have Plus Jakarta Sans installed, or on web pages that load it.

Once the files above are in this folder, run:

```bash
pip install fonttools pillow     # once
brew install librsvg             # once, for PNG renders
python3 scripts/build.py --png
```

That creates:

- `logos/outlined/`: every lockup with the type converted to vector paths. Use these for anything sent outside the team (press kits, vendors, print, Figma imports).
- `logos/png/`: 1×, 2× and 4× PNGs of every lockup.
- `social/outlined/` and `social/png/`: the X banner and OG image as finished PNGs.
