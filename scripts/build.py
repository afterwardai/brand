#!/usr/bin/env python3
"""
Afterward AI — brand asset builder.

Regenerates every logo, icon, social graphic and design-token file in this
folder from the master geometry and palette defined below. Edit values here,
never in the generated files.

    python3 scripts/build.py              # SVGs + tokens (no dependencies)
    python3 scripts/build.py --png        # also PNG renders + favicon.ico

Optional extras (each is skipped with a note if missing):
  * fontTools  (pip install fonttools)  -> outlined, font-independent SVGs in
    logos/outlined/ and social/outlined/, once the brand fonts are in fonts/
  * rsvg-convert (brew install librsvg) -> PNG renders
  * Pillow     (pip install pillow)     -> icons/favicon.ico
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# 1. Palette & type
# ---------------------------------------------------------------------------
COLORS = {
    # name: (hex, role)
    "obsidian":  ("#09090B", "Primary dark canvas & ink"),
    "charcoal":  ("#18181B", "Elevated dark surfaces"),
    "alabaster": ("#FAFAFA", "Primary light canvas"),
    "indigo":    ("#4F46E5", "Primary brand accent (Electric Indigo)"),
    "cyan":      ("#06B6D4", "Catalyst node & telemetry (Signal Cyan)"),
    "violet":    ("#7C3AED", "Gradient transition midpoint (Violet Pulse)"),
    "ash":       ("#71717A", "Secondary UI & metadata (Muted Ash)"),
}
DISPLAY_NAMES = {
    "obsidian": "Obsidian", "charcoal": "Slate Charcoal", "alabaster": "Alabaster",
    "indigo": "Electric Indigo", "cyan": "Signal Cyan", "violet": "Violet Pulse",
    "ash": "Muted Ash",
}
# Supporting values that appear in the kit but are not core palette colours.
SUPPORT = {
    "white": "#FFFFFF",
    "indigo-700": "#4338CA",   # iOS icon gradient end
    "zinc-800": "#27272A",     # dark borders / construction lines
    "zinc-200": "#E4E4E7",     # light borders
    "cyan-200": "#A5F3FC",     # sub-line on Indigo surface
}
O, CH, AL = COLORS["obsidian"][0], COLORS["charcoal"][0], COLORS["alabaster"][0]
IN, CY, VI, ASH = COLORS["indigo"][0], COLORS["cyan"][0], COLORS["violet"][0], COLORS["ash"][0]

FONTS = {
    "display": {"family": "Plus Jakarta Sans", "weights": [600, 700, 800],
                "stack": "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
                "file_prefix": os.environ.get("AFTERWARD_DISPLAY_PREFIX", "PlusJakartaSans")},
    "sans":    {"family": "Inter", "weights": [400, 500, 600, 700],
                "stack": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
                "file_prefix": "Inter"},
    "mono":    {"family": "JetBrains Mono", "weights": [400, 500, 600],
                "stack": "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace",
                "file_prefix": os.environ.get("AFTERWARD_MONO_PREFIX", "JetBrainsMono")},
}

# ---------------------------------------------------------------------------
# 2. Master monogram geometry (64-unit grid)
# ---------------------------------------------------------------------------
ECHO_64 = "M12 50L27 14H34L19 50H12Z"
RIBBON_64 = "M23 50L38 14H46L56 50H47.5L41.5 26.5L31.5 50H23Z"
NODE_64 = (43.5, 43.5, 4.0)


def mark64(echo, echo_op, ribbon, node, node_r=4.0, defs=""):
    """The monogram as a 64x64 <svg> fragment (no outer size)."""
    cx, cy, _ = NODE_64
    return (f'{defs}<path d="{ECHO_64}" fill="{echo}" fill-opacity="{echo_op}"/>'
            f'<path d="{RIBBON_64}" fill="{ribbon}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{node_r}" fill="{node}"/>')


# ---------------------------------------------------------------------------
# 3. Optional text outlining (fontTools)
# ---------------------------------------------------------------------------
class Outliner:
    """Turns a run of text into SVG path data using a local font file."""

    def __init__(self, path: Path, wght: int):
        from fontTools.ttLib import TTFont
        f = TTFont(str(path))
        if "fvar" in f:
            from fontTools.varLib.instancer import instantiateVariableFont
            f = instantiateVariableFont(f, {"wght": wght})
        self.font = f
        self.gs = f.getGlyphSet()
        self.cmap = f.getBestCmap()
        self.upm = f["head"].unitsPerEm
        self.hmtx = f["hmtx"]
        self.pairsubs = self._kern_subtables()

    def _kern_subtables(self):
        if "GPOS" not in self.font:
            return []
        gpos = self.font["GPOS"].table
        idx = set()
        for fr in gpos.FeatureList.FeatureRecord:
            if fr.FeatureTag == "kern":
                idx.update(fr.Feature.LookupListIndex)
        subs = []
        for i in sorted(idx):
            lk = gpos.LookupList.Lookup[i]
            for st in lk.SubTable:
                if lk.LookupType == 9:
                    st = st.ExtSubTable
                if getattr(st, "LookupType", lk.LookupType) == 2:
                    subs.append(st)
        return subs

    def _kern(self, g1, g2):
        for st in self.pairsubs:
            cov = st.Coverage.glyphs
            if g1 not in cov:
                continue
            if st.Format == 1:
                for r in st.PairSet[cov.index(g1)].PairValueRecord:
                    if r.SecondGlyph == g2:
                        return getattr(r.Value1, "XAdvance", 0) or 0 if r.Value1 else 0
            elif st.Format == 2:
                k1 = st.ClassDef1.classDefs.get(g1, 0)
                k2 = st.ClassDef2.classDefs.get(g2, 0)
                v = st.Class1Record[k1].Class2Record[k2].Value1
                return (getattr(v, "XAdvance", 0) or 0) if v else 0
        return 0

    def glyphs(self, text):
        return [self.cmap.get(ord(ch), ".notdef") for ch in text]

    def advance(self, text, size, ls):
        names = self.glyphs(text)
        s = size / self.upm
        w = 0.0
        for i, g in enumerate(names):
            w += self.hmtx[g][0] * s
            if i + 1 < len(names):
                w += self._kern(g, names[i + 1]) * s + ls
        return w

    def path(self, text, x, y, size, ls):
        from fontTools.pens.svgPathPen import SVGPathPen
        from fontTools.pens.transformPen import TransformPen
        names = self.glyphs(text)
        s = size / self.upm
        out, pen_x = [], x
        for i, g in enumerate(names):
            sp = SVGPathPen(self.gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
            self.gs[g].draw(TransformPen(sp, (s, 0, 0, -s, pen_x, y)))
            out.append(sp.getCommands())
            pen_x += self.hmtx[g][0] * s
            if i + 1 < len(names):
                pen_x += self._kern(g, names[i + 1]) * s + ls
        return " ".join(c for c in out if c)


class Type:
    """Renders text either as live <text> or, if fonts are available, outlined paths."""

    def __init__(self, font_dirs, outline: bool):
        self.font_dirs = font_dirs
        self.outline = outline
        self.cache = {}
        self.missing = set()

    def _find(self, key, wght):
        prefix = FONTS[key]["file_prefix"]
        names = {600: "SemiBold", 700: "Bold", 800: "ExtraBold", 500: "Medium", 400: "Regular"}
        cands = []
        for d in self.font_dirs:
            for ext in ("ttf", "otf"):
                cands += glob.glob(str(Path(d) / f"**/{prefix}*.{ext}"), recursive=True)
        cands = [c for c in cands if "italic" not in c.lower()]
        var = [c for c in cands if "[" in c or "variable" in c.lower() or "VF" in c]
        if var:
            return Path(var[0])
        exact = [c for c in cands if Path(c).stem.endswith("-" + names.get(wght, ""))]
        return Path(exact[0]) if exact else None

    def get(self, key, wght):
        if (key, wght) in self.cache:
            return self.cache[(key, wght)]
        o = None
        if self.outline:
            p = self._find(key, wght)
            if p:
                try:
                    o = Outliner(p, wght)
                except Exception as e:  # pragma: no cover
                    print(f"  ! could not load {p}: {e}")
            if o is None:
                self.missing.add(f"{FONTS[key]['family']} {wght}")
        self.cache[(key, wght)] = o
        return o

    def text(self, x, y, runs, key, wght, size, ls=0.0, anchor="start"):
        """runs: list of (string, fill). Returns SVG markup."""
        ol = self.get(key, wght)
        if ol is None:
            first, *rest = runs
            spans = "".join(f'<tspan fill="{f}">{esc(t)}</tspan>' for t, f in rest)
            a = f' text-anchor="{anchor}"' if anchor != "start" else ""
            return (f'<text x="{x}" y="{y}"{a} font-family="{esc(FONTS[key]["stack"])}" '
                    f'font-weight="{wght}" font-size="{size}" letter-spacing="{ls}" '
                    f'fill="{first[1]}">{esc(first[0])}{spans}</text>')
        full = "".join(t for t, _ in runs)
        width = ol.advance(full, size, ls)
        start = x - width / 2 if anchor == "middle" else (x - width if anchor == "end" else x)
        out, cur = [], start
        for i, (t, f) in enumerate(runs):
            out.append(f'<path fill="{f}" d="{ol.path(t, cur, y, size, ls)}"/>')
            # advance including the kerning/tracking into the next run
            cur += ol.advance(t, size, ls) + ls
            if i + 1 < len(runs):
                nxt = runs[i + 1][0]
                g1, g2 = ol.glyphs(t[-1])[0], ol.glyphs(nxt[0])[0]
                cur += ol._kern(g1, g2) * size / ol.upm
        return "".join(out)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


# ---------------------------------------------------------------------------
# 4. Logo lockups (geometry identical to the v2.4 brand kit)
# ---------------------------------------------------------------------------
SURFACES = ("light", "dark", "indigo")
SURFACE_BG = {"light": AL, "dark": O, "indigo": IN}


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'fill="none" role="img" aria-label="{esc(title)}">\n<title>{esc(title)}</title>\n{body}\n</svg>\n')


def primary_horizontal(T, s):
    light, indigo = s == "light", s == "indigo"
    text = O if light else AL
    domain = CY if indigo else (IN if light else CY)
    echo = AL if indigo else CY
    echo_op = "0.35" if indigo else ("0.32" if light else "0.42")
    ribbon = "url(#aw-ph-grad)" if light else AL
    body = (f'<defs><linearGradient id="aw-ph-grad" x1="16" y1="14" x2="64" y2="66" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0%" stop-color="{IN}"/><stop offset="100%" stop-color="{VI}"/></linearGradient></defs>\n'
            f'<path d="M16 66L33 14H41.5L24.5 66H16Z" fill="{echo}" fill-opacity="{echo_op}"/>\n'
            f'<path d="M29 66L46 14H55.5L68 66H58L51 37L39 66H29Z" fill="{ribbon}"/>\n'
            f'<circle cx="53.5" cy="57.5" r="4.8" fill="{CY}"/>\n'
            + T.text(84, 51, [("afterward", text), (".ai", domain)], "display", 800, 34, -1.1))
    return svg(360, 80, body, "Afterward AI")


def stacked_emblem(T, s):
    light, indigo = s == "light", s == "indigo"
    text = O if light else AL
    sub = SUPPORT["cyan-200"] if indigo else (IN if light else CY)
    echo = AL if indigo else CY
    echo_op = "0.35" if indigo else ("0.32" if light else "0.45")
    ribbon = "url(#aw-st-grad)" if light else AL
    body = (f'<defs><linearGradient id="aw-st-grad" x1="84" y1="18" x2="156" y2="86" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0%" stop-color="{IN}"/><stop offset="100%" stop-color="{CY}"/></linearGradient></defs>\n'
            f'<path d="M84 86L106 18H117L95 86H84Z" fill="{echo}" fill-opacity="{echo_op}"/>\n'
            f'<path d="M101 86L123 18H135.5L152 86H139L129.5 48L114 86H101Z" fill="{ribbon}"/>\n'
            f'<circle cx="133" cy="75" r="6" fill="{CY}"/>\n'
            + T.text(120, 122, [("afterward", text)], "display", 800, 28, -0.8, "middle") + "\n"
            + T.text(120, 142, [("INTELLIGENCE", sub)], "mono", 600, 11, 3.5, "middle"))
    return svg(240, 160, body, "Afterward AI — Intelligence")


def monogram(T, s):
    light, indigo = s == "light", s == "indigo"
    echo = AL if indigo else CY
    echo_op = "0.38" if indigo else ("0.35" if light else "0.45")
    ribbon = "url(#aw-mono-grad)" if light else AL
    body = (f'<defs><linearGradient id="aw-mono-grad" x1="22" y1="20" x2="98" y2="100" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0%" stop-color="{IN}"/><stop offset="55%" stop-color="{VI}"/>'
            f'<stop offset="100%" stop-color="{CY}"/></linearGradient></defs>\n'
            f'<path d="M22 100L48 20H61L35 100H22Z" fill="{echo}" fill-opacity="{echo_op}"/>\n'
            f'<path d="M42 100L68 20H82.5L102 100H86.5L75.5 55L57 100H42Z" fill="{ribbon}"/>\n'
            f'<circle cx="79.5" cy="87" r="7.5" fill="{CY}"/>')
    return svg(120, 120, body, "Afterward AI monogram")


def wordmark(T, s):
    light, indigo = s == "light", s == "indigo"
    text = O if light else AL
    accent = CY if indigo else (IN if light else CY)
    body = (T.text(150, 47, [("afterward", text), (".ai", accent)], "display", 800, 38, -1.3, "middle") + "\n"
            f'<rect x="218" y="55" width="38" height="3.5" rx="1.75" fill="{CY}"/>')
    return svg(300, 72, body, "Afterward AI")


LOCKUPS = {
    "primary-horizontal": (primary_horizontal, 360, 80),
    "stacked-emblem": (stacked_emblem, 240, 160),
    "monogram": (monogram, 120, 120),
    "wordmark": (wordmark, 300, 72),
}


def master_sheet(T):
    def inner(name, s):
        return LOCKUPS[name][0](T, s).split("\n", 2)[2].rsplit("</svg>", 1)[0]
    parts = []
    for row, s in enumerate(SURFACES):
        y0 = row * 220
        parts.append(f'<rect y="{y0}" width="1160" height="220" fill="{SURFACE_BG[s]}"/>')
        x = 40
        for name in ("primary-horizontal", "stacked-emblem", "monogram", "wordmark"):
            _, w, h = LOCKUPS[name]
            body = inner(name, s).replace('id="aw-', f'id="aw-{s}-').replace("url(#aw-", f"url(#aw-{s}-")
            parts.append(f'<svg x="{x}" y="{y0 + (220 - h) / 2}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>')
            x += w + 30
    return svg(1160, 660, "\n".join(parts), "Afterward AI master logo sheet")


def construction(T):
    """FIG 01 — Echo Vector geometry, from the kit's hero card."""
    body = (f'<defs><linearGradient id="aw-fig-grad" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="{IN}"/><stop offset="55%" stop-color="{VI}"/>'
            f'<stop offset="100%" stop-color="{CY}"/></linearGradient></defs>\n'
            f'<rect width="360" height="180" rx="12" fill="{CH}"/>\n'
            f'<line x1="20" y1="30" x2="340" y2="30" stroke="#27272A" stroke-dasharray="4 4"/>\n'
            f'<line x1="20" y1="150" x2="340" y2="150" stroke="#27272A" stroke-dasharray="4 4"/>\n'
            f'<line x1="95" y1="15" x2="45" y2="165" stroke="{IN}" stroke-opacity="0.35" stroke-dasharray="3 3"/>\n'
            f'<line x1="132" y1="15" x2="82" y2="165" stroke="{CY}" stroke-opacity="0.35" stroke-dasharray="3 3"/>\n'
            f'<path d="M52 150L102 30H123L73 150H52Z" fill="{CY}" fill-opacity="0.32"/>\n'
            f'<path d="M86 150L136 30H162L196 150H169L149 74L115 150H86Z" fill="url(#aw-fig-grad)"/>\n'
            f'<circle cx="155" cy="129" r="12" fill="{CY}"/>\n'
            + T.text(212, 102, [("afterward", AL)], "display", 800, 28, -0.8) + "\n"
            + T.text(213, 130, [("INTELLIGENCE", CY)], "mono", 600, 14, 2))
    return svg(360, 180, body, "Afterward AI construction figure")


