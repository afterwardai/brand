# Afterward AI — Brand Guidelines

Version 2.4 · Source of truth: `brand-kit.html` (interactive) and `scripts/build.py` (geometry and palette).

---

## 1. Brand strategy

**Positioning line:** Temporal Intelligence for what comes next.

Most AI brands show the moment of generation: sparks, magic wands, neural webs. Afterward focuses on the **downstream impact**: turning raw events, meetings and workflows into structured momentum. The identity is built around forward motion, precise geometry and the clarity that comes after an event.

**Voice in practice**

| Context | Example |
|---|---|
| Hero | *Temporal Intelligence for what comes next.* |
| Product | *Every conversation leaves a trail. Afterward turns it into momentum.* |
| Social | *Turn every interaction into action.* |
| Category label | `POST-MEETING INTELLIGENCE` (mono, uppercase, tracked) |

---

## 2. The mark

The monogram is a forward-leaning geometric "A" built from three parts:

| # | Element | Meaning | Spec |
|---|---|---|---|
| 01 | **Echo Vector** | The initiating event (a conversation, signal or dataset) casting a forward shadow | Translucent left slash, 32–45% opacity |
| 02 | **Forward-Leaning Ribbon** | Velocity, synthesised clarity, decisive execution | The "A" body, inclined 22.5° from vertical |
| 03 | **Catalyst Node** | The distilled insight, ready for action | Signal Cyan circle that replaces the crossbar |

### Construction

See `logos/svg/afterward-ai-construction.svg`.

- **Incline:** 22.5° from vertical on both the echo and the ribbon's leading edge.
- **Echo offset:** the echo sits one stroke-width behind the ribbon, parallel to it.
- **Node ratio:** 1 : 1.618 (node diameter to ribbon stroke-width).
- **Clearspace:** at least **1.5× the node diameter** on all sides of any lockup. Nothing (type, edges, other logos) enters this zone.

Master geometry, on a 64-unit grid:

```
Echo    M12 50L27 14H34L19 50H12Z
Ribbon  M23 50L38 14H46L56 50H47.5L41.5 26.5L31.5 50H23Z
Node    circle cx=43.5 cy=43.5 r=4   (r=4.5 at favicon sizes)
```

---

## 3. Logo suite

| Lockup | File stem | Use for |
|---|---|---|
| **Primary Horizontal** | `afterward-ai-primary-horizontal` | Default: navigation, headers, presentations |
| **Stacked Emblem** | `afterward-ai-stacked-emblem` | Splash screens, cards, packaging |
| **Monogram** | `afterward-ai-monogram` | App icons, favicons, avatars, watermarks |
| **Wordmark** | `afterward-ai-wordmark` | Co-branding, footers, tight horizontal spaces |

Each comes in three variants named for the **background it sits on**: `-light` (Alabaster / white), `-dark` (Obsidian / Charcoal) and `-indigo` (Electric Indigo). All logo files have transparent backgrounds.

### Colour treatment by surface

| Element | On Light | On Dark | On Indigo |
|---|---|---|---|
| Ribbon | Indigo → Violet gradient (stacked: Indigo → Cyan; monogram: Indigo → Violet → Cyan) | Alabaster | Alabaster |
| Echo | Cyan @ 32–35% | Cyan @ 42–45% | Alabaster @ 35–38% |
| Node | Signal Cyan | Signal Cyan | Signal Cyan |
| "afterward" | Obsidian | Alabaster | Alabaster |
| ".ai" / accent | Electric Indigo | Signal Cyan | Signal Cyan |
| INTELLIGENCE sub-line | Electric Indigo | Signal Cyan | Cyan-200 `#A5F3FC` |

The gradient ribbon is used **only on light surfaces**. On dark or brand-coloured backgrounds the ribbon goes solid Alabaster so the mark stays crisp.

### Minimum sizes

| Asset | Digital | Print |
|---|---|---|
| Primary Horizontal | 120 px wide | 30 mm |
| Stacked Emblem | 80 px wide | 20 mm |
| Wordmark | 90 px wide | 22 mm |
| Monogram | 16 px (use favicon artwork below 32 px) | 6 mm |

At 16–32 px use `icons/svg/favicon.svg`, which has two optical adjustments: a brighter echo (50%) and a larger node (r 4.5).

### Don't

- Don't redraw, re-space or re-set the wordmark in another typeface.
- Don't change the incline, flip the mark, or rotate it.
- Don't move the node back into a horizontal crossbar position.
- Don't use the gradient ribbon on dark or Indigo backgrounds.
- Don't put the light variant on photography or busy backgrounds without a solid Obsidian or Alabaster plate.
- Don't add shadows, outlines, bevels or glows to the logo itself. The soft glow on the macOS app icon belongs to the tile, not the mark.
- Don't recolour the node. It is always Signal Cyan, except on the macOS dark icon, where it inverts to Alabaster over the gradient ribbon.

---

## 4. Colour

