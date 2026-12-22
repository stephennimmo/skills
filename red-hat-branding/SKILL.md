---
name: red-hat-branding
description: >-
  Red Hat brand standards for documentation and other artifacts: colors,
  typography, and usage rules. Use when the user asks to Red Hat–brand something
  (docs sites, Angular apps, slides, diagrams, UI chrome); when they mention Red
  Hat branding, brand standards, Red Hat red, or Red Hat Text/Display/Mono. Do
  not apply by default to Zensical docs sites or Angular work.
---

Apply this skill only when the user asks for Red Hat branding (or clearly wants an artifact to look like Red Hat). Do not brand docs sites, Angular apps, or other work by default.

Use the official brand standards when creating branded documentation or related artifacts:

- https://www.redhat.com/en/about/brand/standards
- https://www.redhat.com/en/about/brand/standards/color
- https://www.redhat.com/en/about/brand/standards/typography

For UI/product design, also see [PatternFly](https://www.patternfly.org/) and [ux.redhat.com](https://ux.redhat.com/).

## Color

**Red Hat red (red-50):** `#ee0000` — include a pop of it in everything; do not flood large areas with it.

### Core palette (use these first)

| Token              | Hex       |
| :---               | :---      |
| red-05             | `#fef0f0` |
| red-10             | `#fce3e3` |
| red-20             | `#fbc5c5` |
| red-30             | `#f9a8a8` |
| red-40             | `#f56e6e` |
| red-50 (brand red) | `#ee0000` |
| red-60             | `#a60000` |
| red-70             | `#5f0000` |
| red-80             | `#3f0000` |
| white              | `#ffffff` |
| gray-10            | `#f2f2f2` |
| gray-20            | `#e0e0e0` |
| gray-30            | `#c7c7c7` |
| gray-40            | `#a3a3a3` |
| gray-45            | `#8c8c8c` |
| gray-50            | `#707070` |
| gray-60            | `#4d4d4d` |
| gray-70            | `#383838` |
| gray-80            | `#292929` |
| gray-90            | `#1f1f1f` |
| gray-95 (ux black) | `#151515` |
| black              | `#000000` |

### Secondary (with core only; 1–2 per composition)

| Family | Key hex               |
| :---   | :---                  |
| orange | `#f5921b` (orange-40) |
| yellow | `#ffcc17` (yellow-30) |
| teal   | `#37a3a3` (teal-50)   |
| purple | `#5e40be` (purple-50) |

### Information (status/UI only — not decorative)

| Meaning                                         | Family           | Key token           | Hex       |
| :---                                            | :---             | :---                | :---      |
| Success / increase                              | success-green    | success-green-50    | `#63993d` |
| Danger / error / decrease / failure             | danger-orange    | danger-orange-50    | `#f0561d` |
| Caution (non-destructive action or error)       | orange           | orange-40           | `#f5921b` |
| Warning (act now to avoid a destructive action) | yellow           | yellow-30           | `#ffcc17` |
| Neutral / no severity                           | teal             | teal-50             | `#37a3a3` |
| Info / note / tip                               | purple           | purple-50           | `#5e40be` |
| Link / interaction                              | interaction-blue | interaction-blue-50 | `#0066cc` |
| Null (unavailable or unimportant)               | gray             | gray-50             | `#707070` |

Do **not** use red for negative/error meaning — red is the brand color. Use danger-orange for destructive states.

### Families (10 = lightest, 80 = darkest)

| Family           | 10        | 20        | 30        | 40        | 50        | 60        | 70        | 80        |
| :---             | :---      | :---      | :---      | :---      | :---      | :---      | :---      | :---      |
| orange           | `#ffe8cc` | `#fccb8f` | `#f8ae54` | `#f5921b` | `#ca6c0f` | `#9e4a06` | `#732e00` | `#4d1f00` |
| yellow           | `#fff4cc` | `#ffe072` | `#ffcc17` | `#dca614` | `#b98412` | `#96640f` | `#73480b` | `#54330b` |
| teal             | `#daf2f2` | `#b9e5e5` | `#9ad8d8` | `#63bdbd` | `#37a3a3` | `#147878` | `#004d4d` | `#003333` |
| purple           | `#ece6ff` | `#d0c5f4` | `#b6a6e9` | `#876fd4` | `#5e40be` | `#3d2785` | `#21134d` | `#1b0d33` |
| interaction-blue | `#e0f0ff` | `#b9dafc` | `#92c5f9` | `#4394e5` | `#0066cc` | `#004d99` | `#003366` | `#032142` |
| success-green    | `#e9f7df` | `#d1f1bb` | `#afdc8f` | `#87bb62` | `#63993d` | `#3d7317` | `#204d00` | `#183301` |
| danger-orange    | `#ffe3d9` | `#fbbea8` | `#f89b78` | `#f4784a` | `#f0561d` | `#b1380b` | `#731f00` | `#4c1405` |

- Use the tints (10–30) for backgrounds and fills, and 60 or darker when white text sits on the color (white passes on teal-60 and purple-60, and fails on teal-40 and purple-30).
- On dark backgrounds, use the lighter shades (20–30) for text and icons.

### Color principles

- Stick to core colors for anything that must look unmistakably Red Hat.
- Use red as intentional pops, not full-bleed fills.
- Fill large areas with lightest tints, darkest shades, or subtle brand gradients only.
- Never invent colors or gradients outside the standards.
- Meet WCAG AA contrast: ≥4.5:1 for small text, ≥3:1 for large text/icons.
- Do not rely on color alone; add labels or icons for diagrams and status.

## Typography

### Fonts

| Font            | When to use                                 |
| :---            | :---                                        |
| Red Hat Display | Default; large or bold headlines            |
| Red Hat Text    | Body copy, paragraphs, small UI text        |
| Red Hat Mono    | Code only (or technical stylized headlines) |
| Noto Sans       | Non-Latin scripts                           |

Fonts are open source (SIL). Prefer them over system defaults.

### Type rules

- Sentence case everywhere, including headlines. No all caps. Avoid title case except proper nouns/product names.
- Flush left by default; center only when aligning with other centered elements. Never justify body text.
- Body copy: black or white. Red is fine for large headlines/pull quotes, not long paragraphs.
- Emphasize with bold **or** color — one treatment at a time. No italics, underline, or all caps for emphasis.
- Hyperlinks: interaction blue with underline: interaction-blue-50 (`#0066cc`) on light backgrounds, interaction-blue-20 (`#b9dafc`) on dark.
- Interface text on light backgrounds: gray-95, gray-80, interaction-blue-50 or red-50. On dark: white, gray-30, interaction-blue-20 or red-50.
- Line height: 1.2–1.5× for most text; ~1.1× for very large display type. Never outside 1.1–1.5×.
- Line length: about 20–100 characters. Prefer white space over cramming.
- Do not change tracking; use the fonts' built-in spacing.
- Prefer “and”; use `&` only when space is tight. Never `+` for “and”.

## Docs sites (Zensical)

Only when the user asks to Red Hat–brand a docs site: follow the `zensical` skill for layout/config, then overlay brand fonts + CSS:

**`zensical.toml` theme fonts and palette** (set `primary` and `accent` to `custom` in both existing palette entries, keeping their other keys):

```toml
[project.theme.font]
text = "Red Hat Text"
code = "Red Hat Mono"

[[project.theme.palette]]
scheme = "default"
primary = "custom"
accent = "custom"

[[project.theme.palette]]
scheme = "slate"
primary = "custom"
accent = "custom"
```

**`docs/assets/stylesheets/extra.css`:**

```css
:root {
  --md-primary-fg-color: #ee0000;
  --md-primary-fg-color--light: #f56e6e;
  --md-primary-fg-color--dark: #a60000;
  --md-accent-fg-color: #ee0000;
}

[data-md-color-scheme="slate"] {
  --md-primary-fg-color: #ee0000;
  --md-primary-fg-color--light: #f56e6e;
  --md-primary-fg-color--dark: #a60000;
  --md-accent-fg-color: #ee0000;
}
```

## Angular apps

Only when the user asks to Red Hat–brand an Angular app: follow the `angular` skill for project structure and ng-bootstrap, then overlay brand fonts and colors in global SCSS. Do not switch the component library unless asked.

Load Red Hat Text, Display, and Mono (Google Fonts or `@fontsource`). Then set Bootstrap's Sass variables in `src/styles.scss` **before** the Bootstrap import:

```scss
// Brand overrides must come before the Bootstrap import.
$primary: #ee0000;    // red-50
$danger: #f0561d;     // danger-orange-50 (red is brand, never error)
$success: #63993d;    // success-green-50
$link-color: #0066cc; // interaction-blue-50

$font-family-sans-serif: "Red Hat Text", sans-serif;
$headings-font-family: "Red Hat Display", sans-serif;
$font-family-monospace: "Red Hat Mono", monospace;

@import "bootstrap/scss/bootstrap";
```

- Do not brand Bootstrap by overriding `--bs-*` CSS custom properties. Bootstrap compiles colors into each component (`.btn-primary`, focus rings), so runtime variables do not restyle them.
- If `ng add` put `bootstrap.min.css` in the `styles` array of `angular.json`, remove it there and use the Sass import above.
- Bootstrap picks button text color for contrast: white on red-50 (4.53:1), black on danger-orange and success-green. Keep that; it meets WCAG AA.