# ---------------------------------------------------------------------------
# 5. App icons & favicons (pure geometry — no fonts needed)
# ---------------------------------------------------------------------------
def nested_mark(x, y, size, inner):
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 64 64">{inner}</svg>'


def icon_macos_dark(rounded=True):
    S, r = 1024, 1024 * 22 / 80 if rounded else 0
    m = S * 44 / 80
    g = ('<linearGradient id="aw-mac-mark" x1="0%" y1="0%" x2="100%" y2="100%">'
         f'<stop offset="0%" stop-color="{IN}"/><stop offset="100%" stop-color="{CY}"/></linearGradient>')
    body = (f'<defs><linearGradient id="aw-mac-rim" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="#27272A"/><stop offset="100%" stop-color="{O}"/></linearGradient>'
            f'<filter id="aw-mac-blur" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="80"/></filter>'
            f'<clipPath id="aw-mac-clip"><rect x="13" y="13" width="{S-26}" height="{S-26}" rx="{max(r-13,0)}"/></clipPath></defs>\n'
            f'<rect width="{S}" height="{S}" rx="{r}" fill="url(#aw-mac-rim)"/>\n'
            f'<rect x="13" y="13" width="{S-26}" height="{S-26}" rx="{max(r-13,0)}" fill="{O}"/>\n'
            f'<g clip-path="url(#aw-mac-clip)"><circle cx="{S-softpos(S)}" cy="{softpos(S)}" r="{S*0.2}" fill="{IN}" fill-opacity="0.3" filter="url(#aw-mac-blur)"/></g>\n'
            + nested_mark((S - m) / 2, (S - m) / 2, m, mark64(CY, "0.45", "url(#aw-mac-mark)", AL, defs=f"<defs>{g}</defs>")))
    return svg(S, S, body, "Afterward AI app icon — dark")


