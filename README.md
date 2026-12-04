# Afterward AI — Brand

The complete identity system for **Afterward AI**: logos, app icons, favicons, social graphics, design tokens and guidelines.

- **Guidelines:** [`guidelines.md`](guidelines.md) covers strategy, mark anatomy, logo usage, colour, accessibility and type.
- **Interactive kit:** open [`brand-kit.html`](brand-kit.html) in a browser to preview lockups on each surface, copy colour values and test type.

## Folder map

```
brand/
├── brand-kit.html            Interactive brand kit (v2.4): preview, usage rules, asset library
├── guidelines.md             Usage rules
├── logos/
│   ├── svg/                  4 lockups × 3 surfaces, master sheet, construction figure (live text)
│   ├── outlined/             Same, with type converted to paths   ← generated once fonts are added
│   └── png/                  Monogram PNGs (1×–8×); lockup PNGs once fonts are added
├── icons/
│   ├── favicon.ico           16/32/48
│   ├── site.webmanifest
│   ├── svg/                  favicon, adaptive favicon, Safari pinned tab, 3 app-icon styles
│   └── png/                  favicon-16/32/48, apple-touch-icon, PWA 192/512/maskable, app icons @1024
├── social/
│   ├── svg/                  Avatar 400, X banner 1500×500, OG image 1200×630
│   └── png/                  Avatar PNG; banner + OG PNGs once fonts are added
├── tokens/
│   ├── tokens.css            CSS custom properties + light/dark semantic aliases
│   ├── tokens.scss
│   ├── tokens.json           W3C design-tokens format, including contrast ratios
│   ├── tailwind.preset.js    Matches the kit's Tailwind config (bg-obsidian, text-indigoBrand …)
│   └── AfterwardBrand.swift  SwiftUI colours + spectrum gradient
├── fonts/README.md           Where to get the three typefaces
└── scripts/build.py          Regenerates everything above
```

## Which logo file?

| Need | File |
|---|---|
| Website header | `logos/svg/afterward-ai-primary-horizontal-light.svg` (or `-dark`) |
| Favicon | `icons/favicon.ico` + `icons/svg/favicon.svg` |
| App icon | `icons/png/app-icon-*-1024.png` |
| Profile picture | `social/png/afterward-ai-avatar-400.png` |
| Sending to a vendor or printer | `logos/outlined/…` (run the build with fonts first) |

The suffix names the **background** a file is designed for: `-light`, `-dark` or `-indigo`.

### HTML head snippet

```html
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#09090B">
<meta property="og:image" content="/og-image-1200x630.png">
```

## Using the tokens

```css
@import "brand/tokens/tokens.css";
.button { background: var(--color-indigo); color: #fff; border-radius: var(--radius-lg); }
.headline em { background: var(--gradient-spectrum); -webkit-background-clip: text; color: transparent; }
```

```js
// tailwind.config.js
module.exports = { presets: [require('./brand/tokens/tailwind.preset.js')] };
```

## Regenerating

All geometry and colours live in `scripts/build.py`. Change values there, then:

```bash
python3 scripts/build.py          # SVGs + tokens (Python 3 only, no packages)
python3 scripts/build.py --png    # + PNGs and favicon.ico (needs librsvg, Pillow)
```

Add the brand fonts to `fonts/` (see [`fonts/README.md`](fonts/README.md)) and install `fonttools` to also produce outlined SVGs and lockup/social PNGs.
