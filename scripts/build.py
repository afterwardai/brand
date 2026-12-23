#!/usr/bin/env python3
"""
Afterward — brand asset builder.

Regenerates every logo, icon, social graphic and design-token file in this
folder from the master geometry and palette defined below. Edit values here,
never in the generated files.

    python3 scripts/build.py              # SVGs + tokens (no dependencies)
    python3 scripts/build.py --png        # also PNG renders + favicon.ico

PNGs use rsvg-convert, cairosvg or Google Chrome, whichever is found first.
The logo is drawn, so it needs no font. The social images have a headline in Inter:
with fontTools installed and Inter in fonts/, outlined copies go to social/outlined/.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# 1. Palette & type
# ---------------------------------------------------------------------------
COLORS = {
    # name: (hex, role)
    "ink":     ("#09090B", "Text, primary buttons, dark surfaces"),
    "slate":   ("#575762", "Secondary text"),
    "mist":    ("#DCDCE3", "Dividers"),
    "sunken":  ("#E9E9EE", "Wells, tile backgrounds, segmented controls"),
    "canvas":  ("#F3F3F6", "Page background"),
    "surface": ("#FFFFFF", "Windows, cards, the floating nav"),
    "indigo":  ("#4F46E5", "What Afterward selected, found or can do next"),
    "amber":   ("#92400E", "Needs you: unpushed work, waiting agents"),
    "violet":  ("#7C3AED", "Mark gradient only"),
    "cyan":    ("#06B6D4", "Mark and wake only"),
}
DISPLAY_NAMES = {k: k.capitalize() for k in COLORS}
SUPPORT = {
    "paper": "#FAFAFA",        # the mark on dark and indigo surfaces
    "indigo-700": "#4338CA",   # iOS icon gradient end
    "zinc-200": "#E4E4E7",     # light app icon border
}
O, CH, CANVAS, AL = COLORS["ink"][0], "#18181B", COLORS["canvas"][0], SUPPORT["paper"]
IN, CY, VI, SLATE = COLORS["indigo"][0], COLORS["cyan"][0], COLORS["violet"][0], COLORS["slate"][0]

# The Mac's own type first, with Inter off the Mac. The logo is drawn, so it needs no font.
# Inter also sets the headlines in the social images ("headline").
_UI = "-apple-system, BlinkMacSystemFont, 'SF Pro Text', Inter, system-ui, sans-serif"
FONTS = {
    "display": {"family": "SF Pro Display", "weights": [600], "file_prefix": "Inter",
                "stack": _UI.replace("Text", "Display")},
    "sans":    {"family": "SF Pro Text", "weights": [400, 500, 600], "file_prefix": "Inter", "stack": _UI},
    "mono":    {"family": "SF Mono", "weights": [400], "file_prefix": "JetBrainsMono",
                "stack": "ui-monospace, 'SF Mono', Menlo, monospace"},
    "headline": {"family": "Inter", "weights": [600], "file_prefix": "Inter",
                "stack": "Inter, -apple-system, BlinkMacSystemFont, sans-serif"},
}

# ---------------------------------------------------------------------------
# 2. Master monogram geometry (64-unit grid)
# ---------------------------------------------------------------------------
# Blob: a fat, soft A with its echo tucked behind and a node underneath. Drawn as
# round strokes. The echo sits under an opaque ribbon, so it can be translucent.
MARK_W = 14
ECHO_64 = "M14.5 45C17.5 35 22.5 26 27.5 19"
RIBBON_64 = "M23.5 45C25.5 36 30.5 26 35.5 19C41.5 26 47.5 36 49.5 45M29.5 35.5H43.5"
NODE_64 = (36.5, 47.5, 4.2)
ROUND = f'fill="none" stroke-width="{MARK_W}" stroke-linecap="round" stroke-linejoin="round"'


def mark64(echo, echo_op, ribbon, node, node_r=NODE_64[2], defs=""):
    """The mark as a 64x64 <svg> fragment (no outer size). Ink spans x 7.5-56.5, y 12-52."""
    cx, cy, _ = NODE_64
    return (f'{defs}<path d="{ECHO_64}" {ROUND} stroke="{echo}" stroke-opacity="{echo_op}"/>'
            f'<path d="{RIBBON_64}" {ROUND} stroke="{ribbon}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{node_r}" fill="{node}"/>')


def mark_gradient(id_):
    return (f'<defs><linearGradient id="{id_}" x1="17.5" y1="13" x2="51.5" y2="49" gradientUnits="userSpaceOnUse">'
            f'<stop stop-color="{IN}"/><stop offset=".55" stop-color="{VI}"/><stop offset="1" stop-color="{CY}"/></linearGradient></defs>')


def surface_mark(s, id_):
    """The mark coloured for a light, dark or indigo surface."""
    if s == "light":
        return mark64(CY, "0.35", f"url(#{id_})", CY, defs=mark_gradient(id_))
    return mark64(AL if s == "indigo" else CY, "0.38" if s == "indigo" else "0.45", AL, CY)


# The lettering: (path, x, y, tilt), baseline at y=0. Ink spans x -8 to 420, y -67 to 8.
_BOWL = "M34-19C34-32 27-39 17-39C6-39 0-30 0-19C0-8 6 0 17 0C27 0 34-7 34-19"
_R = "M3-39C5-26 3-12 4 0M4-22C6-34 13-41 23-37"
LETTERS = [
    ("M0 0C5-20 13-43 20-58C22-63 28-63 30-58C38-42 44-20 48 0M11-18C20-20 29-20 38-18", 0, 0, 0),
    ("M24-59C13-65 8-57 8-46C8-30 7-15 9 0M-3-37C5-39 13-39 20-38", 65, 1, 2),
    ("M8-55C7-38 6-22 8-10C9-1 16 2 22-2M-3-37C5-39 13-39 21-38", 97, -1, -2),
    ("M2-19C12-18 25-18 36-20C36-32 29-39 19-39C8-39 1-30 1-19C1-8 8 0 20 0C27 0 31-2 34-5", 132, 1, 2),
    (_R, 185, 0, -2),
    ("M0-39C3-26 7-12 12-1C16-12 20-22 24-32C28-22 32-11 37-1C41-12 45-26 48-39", 221, -1, 1),
    (_BOWL + "M34-38C36-26 33-12 36 0", 286, 1, -2),
    (_R, 341, -1, 2),
    (_BOWL + "M34-60C36-42 33-18 36 0", 377, 0, -1),
]


def lettering(x, y, scale, colour):
    """The drawn word "Afterward" with its baseline at y."""
    return (f'<g transform="translate({x} {y}) scale({scale})" fill="none" stroke="{colour}" stroke-width="13" '
            f'stroke-linecap="round" stroke-linejoin="round">'
            + "".join(f'<path d="{d}" transform="translate({lx} {ly}) rotate({t})"/>' for d, lx, ly, t in LETTERS) + "</g>")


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
# 4. Logo lockups (drawn, so no fonts are needed)
# ---------------------------------------------------------------------------
SURFACES = ("light", "dark", "indigo")
SURFACE_BG = {"light": CANVAS, "dark": O, "indigo": IN}


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'fill="none" role="img" aria-label="{esc(title)}">\n<title>{esc(title)}</title>\n{body}\n</svg>\n')


def primary_horizontal(T, s):
    body = (f'<g transform="translate(-2 6.500) scale(1.05)">{surface_mark(s, "aw-ph-grad")}</g>\n'
            + lettering(73, 53, 0.45, O if s == "light" else AL))
    return svg(270, 80, body, "Afterward")


def stacked_emblem(T, s):
    body = (f'<g transform="translate(66 1) scale(1.7)">{surface_mark(s, "aw-st-grad")}</g>\n'
            + lettering(33, 137, 0.42, O if s == "light" else AL))
    return svg(240, 160, body, "Afterward")


def monogram(T, s):
    body = f'<g transform="translate(-1.6 -1.6) scale(1.925)">{surface_mark(s, "aw-mono-grad")}</g>'
    return svg(120, 120, body, "Afterward monogram")


def wordmark(T, s):
    return svg(240, 72, lettering(12, 51, 0.525, O if s == "light" else AL), "Afterward")


LOCKUPS = {
    "primary-horizontal": (primary_horizontal, 270, 80),
    "stacked-emblem": (stacked_emblem, 240, 160),
    "monogram": (monogram, 120, 120),
    "wordmark": (wordmark, 240, 72),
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
    return svg(1160, 660, "\n".join(parts), "Afterward master logo sheet")


def construction(T):
    """The strokes the mark is drawn from, over the finished shape."""
    line = f'fill="none" stroke="{O}" stroke-width=".5" stroke-dasharray="1.2 1.2"'
    body = (f'<rect width="360" height="180" rx="12" fill="#FFFFFF"/>\n'
            f'<svg x="8" y="0" width="180" height="180" viewBox="0 0 64 64">{surface_mark("light", "aw-fig-grad")}'
            f'<path d="{ECHO_64}" {line}/><path d="{RIBBON_64}" {line} stroke-opacity=".9"/></svg>\n'
            + lettering(198, 101, 0.34, O))
    return svg(360, 180, body, "Afterward construction figure")


# ---------------------------------------------------------------------------
# 5. App icons & favicons (pure geometry — no fonts needed)
# ---------------------------------------------------------------------------
def nested_mark(x, y, size, inner):
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 64 64">{inner}</svg>'


def icon_macos_dark(rounded=True):
    S, r = 1024, 1024 * 22 / 80 if rounded else 0
    m = S * 58 / 80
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
    return svg(S, S, body, "Afterward app icon — dark")


def softpos(S):
    return S * 0.12


def icon_ios_primary(rounded=True):
    S, r = 1024, 1024 * 22 / 80 if rounded else 0
    m = S * 58 / 80
    body = (f'<defs><linearGradient id="aw-ios-bg" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0%" stop-color="{IN}"/><stop offset="50%" stop-color="{VI}"/>'
            f'<stop offset="100%" stop-color="{SUPPORT["indigo-700"]}"/></linearGradient></defs>\n'
            f'<rect width="{S}" height="{S}" rx="{r}" fill="url(#aw-ios-bg)"/>\n'
            + nested_mark((S - m) / 2, (S - m) / 2, m, mark64(AL, "0.38", AL, CY)))
    return svg(S, S, body, "Afterward app icon — primary")


def icon_light_tile(rounded=True):
    S, r = 1024, 1024 * 22 / 80 if rounded else 0
    m = S * 58 / 80
    border = (f'<rect x="6" y="6" width="{S-12}" height="{S-12}" rx="{max(r-6,0)}" fill="#FFFFFF" '
              f'stroke="{SUPPORT["zinc-200"]}" stroke-width="12"/>') if rounded else f'<rect width="{S}" height="{S}" fill="#FFFFFF"/>'
    body = border + "\n" + nested_mark((S - m) / 2, (S - m) / 2, m, mark64(IN, "0.3", O, CY))
    return svg(S, S, body, "Afterward app icon — light")


def favicon_svg():
    # Optical adjustments for 16-32px: brighter echo and a larger mark.
    body = (f'<rect width="64" height="64" rx="14" fill="{O}"/>\n'
            + nested_mark(0, 0, 64, mark64(CY, "0.55", AL, CY)))
    return svg(64, 64, body, "Afterward")


def favicon_adaptive_svg():
    """Transparent favicon that follows the browser's colour scheme."""
    body = (f'<style>.r{{stroke:{O}}}.e{{stroke:{IN};stroke-opacity:.35}}'
            f'@media (prefers-color-scheme: dark){{.r{{stroke:{AL}}}.e{{stroke:{CY};stroke-opacity:.5}}}}</style>\n'
            f'<path class="e" d="{ECHO_64}" {ROUND}/>\n<path class="r" d="{RIBBON_64}" {ROUND}/>\n'
            f'<circle cx="{NODE_64[0]}" cy="{NODE_64[1]}" r="4.2" fill="{CY}"/>')
    return svg(64, 64, body, "Afterward")