def softpos(S):
    return S * 0.12


def icon_ios_primary(rounded=True):
    S, r = 1024, 1024 * 22 / 80 if rounded else 0
    m = S * 44 / 80
    body = (f'<defs><linearGradient id="aw-ios-bg" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0%" stop-color="{IN}"/><stop offset="50%" stop-color="{VI}"/>'
            f'<stop offset="100%" stop-color="{SUPPORT["indigo-700"]}"/></linearGradient></defs>\n'
            f'<rect width="{S}" height="{S}" rx="{r}" fill="url(#aw-ios-bg)"/>\n'
            + nested_mark((S - m) / 2, (S - m) / 2, m, mark64(AL, "0.38", AL, CY)))
    return svg(S, S, body, "Afterward AI app icon — primary")


def icon_light_tile(rounded=True):
    S, r = 1024, 1024 * 22 / 80 if rounded else 0
    m = S * 44 / 80
    border = (f'<rect x="6" y="6" width="{S-12}" height="{S-12}" rx="{max(r-6,0)}" fill="#FFFFFF" '
              f'stroke="{SUPPORT["zinc-200"]}" stroke-width="12"/>') if rounded else f'<rect width="{S}" height="{S}" fill="#FFFFFF"/>'
    body = border + "\n" + nested_mark((S - m) / 2, (S - m) / 2, m, mark64(IN, "0.3", O, CY))
    return svg(S, S, body, "Afterward AI app icon — light")


