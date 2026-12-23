# Afterward brand

Logos, app icons, favicons, artwork, social graphics, design tokens and guidelines for Afterward. Version 3.

- **Guidelines:** [`guidelines.md`](guidelines.md) covers the name, mark, logo, wake, colour, type, parts and voice.
- **Interactive kit:** open [`brand-kit.html`](brand-kit.html) in a browser to preview the logo on each surface and copy colour values.

## Folder map

```
brand/
├── brand-kit.html            Interactive brand kit
├── guidelines.md             Usage rules
├── logos/
│   ├── svg/                  4 lockups × 3 surfaces, master sheet, construction figure
│   └── png/                  Every lockup at 1×, 2×, 4× and 8×
├── icons/
│   ├── favicon.ico           16/32/48
│   ├── site.webmanifest
│   ├── svg/                  favicon, adaptive favicon, Safari pinned tab, 3 app-icon styles
│   └── png/                  favicon-16/32/48, apple-touch-icon, PWA 192/512/maskable, app icons @1024
├── social/
│   ├── svg/                  Avatar 400, X banner 1500×500, OG image 1200×630
│   └── png/                  Avatar PNG; banner + OG PNGs once Inter is in fonts/
├── wake/                     Brand artwork, light and dark
├── tokens/
│   ├── tokens.css            CSS custom properties
│   ├── tokens.scss
│   ├── tokens.json           W3C design-tokens format, including contrast ratios
│   ├── tailwind.preset.js    Tailwind preset
│   └── AfterwardBrand.swift  SwiftUI colours + mark gradient
├── fonts/README.md           Where to get Inter, used by two social images
└── scripts/build.py          Regenerates everything above
```

## Which logo file?

| Need | File |
|---|---|
| Website header | `logos/svg/afterward-ai-primary-horizontal-light.svg` (or `-dark`) |
| Favicon | `icons/favicon.ico` + `icons/svg/favicon.svg` |
| App icon | `icons/png/app-icon-*-1024.png` |
| Profile picture | `social/png/afterward-ai-avatar-400.png` |
| Sending to a vendor or printer | `logos/svg/…` (drawn, no font needed) |

The files keep the older `afterward-ai-` prefix so existing links still work. The suffix names the **background** a file is designed for: `-light`, `-dark` or `-indigo`.

### HTML head snippet

```html
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#F3F3F6">
<meta property="og:image" content="/og-image-1200x630.png">
```

## Using the tokens

```css
@import "brand/tokens/tokens.css";
.button { background: var(--color-indigo); color: #fff; border-radius: var(--radius-control); }
```

```js
// tailwind.config.js
module.exports = { presets: [require('./brand/tokens/tailwind.preset.js')] };
```

## Regenerating

All geometry and colours live in `scripts/build.py`. Change values there, then:

```bash
python3 scripts/build.py          # SVGs + tokens (Python 3 only, no packages)
python3 scripts/build.py --png    # + PNGs and favicon.ico (needs librsvg, cairosvg or Google Chrome)
```

The logo needs no font. The X banner and link preview have a headline in Inter: see [`fonts/README.md`](fonts/README.md).