def avatar_svg():
    S, m = 400, 400 * 46 / 64
    body = (f'<rect width="{S}" height="{S}" fill="{O}"/>\n'
            + nested_mark((S - m) / 2, (S - m) / 2 + 4, m, mark64(CY, "0.45", AL, CY)))
    return svg(S, S, body, "Afterward")


def safari_pinned_svg():
    return svg(64, 64, mark64("#000", "0.45", "#000", "#000"), "Afterward")


# ---------------------------------------------------------------------------
# 6. Social graphics (contain type)
# ---------------------------------------------------------------------------
def wake(dark=False):
    """The wake: bands leaning 22.5 degrees, forward like the mark. Each is wider than the last, so the past narrows
    behind you. One indigo band and one cyan echo, two bands behind it, as in the mark."""
    W, H, lean = 1600, 1000, math.tan(math.radians(22.5)) * 1000
    base = O if dark else "#D3D5DE"
    fills = ({"b": ("#34343D", .85, "#15151A", .2), "r": (IN, 1, "#4038C9", .8), "e": (CY, .6, "#0E4A57", .4)} if dark else
             {"b": ("#FFFFFF", .78, "#E4E5EC", .1), "r": (IN, 1, "#6D64F0", .86), "e": (CY, .5, "#A5DFEA", .35)})
    out = ["<defs>"] + [f'<linearGradient id="aw-wake-{k}"><stop stop-color="{a}" stop-opacity="{ao}"/><stop offset="1" stop-color="{b}" stop-opacity="{bo}"/></linearGradient>'
                        for k, (a, ao, b, bo) in fills.items()] + [f'</defs><path fill="{base}" d="M0 0h{W}v{H}H0z"/>']
    x, w, n, ribbon = -60.0, 26.0, 0, 9
    while x < W + lean + 100:
        k = "r" if n == ribbon else "e" if n == ribbon - 2 else "b"
        out.append(f'<path fill="url(#aw-wake-{k})" d="M{x:.0f} 0h{w:.0f}L{x + w - lean:.0f} {H}h-{w:.0f}z"/>')
        x, w, n = x + w, min(w * 1.272, 300), n + 1
    return "".join(out)