def favicon_svg():
    # Optical adjustments for 16-32px: brighter echo (0.5) and larger node (r 4.5).
    body = (f'<rect width="64" height="64" rx="14" fill="{O}"/>\n'
            + nested_mark(4, 4, 56, mark64(CY, "0.5", AL, CY, node_r=4.5)))
    return svg(64, 64, body, "Afterward AI")


def favicon_adaptive_svg():
    """Transparent favicon that follows the browser's colour scheme."""
    body = (f'<style>.r{{fill:{O}}}.e{{fill:{IN};fill-opacity:.35}}'
            f'@media (prefers-color-scheme: dark){{.r{{fill:{AL}}}.e{{fill:{CY};fill-opacity:.5}}}}</style>\n'
            f'<path class="e" d="{ECHO_64}"/>\n<path class="r" d="{RIBBON_64}"/>\n'
            f'<circle cx="43.5" cy="43.5" r="4.5" fill="{CY}"/>')
    return svg(64, 64, body, "Afterward AI")


def avatar_svg():
    S, m = 400, 400 * 36 / 64
    body = (f'<rect width="{S}" height="{S}" fill="{O}"/>\n'
            + nested_mark((S - m) / 2, (S - m) / 2 + 4, m, mark64(CY, "0.45", AL, CY)))
    return svg(S, S, body, "Afterward AI")


