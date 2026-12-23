# Afterward brand guidelines

Version 3. The interactive version is [`brand-kit.html`](brand-kit.html).

Afterward is a Mac app that shows what coding agents cost and clears what they leave behind. The brand should feel like part of the Mac: quiet surfaces, real windows, exact figures.

## Name

Write **Afterward**, with a capital A. The website is after-ward.com. "Afterward AI", "afterward.ai" and "Temporal Intelligence" are retired.

## Mark

Blob: a fat, soft A in three parts, drawn with round strokes 14 units wide on a 64-unit grid.

| Part | Stands for | Colour |
|---|---|---|
| Echo | What a session leaves behind | Cyan at 35% (45% on dark) |
| Ribbon | The work, moving forward | Gradient on light, `#FAFAFA` on dark and indigo |
| Node | The point where you decide | Cyan |

## Logo

| Lockup | Use | Smallest width |
|---|---|---|
| Horizontal | The default | 120 px |
| Stacked | Splash screens | 80 px |
| Mark | Icons and avatars | 16 px |
| Wordmark | Next to another logo | 90 px |

- Leave at least one and a half node widths clear on every side.
- File names end in the surface they sit on: `-light`, `-dark` or `-indigo`.
- The lettering is drawn to match the mark, so logo files need no font. Do not retype the name in another typeface.
- On hover the mark may wobble from its feet, once, for 900 ms. Never on its own, and not under reduced motion.
- Do not flip or recolour the mark, put the gradient on a dark surface, or add a glow or shadow.

## The wake

The one piece of brand artwork: bands leaning forward 22.5°, each 1.272 times as wide as the one before. One band is indigo and one is its cyan echo.

- Light sits behind app windows, like a Mac wallpaper. Dark is for one closing panel per page.
- Put a window or a solid panel on top of it. Do not run paragraphs across the indigo band.
- Do not change the angle, add colours, or tile it behind a whole page.

## Colour

| Name | Value | Use |
|---|---|---|
| Canvas | `#F3F3F6` | Page background |
| Surface | `#FFFFFF` | Windows, cards, the floating nav |
| Sunken | `#E9E9EE` | Wells, tiles, segmented controls |
| Mist | `#DCDCE3` | Dividers |
| Ink | `#09090B` | Text, main button, dark surfaces |
| Slate | `#575762` | Secondary text |
| Indigo | `#4F46E5` | What Afterward selected, found or can do next |
| Amber | `#92400E` | Needs you: unpushed work, waiting agents |
| Violet | `#7C3AED` | Mark gradient only |
| Cyan | `#06B6D4` | Mark and wake only, never text on light |

The gradient appears in the mark and nowhere else. Status tints are in `tokens/tokens.css`, each with its text colour. Contrast ratios are in `tokens/tokens.json`.

## Type

The Mac system font for the app and the site, with Inter on other systems.

| Style | Size / line | Weight | Tracking |
|---|---|---|---|
| Display | 60 / 63 | SemiBold | −0.038 em |
| Heading | 44 / 48 | SemiBold | −0.034 em |
| Body | 17 / 25.5 | Regular | 0 |
| Label | 14 | Medium | 0 |
| Paths, commands, code | 12.5 | SF Mono | 0 |

Use sentence case. Do not set labels in capitals or pick out one word of a heading in italics or colour.

## Parts

- **Radii:** full for controls, 14 for windows, 20 for tiles, 24 for scenes.
- **Shadow:** windows and sheets only (`--shadow-lift`).
- **Buttons:** one ink button per view. The rest are white.
- **Tiles:** picture first, words underneath, no box around the words.
- **Motion:** 700 ms with `--ease-out`. Things move when someone acts or scrolls, and stay still under reduced motion.

## Voice

Plain, exact and a little dry. Name the thing, give the figure, say what happens next.

| Write | Not |
|---|---|
| Disk cleanup | Get the disk back without guessing |
| `api-server/target`, 8.2 GB | Tons of wasted space |
| A permanent delete cannot be undone. | Don't worry, your files are safe! |
| Costs are estimates at list prices. | Your exact AI bill |