def wake_svg(dark=False):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice">{wake(dark)}</svg>\n')


def social_banner(T):
    W, H = 1500, 500
    body = (f'<svg width="{W}" height="{H}" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice">{wake(True)}</svg>\n'
            + T.text(790, 238, [("See what your coding", AL)], "headline", 600, 50, -1.7) + "\n"
            + T.text(790, 298, [("agents cost, and clean", AL)], "headline", 600, 50, -1.7) + "\n"
            + T.text(790, 358, [("up after them", AL)], "headline", 600, 50, -1.7))
    return svg(W, H, body, "Afterward")


def og_image(T):
    W, H = 1200, 630
    lock = primary_horizontal(T, "light").split("\n", 2)[2].rsplit("</svg>", 1)[0].replace("aw-ph-grad", "aw-og-ph")
    body = (f'<rect width="{W}" height="{H}" fill="{CANVAS}"/>\n<svg y="400" width="{W}" height="230" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice">{wake()}</svg>\n'
            f'<svg x="64" y="56" width="243" height="72" viewBox="0 0 270 80">{lock}</svg>\n'
            + T.text(80, 232, [("See what your coding agents cost,", O)], "headline", 600, 62, -2.3) + "\n"
            + T.text(80, 306, [("and clean up after them", O)], "headline", 600, 62, -2.3))
    return svg(W, H, body, "Afterward")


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
    # The mark on light surfaces. Nowhere else.
    "mark": f"linear-gradient(135deg, {IN} 0%, {VI} 55%, {CY} 100%)",
}
RADII = {"control": "999px", "window": "14px", "tile": "20px", "scene": "24px", "icon": "22.5%"}