| Token | Name | HEX | RGB | Role |
|---|---|---|---|---|
| `obsidian` | Obsidian | `#09090B` | 9, 9, 11 | Primary dark canvas & ink |
| `charcoal` | Slate Charcoal | `#18181B` | 24, 24, 27 | Elevated dark surfaces |
| `alabaster` | Alabaster | `#FAFAFA` | 250, 250, 250 | Primary light canvas |
| `indigo` | Electric Indigo | `#4F46E5` | 79, 70, 229 | Primary brand accent |
| `cyan` | Signal Cyan | `#06B6D4` | 6, 182, 212 | Catalyst node & telemetry |
| `violet` | Violet Pulse | `#7C3AED` | 124, 58, 237 | Gradient transition midpoint |
| `ash` | Muted Ash | `#71717A` | 113, 113, 122 | Secondary UI & metadata |

**Signature gradient (Spectrum):** Indigo `#4F46E5` 0% → Violet `#7C3AED` 55% → Cyan `#06B6D4` 100%. Use it sparingly, for one hero word (e.g. *next.*) or the monogram. Never use it for body text or large background fills.

### Accessibility (WCAG 2.x contrast, computed)

| Colour | on Alabaster | on Obsidian | Text guidance |
|---|---|---|---|
| Obsidian | 19.1 : 1 | — | Body text on light ✔ |
| Charcoal | 17.0 : 1 | 1.1 : 1 | Body text on light ✔ |
| Alabaster | — | 19.1 : 1 | Body text on dark ✔ |
| Electric Indigo | **6.0 : 1** | 3.2 : 1 | Links and text on light ✔ · on dark use Indigo-400 `#818CF8` (6.7 : 1) |
| Signal Cyan | **2.3 : 1** | **8.2 : 1** | Text on dark ✔ · **never as text on light**; use Cyan-700 `#0E7490` (5.4 : 1 on white) |
| Violet Pulse | 5.5 : 1 | 3.5 : 1 | Text on light ✔ · large text only on dark |
| Muted Ash | 4.6 : 1 | 4.1 : 1 | Secondary text on light ✔ · on dark use Zinc-400 `#A1A1AA` (7.8 : 1) |
| White on Indigo | 6.3 : 1 | | Buttons and Indigo surfaces ✔ |

> **Corrections to the v2.4 kit page.** The swatch badges in `brand-kit.html` show approximate ratios (for example, Cyan "8.12:1 AAA" holds only on dark backgrounds). The table above is computed and supersedes those badges.
>
> **Note on the Indigo-surface lockups:** the cyan ".ai" on Electric Indigo is 2.6 : 1. That's fine for a logo (WCAG exempts logotypes), but don't copy the pairing into running text or UI.

---

## 5. Typography

| Role | Typeface | Weights | Notes |
|---|---|---|---|
| Display & headings | **Plus Jakarta Sans** | 600 / 700 / 800 | Tracking −0.02 to −0.03 em. Wordmark is 800. |
| UI & body | **Inter** | 400 / 500 / 600 | Dense SaaS UI, meeting summaries, long reports |
| Code & telemetry | **JetBrains Mono** | 400 / 500 / 600 | Timestamps, confidence scores, API keys, agent logs, token metrics. Uppercase labels tracked +0.12 em or more. |

All three are free (SIL Open Font License). See `fonts/README.md`.

**Hierarchy example**

```
EYEBROW      JetBrains Mono 600 · 12px · uppercase · +0.12em · Indigo (light) / Cyan (dark)
H1           Plus Jakarta Sans 800 · 48–60px · −0.03em · line-height 1.08
H2           Plus Jakarta Sans 700 · 30–36px · −0.02em
Body         Inter 400 · 16px · line-height 1.6 · Zinc-600 on light
Metadata     JetBrains Mono 500 · 11px · Muted Ash
```

---

## 6. Applications

| Surface | Asset |
|---|---|
| Browser favicon | `icons/favicon.ico`, `icons/svg/favicon.svg` (dark tile) or `favicon-adaptive.svg` (transparent, follows light/dark mode) |
| iOS / Apple touch | `icons/png/apple-touch-icon.png`; App Store: `app-icon-ios-primary-fullbleed-1024.png` (square, the OS applies the mask) |
| macOS | `icons/png/app-icon-macos-dark-1024.png` |
| PWA / Android | `icons/site.webmanifest`, `icon-192.png`, `icon-512.png`, `icon-maskable-512.png` |
| Social avatar | `social/png/afterward-ai-avatar-400.png` (Obsidian, safe for circular crops) |
| X / Twitter header | `social/svg/afterward-ai-x-banner-1500x500.svg` |
| Link previews (OG) | `social/svg/afterward-ai-og-image-1200x630.svg` |
| Product UI | Obsidian header, Charcoal cards, Cyan telemetry chips (`99.4% SYNTHESIZED`), Indigo → Cyan avatar gradient |

**Handles:** `@afterward_ai` · `afterward.ai`