def safari_pinned_svg():
    body = (f'<path d="{ECHO_64}" fill="#000" fill-opacity="0.45"/>'
            f'<path d="{RIBBON_64}" fill="#000"/><circle cx="43.5" cy="43.5" r="4.5" fill="#000"/>')
    return svg(64, 64, body, "Afterward AI")


# ---------------------------------------------------------------------------
# 6. Social graphics (contain type)
# ---------------------------------------------------------------------------
def glows(w, h, prefix):
    return (f'<defs><radialGradient id="{prefix}-tr" cx="{w}" cy="0" r="{max(w,h)*0.55}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0%" stop-color="{IN}" stop-opacity="0.6"/><stop offset="100%" stop-color="{IN}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="{prefix}-bl" cx="0" cy="{h}" r="{max(w,h)*0.5}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0%" stop-color="{CY}" stop-opacity="0.35"/><stop offset="100%" stop-color="{CY}" stop-opacity="0"/></radialGradient></defs>\n'
            f'<rect width="{w}" height="{h}" fill="{O}"/>\n'
            f'<rect width="{w}" height="{h}" fill="url(#{prefix}-tr)"/>\n'
            f'<rect width="{w}" height="{h}" fill="url(#{prefix}-bl)"/>\n')


def social_banner(T):
    W, H = 1500, 500
    body = (glows(W, H, "aw-bn")
            + T.text(120, 222, [("POST-MEETING INTELLIGENCE", CY)], "mono", 600, 20, 4) + "\n"
            + T.text(120, 288, [("Turn every interaction into action.", "#FFFFFF")], "display", 700, 52, -1.2) + "\n"
            + f'<g opacity="0.2">{nested_mark(1150, 110, 280, mark64(CY, "1", AL, CY))}</g>')
    return svg(W, H, body, "Afterward AI — Turn every interaction into action.")


def og_image(T):
    W, H = 1200, 630
    grad = (f'<defs><linearGradient id="aw-og-next" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0%" stop-color="{IN}"/><stop offset="50%" stop-color="{VI}"/>'
            f'<stop offset="100%" stop-color="{CY}"/></linearGradient></defs>\n')
    lock = primary_horizontal(T, "dark").split("\n", 2)[2].rsplit("</svg>", 1)[0].replace("aw-ph-grad", "aw-og-ph")
    body = (glows(W, H, "aw-og") + grad
            + f'<svg x="80" y="70" width="360" height="80" viewBox="0 0 360 80">{lock}</svg>\n'
            + T.text(96, 300, [("Temporal Intelligence for", "#FFFFFF")], "display", 800, 72, -2) + "\n"
            + T.text(96, 386, [("what comes ", "#FFFFFF"), ("next.", "url(#aw-og-next)")], "display", 800, 72, -2) + "\n"
            + T.text(98, 520, [("POST-MEETING INTELLIGENCE  ·  AFTERWARD.AI", CY)], "mono", 600, 20, 3))
    return svg(W, H, body, "Afterward AI — Temporal Intelligence for what comes next.")