def write_tokens():
    d = ROOT / "tokens"
    d.mkdir(exist_ok=True)
    # CSS
    lines = ["/* Afterward design tokens — generated by scripts/build.py. Do not edit by hand. */", ":root {"]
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
    lines += ["  --tracking-display: -0.038em;", "  --tracking-heading: -0.034em;", ""]
    for k, v in RADII.items():
        lines.append(f"  --radius-{k}: {v};")
    lines += ["",
              "  --shadow-lift: 0 0 0 .5px rgba(9,9,11,.14), 0 2px 6px rgba(9,9,11,.06), 0 24px 48px -20px rgba(9,9,11,.32);",
              "  --ease-out: cubic-bezier(.22,.8,.24,1);",
              "  --wake-angle: 22.5deg;",
              "",
              "  /* Status tints, always with the text colour beside them */",
              "  --tint-indigo: #E8E7FC; --on-tint-indigo: #3730A3;",
              "  --tint-amber: #FBF0DC; --on-tint-amber: #92400E;",
              "  --tint-green: #E0F2E6; --on-tint-green: #166534;",
              "  --tint-red: #FDE9E6; --on-tint-red: #B42318;",
              "}", ""]
    (d / "tokens.css").write_text("\n".join(lines))

    # SCSS
    scss = ["// Afterward design tokens — generated by scripts/build.py"]
    scss += [f"$color-{k}: {hx};" for k, (hx, _) in COLORS.items()]
    scss += [f"$gradient-{k}: {v};" for k, v in GRADIENTS.items()]
    scss += [f"$font-{k}: {v['stack']};" for k, v in FONTS.items()]
    scss += [f"$radius-{k}: {v};" for k, v in RADII.items()]
    (d / "tokens.scss").write_text("\n".join(scss) + "\n")

    # DTCG JSON
    tok = {"$description": "Afterward design tokens (W3C DTCG format). Generated by scripts/build.py.",
           "color": {k: {"$type": "color", "$value": hx, "$description": f"{DISPLAY_NAMES[k]} — {role}",
                         "$extensions": {"ai.afterward.contrast": {"onCanvas": contrast(hx, CANVAS),
                                                                   "onInk": contrast(hx, O),
                                                                   "onWhite": contrast(hx, "#FFFFFF")}}}
                     for k, (hx, role) in COLORS.items()},
           "gradient": {k: {"$type": "gradient", "$value": v} for k, v in GRADIENTS.items()},
           "font": {"family": {k: {"$type": "fontFamily", "$value": [v["family"]] + [s.strip().strip("'") for s in v["stack"].split(",")[1:]]}
                               for k, v in FONTS.items()},
                    "weight": {k: {"$type": "fontWeight", "$value": v["weights"]} for k, v in FONTS.items()}},
           "radius": {k: {"$type": "dimension", "$value": v} for k, v in RADII.items()}}
    (d / "tokens.json").write_text(json.dumps(tok, indent=2) + "\n")

    # Tailwind preset
    js = json.dumps({"theme": {"extend": {
        "colors": {k: hx for k, (hx, _) in COLORS.items()},
        "fontFamily": {k: [f.strip().strip("'") for f in v["stack"].split(",")] for k, v in FONTS.items()},
        "borderRadius": RADII,
        "backgroundImage": {"mark": GRADIENTS["mark"]},
    }}}, indent=2)
    tw = ("/** Afterward Tailwind preset, generated by scripts/build.py.\n"
          " * Usage: module.exports = { presets: [require('./brand/tokens/tailwind.preset.js')] } */\n"
          f"module.exports = {js};\n")
    (d / "tailwind.preset.js").write_text(tw)

    # Swift (SwiftUI)
    def sw(hx):
        r, g, b = (int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5))
        return f"Color(red: {r:.3f}, green: {g:.3f}, blue: {b:.3f})"
    swift = ["// Afterward brand colours — generated by scripts/build.py", "import SwiftUI", "",
             "public enum AfterwardBrand {"]
    for k, (hx, role) in COLORS.items():
        swift.append(f"    /// {DISPLAY_NAMES[k]} {hx} — {role}")
        swift.append(f"    public static let {k} = {sw(hx)}")
    swift += ["",
              "    /// Indigo → Violet → Cyan. The mark on light surfaces, nowhere else.",
              "    public static let mark = LinearGradient(colors: [indigo, violet, cyan], startPoint: .topLeading, endPoint: .bottomTrailing)",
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
        pass
    chrome = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    return chrome_renderer(chrome) if chrome.exists() and shutil.which("sips") else None


def chrome_renderer(chrome):
    """Render with headless Chrome, then shrink with sips. Small windows are unreliable, so draw big."""
    def render(src, dst, w, h=None):
        text = Path(src).read_text()
        vw, vh = (float(n) for n in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', text).groups())
        h = h or round(w * vh / vw)
        k = math.ceil(600 / min(w, h))
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "page.html"
            page.write_text(f'<style>*{{margin:0}}svg{{display:block}}body>svg{{width:{w*k}px;height:{h*k}px}}</style>{text}')
            subprocess.run([str(chrome), "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp}/profile",
                            "--default-background-color=00000000", f"--window-size={w*k},{h*k}",
                            f"--screenshot={dst}", page.as_uri()], check=True, capture_output=True)
        subprocess.run(["sips", "-z", str(h), str(w), str(dst)], check=True, capture_output=True)
    return render


def write_ico(path, pngs):
    """An .ico is a small directory followed by PNG files."""
    out, offset = struct.pack("<3H", 0, 1, len(pngs)), 6 + 16 * len(pngs)
    blobs = [(size, Path(p).read_bytes()) for size, p in pngs]
    for size, data in blobs:
        out += struct.pack("<4B2H2I", size, size, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    Path(path).write_bytes(out + b"".join(d for _, d in blobs))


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

    write(ROOT / "wake/wake.svg", wake_svg())
    write(ROOT / "wake/wake-dark.svg", wake_svg(True))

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
        "name": "Afterward", "short_name": "Afterward",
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
        for key, w in (("headline", 600),):
            outl.get(key, w)
    if outl is not None and outl.missing:
        print("· Fonts not found in fonts/: " + ", ".join(sorted(outl.missing))
              + "; skipped outlined social images. See fonts/README.md.")
    elif outl is not None:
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
    # Renders are independent, so run a few at a time. flush() waits and raises any error.
    pool, jobs, draw = ThreadPoolExecutor(4), [], render
    def render(*args):
        jobs.append(pool.submit(draw, *args))
    def flush():
        while jobs:
            jobs.pop().result()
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
                        + nested_mark(86, 86, 340, mark64(CY, "0.45", AL, CY)), "Afterward"))
    render(mask, png / "icon-maskable-512.png", 512)
    for n in ("app-icon-macos-dark", "app-icon-ios-primary", "app-icon-light-tile", "app-icon-ios-primary-fullbleed"):
        render(ico / f"{n}.svg", png / f"{n}-1024.png", 1024)
    (ROOT / "social/png").mkdir(exist_ok=True)
    render(ROOT / "social/svg/afterward-ai-avatar-400.svg", ROOT / "social/png/afterward-ai-avatar-400.png", 400)
    flush()
    mask.unlink()
    write_ico(ROOT / "icons/favicon.ico", [(n, png / f"favicon-{n}.png") for n in (16, 32, 48)])
    print("✓ Icon PNGs written")

    lp = ROOT / "logos/png"
    lp.mkdir(exist_ok=True)
    for name, (_, w, _) in LOCKUPS.items():
        for surface in SURFACES:
            for scale in (1, 2, 4, 8):
                sfx = "" if scale == 1 else f"@{scale}x"
                render(ROOT / "logos/svg" / f"afterward-ai-{name}-{surface}.svg", lp / f"afterward-ai-{name}-{surface}{sfx}.png", w * scale)
    flush()
    print("✓ Logo PNGs written")
    # The social headlines are type, so only the outlined copies are safe to render.
    if outlined_ok:
        for n, w in (("x-banner-1500x500", 1500), ("og-image-1200x630", 1200)):
            render(ROOT / f"social/outlined/afterward-ai-{n}.svg", ROOT / f"social/png/afterward-ai-{n}.png", w)
        flush()
        print("✓ Social PNGs written")
    else:
        print("· Social headline PNGs need Inter in fonts/")


if __name__ == "__main__":
    sys.exit(main())
