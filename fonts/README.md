# Fonts

The logo is drawn, so it needs no font. The site and app use the Mac system font and load nothing.

Only the headlines in `social/svg/` (X banner and link preview) are live text, set in **Inter SemiBold**, free under the SIL Open Font License 1.1: https://rsms.me/inter/

To make copies of those two that need no font, put `Inter[wght].ttf` or `Inter-SemiBold.ttf` in this folder and run:

```bash
pip install fonttools
python3 scripts/build.py --png
```

That writes `social/outlined/` and the matching PNGs.