# ---------------------------------------------------------------------------
# 7. Design tokens
# ---------------------------------------------------------------------------
def _lum(hex_):
    r, g, b = (int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return round((la + 0.05) / (lb + 0.05), 2)


GRADIENTS = {
    "spectrum": f"linear-gradient(90deg, {IN} 0%, {VI} 55%, {CY} 100%)",
    "ribbon": f"linear-gradient(135deg, {IN} 0%, {VI} 100%)",
    "signal": f"linear-gradient(135deg, {IN} 0%, {CY} 100%)",
    "ios-icon": f"linear-gradient(135deg, {IN} 0%, {VI} 50%, {SUPPORT['indigo-700']} 100%)",
}
RADII = {"sm": "6px", "md": "8px", "lg": "12px", "xl": "16px", "icon": "22.5%", "pill": "9999px"}


def write_tokens():
    d = ROOT / "tokens"
    d.mkdir(exist_ok=True)
    # CSS
    lines = ["/* Afterward AI design tokens — generated by scripts/build.py. Do not edit by hand. */", ":root {"]
    for k, (hx, role) in COLORS.items():
        r, g, b = (int(hx[i:i + 2], 16) for i in (1, 3, 5))
        lines.append(f"  --color-{k}: {hx}; /* {DISPLAY_NAMES[k]} — {role} */")
        lines.append(f"  --color-{k}-rgb: {r} {g} {b};")
    lines.append("")
    for k, v in GRADIENTS.items():
        lines.append(f"  --gradient-{k}: {v};")
    lines.append("")
    for k, v in FONTS.items():
        lines.append(f"  --font-{k}: {v['stack']};")
    lines += ["  --tracking-display: -0.025em;", "  --tracking-mono-caps: 0.12em;", ""]
    for k, v in RADII.items():
        lines.append(f"  --radius-{k}: {v};")
    lines += ["",
              "  /* Semantic aliases (light theme) */",
              "  --surface-canvas: var(--color-alabaster);",
              "  --surface-raised: #FFFFFF;",
              "  --text-primary: var(--color-obsidian);",
              "  --text-secondary: var(--color-ash);",
              "  --accent: var(--color-indigo);",
              "  --signal: var(--color-cyan);",
              "  --border: #E4E4E7;",
              "}", "",
              "[data-theme=\"dark\"], .theme-dark {",
              "  --surface-canvas: var(--color-obsidian);",
              "  --surface-raised: var(--color-charcoal);",
              "  --text-primary: var(--color-alabaster);",
              "  --text-secondary: #A1A1AA;",
              "  --accent: #818CF8; /* indigo-400: Electric Indigo fails AA as text on Obsidian */",
              "  --signal: var(--color-cyan);",
              "  --border: #27272A;",
              "}", ""]
    (d / "tokens.css").write_text("\n".join(lines))

    # SCSS
    scss = ["// Afterward AI design tokens — generated by scripts/build.py"]
    scss += [f"$color-{k}: {hx};" for k, (hx, _) in COLORS.items()]
    scss += [f"$gradient-{k}: {v};" for k, v in GRADIENTS.items()]
    scss += [f"$font-{k}: {v['stack']};" for k, v in FONTS.items()]
    scss += [f"$radius-{k}: {v};" for k, v in RADII.items()]
    (d / "tokens.scss").write_text("\n".join(scss) + "\n")

    # DTCG JSON
    tok = {"$description": "Afterward AI design tokens (W3C DTCG format). Generated by scripts/build.py.",
           "color": {k: {"$type": "color", "$value": hx, "$description": f"{DISPLAY_NAMES[k]} — {role}",
                         "$extensions": {"ai.afterward.contrast": {"onAlabaster": contrast(hx, AL),
                                                                   "onObsidian": contrast(hx, O),
                                                                   "onWhite": contrast(hx, "#FFFFFF")}}}
                     for k, (hx, role) in COLORS.items()},
           "gradient": {k: {"$type": "gradient", "$value": v} for k, v in GRADIENTS.items()},
           "font": {"family": {k: {"$type": "fontFamily", "$value": [v["family"]] + [s.strip().strip("'") for s in v["stack"].split(",")[1:]]}
                               for k, v in FONTS.items()},
                    "weight": {k: {"$type": "fontWeight", "$value": v["weights"]} for k, v in FONTS.items()}},
           "radius": {k: {"$type": "dimension", "$value": v} for k, v in RADII.items()}}
    (d / "tokens.json").write_text(json.dumps(tok, indent=2) + "\n")

    # Tailwind preset (matches the kit's tailwind.config)
    tw = f"""/** Afterward AI Tailwind preset — generated by scripts/build.py.
 * Usage: module.exports = {{ presets: [require('./brand/tokens/tailwind.preset.js')], ... }}
 * Colour names match the v2.4 brand kit (bg-obsidian, text-indigoBrand, ...). */
module.exports = {{
  theme: {{
    extend: {{
      fontFamily: {{
        display: ['"Plus Jakarta Sans"', 'sans-serif'],
        sans: ['"Inter"', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      }},
      colors: {{
        obsidian: '{O}',
        charcoal: '{CH}',
        alabaster: '{AL}',
        indigoBrand: '{IN}',
        cyanSignal: '{CY}',
        violetPulse: '{VI}',
        mutedAsh: '{ASH}',
      }},
      backgroundImage: {{
        'aw-spectrum': '{GRADIENTS["spectrum"]}',
        'aw-ribbon': '{GRADIENTS["ribbon"]}',
        'aw-signal': '{GRADIENTS["signal"]}',
      }},
    }},
  }},
}};
"""
    (d / "tailwind.preset.js").write_text(tw)

    # Swift (SwiftUI)
    def sw(hx):
        r, g, b = (int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5))
        return f"Color(red: {r:.3f}, green: {g:.3f}, blue: {b:.3f})"
    swift = ["// Afterward AI brand colours — generated by scripts/build.py", "import SwiftUI", "",
             "public enum AfterwardBrand {"]
    for k, (hx, role) in COLORS.items():
        swift.append(f"    /// {DISPLAY_NAMES[k]} {hx} — {role}")
        swift.append(f"    public static let {k} = {sw(hx)}")
    swift += ["",
              "    /// Indigo → Violet → Cyan, as used on the hero headline and monogram.",
              "    public static let spectrum = LinearGradient(colors: [indigo, violet, cyan], startPoint: .leading, endPoint: .trailing)",
              "}", ""]
    (d / "AfterwardBrand.swift").write_text("\n".join(swift))


# ---------------------------------------------------------------------------
# 8. Build
# ---------------------------------------------------------------------------
def find_renderer():
    if shutil.which("rsvg-convert"):
        return lambda src, dst, w, h=None: subprocess.run(
            ["rsvg-convert", "-w", str(w)] + (["-h", str(h)] if h else []) + ["-o", str(dst), str(src)], check=True)
    try:
        import cairosvg  # noqa
        return lambda src, dst, w, h=None: cairosvg.svg2png(url=str(src), write_to=str(dst), output_width=w, output_height=h)
    except ImportError:
        return None


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--png", action="store_true", help="render PNGs and favicon.ico")
    ap.add_argument("--font-dir", action="append", default=[], help="extra directory to search for brand fonts")
    a = ap.parse_args()

    live = Type([], outline=False)
    try:
        import fontTools  # noqa
        have_ft = True
    except ImportError:
        have_ft = False
    outl = Type([ROOT / "fonts", *a.font_dir], outline=True) if have_ft else None

    # Live-text SVGs (editable; need the fonts installed to display correctly)
    for name, (fn, _, _) in LOCKUPS.items():
        for s in SURFACES:
            write(ROOT / "logos/svg" / f"afterward-ai-{name}-{s}.svg", fn(live, s))
    write(ROOT / "logos/svg/afterward-ai-master-sheet.svg", master_sheet(live))
    write(ROOT / "logos/svg/afterward-ai-construction.svg", construction(live))
    write(ROOT / "social/svg/afterward-ai-x-banner-1500x500.svg", social_banner(live))
    write(ROOT / "social/svg/afterward-ai-og-image-1200x630.svg", og_image(live))

    # Pure-geometry assets
    write(ROOT / "icons/svg/app-icon-macos-dark.svg", icon_macos_dark())
    write(ROOT / "icons/svg/app-icon-ios-primary.svg", icon_ios_primary())
    write(ROOT / "icons/svg/app-icon-light-tile.svg", icon_light_tile())
    write(ROOT / "icons/svg/app-icon-ios-primary-fullbleed.svg", icon_ios_primary(rounded=False))
    write(ROOT / "icons/svg/favicon.svg", favicon_svg())
    write(ROOT / "icons/svg/favicon-adaptive.svg", favicon_adaptive_svg())
    write(ROOT / "icons/svg/safari-pinned-tab.svg", safari_pinned_svg())
    write(ROOT / "social/svg/afterward-ai-avatar-400.svg", avatar_svg())
    write(ROOT / "icons/site.webmanifest", json.dumps({
        "name": "Afterward AI", "short_name": "Afterward",
        "icons": [{"src": "png/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "png/icon-512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "png/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
        "theme_color": O, "background_color": O, "display": "standalone"}, indent=2) + "\n")
    write_tokens()
    print("✓ SVG logos, icons, social graphics and tokens written")

    # Outlined SVGs
    outlined_ok = False
    if outl is None:
        print("· fontTools not installed — skipped outlined SVGs (pip install fonttools)")
    else:
        for key, w in (("display", 700), ("display", 800), ("mono", 600)):
            outl.get(key, w)
    if outl is not None and outl.missing:
        print("· Fonts not found in fonts/: " + ", ".join(sorted(outl.missing))
              + " — skipped outlined SVGs and lockup PNGs. See fonts/README.md.")
    elif outl is not None:
        for name, (fn, _, _) in LOCKUPS.items():
            for s in SURFACES:
                write(ROOT / "logos/outlined" / f"afterward-ai-{name}-{s}.svg", fn(outl, s))
        write(ROOT / "logos/outlined/afterward-ai-master-sheet.svg", master_sheet(outl))
        write(ROOT / "logos/outlined/afterward-ai-construction.svg", construction(outl))
        write(ROOT / "social/outlined/afterward-ai-x-banner-1500x500.svg", social_banner(outl))
        write(ROOT / "social/outlined/afterward-ai-og-image-1200x630.svg", og_image(outl))
        outlined_ok = True
        print("✓ Outlined (font-independent) SVGs written")

    if not a.png:
        return
    render = find_renderer()
    if render is None:
        print("· No SVG renderer (brew install librsvg) — skipped PNGs")
        return
    png = ROOT / "icons/png"
    png.mkdir(parents=True, exist_ok=True)
    ico = ROOT / "icons/svg"
    for n, w in [("favicon-16", 16), ("favicon-32", 32), ("favicon-48", 48)]:
        render(ico / "favicon.svg", png / f"{n}.png", w)
    render(ico / "app-icon-ios-primary-fullbleed.svg", png / "apple-touch-icon.png", 180)
    render(ico / "favicon.svg", png / "icon-192.png", 192)
    render(ico / "favicon.svg", png / "icon-512.png", 512)
    # Maskable: mark inside the 80% safe zone on a full-bleed obsidian square
    mask = ROOT / "icons/svg/_maskable.svg"
    mask.write_text(svg(512, 512, f'<rect width="512" height="512" fill="{O}"/>'
                        + nested_mark(128, 128, 256, mark64(CY, "0.45", AL, CY)), "Afterward AI"))
    render(mask, png / "icon-maskable-512.png", 512)
    mask.unlink()
    for n in ("app-icon-macos-dark", "app-icon-ios-primary", "app-icon-light-tile", "app-icon-ios-primary-fullbleed"):
        render(ico / f"{n}.svg", png / f"{n}-1024.png", 1024)
    (ROOT / "social/png").mkdir(exist_ok=True)
    render(ROOT / "social/svg/afterward-ai-avatar-400.svg", ROOT / "social/png/afterward-ai-avatar-400.png", 400)
    try:
        from PIL import Image
        imgs = [Image.open(png / f"favicon-{s}.png") for s in (16, 32, 48)]
        imgs[2].save(ROOT / "icons/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)], append_images=imgs[:2])
        print("✓ favicon.ico written")
    except ImportError:
        print("· Pillow not installed — skipped favicon.ico")
    print("✓ Icon PNGs written")

    # PNGs of type-bearing assets only from outlined sources (so the font is baked in)
    if outlined_ok:
        lp = ROOT / "logos/png"
        lp.mkdir(exist_ok=True)
        for name, (_, w, _) in LOCKUPS.items():
            for s in SURFACES:
                src = ROOT / "logos/outlined" / f"afterward-ai-{name}-{s}.svg"
                for scale in (1, 2, 4):
                    sfx = "" if scale == 1 else f"@{scale}x"
                    render(src, lp / f"afterward-ai-{name}-{s}{sfx}.png", w * scale)
        sp = ROOT / "social/png"
        render(ROOT / "social/outlined/afterward-ai-x-banner-1500x500.svg", sp / "afterward-ai-x-banner-1500x500.png", 1500)
        render(ROOT / "social/outlined/afterward-ai-og-image-1200x630.svg", sp / "afterward-ai-og-image-1200x630.png", 1200)
        print("✓ Logo and social PNGs written")
    else:
        # The monogram has no type, so it can always be rendered.
        lp = ROOT / "logos/png"
        lp.mkdir(exist_ok=True)
        for s in SURFACES:
            for scale in (1, 2, 4, 8):
                sfx = "" if scale == 1 else f"@{scale}x"
                render(ROOT / "logos/svg" / f"afterward-ai-monogram-{s}.svg", lp / f"afterward-ai-monogram-{s}{sfx}.png", 120 * scale)
        print("· Lockup/social PNGs need the brand fonts in fonts/ (monogram PNGs written)")


if __name__ == "__main__":
    sys.exit(main())
