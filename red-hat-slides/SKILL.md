---
name: red-hat-slides
description: >-
  Create PowerPoint presentations from the official Red Hat standard
  presentation template. Use when the user asks for a slide deck, presentation,
  pptx, or slides that should use the Red Hat template (title, agenda, divider,
  bullets, columns, stats, quotes, table and closing slides). Writes a YAML deck
  spec and builds it with a bundled script that copies the template's own slides,
  so layouts, logos and fonts stay on brand.
---

Build Red Hat–templated decks by writing a YAML deck spec and running `scripts/build_deck.py`. The script copies the matching example slide from `assets/red-hat-standard-template.pptx` for each slide in the spec. It fills in the text, removes the template's "Quick tip" callouts, and drops the template's example slides. Do not edit the template or build slides by hand with python-pptx. Add a slide type to the script instead.

For colors or typography in content outside the template (diagrams, charts, images), follow the `red-hat-branding` skill.

## Workflow

1. **Get the content.** If the user has not given a topic, outline, notes or source document, ask for one. Ask who the audience is only if it changes the content. Do not invent facts, numbers, quotes or customer names. Use placeholders such as `00%` and tell the user.
2. **Set up the environment** once. Reuse the venv if it already exists:

   ```bash
   SKILL=~/.claude/skills/red-hat-slides
   VENV=${XDG_CACHE_HOME:-$HOME/.cache}/red-hat-slides/venv
   [ -x "$VENV/bin/python" ] || { python3 -m venv "$VENV" && "$VENV/bin/pip" install -q -r "$SKILL/scripts/requirements.txt"; }
   ```

   If the script reports `template not found`, the template is missing from `assets/` (it is not stored in git). Ask the user for the Red Hat standard presentation template `.pptx` and copy it to `$SKILL/assets/red-hat-standard-template.pptx`.
3. **Write the spec** as `<deck-name>.yaml` in the user's working directory. Use `templates/deck.yaml` as the reference for every slide type and field. A typical deck is title, agenda, a divider per section, content slides, and closing.
4. **Build:**

   ```bash
   "$VENV/bin/python" "$SKILL/scripts/build_deck.py" <deck-name>.yaml -o <deck-name>.pptx
   ```

5. **Check the result visually** when LibreOffice is available. Render it and read the images:

   ```bash
   out=$(mktemp -d)
   soffice --headless --convert-to pdf --outdir "$out" <deck-name>.pptx >/dev/null
   pdftoppm -r 50 -png "$out/<deck-name>.pdf" "$out/slide"
   montage "$out"/slide-*.png -tile 3x -geometry +4+4 "$out/sheet.png"   # optional, ImageMagick
   ```

   Look for text that overflows its box, wraps past the line limits below, or overlaps other shapes. Shorten the text in the spec and rebuild. LibreOffice does not draw the template's `▸` bullet arrows, but PowerPoint does, so ignore that.
6. **Report** the output path and the slide list. Also list any placeholders the user must fill in, and anything you could not fit.

## Slide types

Most content slides also accept `title`, `subtitle`, `section` (small red marker, top left), `source` (footer) and `notes` (speaker notes). The script removes optional fields that are left out. Deck-level `confidential` and `version` set the master footer text. Omit them to remove it, which is right for general distribution.

| Type                      | Fields                                                                                  |
| :---                      | :---                                                                                    |
| `title`, `title_dark`     | `title`, `subtitle`, `presenters` (up to 2, `name` and `title`), `product_logo`         |
| `closing`, `closing_dark` | `title` (default "Thank you"), `text` (default keeps the Red Hat boilerplate)           |
| `divider`, `divider_alt`  | `title`, `section`, `text`                                                              |
| `agenda`                  | `items`: strings, or `topic` with optional `details` (up to 5)                          |
| `agenda_columns`          | `items`: strings, split across two columns (up to 10)                                   |
| `bullets`                 | `text` (intro paragraph), `bullets`                                                     |
| `two_column`              | `columns`: 2 entries, each with `text` and/or `bullets`                                 |
| `three_column`            | `columns`: 3 entries with `heading` and `text`; `icons: false` removes the sample icons |
| `stats`                   | `stats`: up to 3 with `value`, `heading`, `text`; adding `text` uses the 2-stat layout  |
| `quotes`                  | `quotes`: up to 2 with `text`, `name`, `role`                                           |
| `table`                   | `header` (optional), `rows`; up to 6 columns                                            |
| `diagram`                 | `grid`, `nodes`, `groups`, `links`, `legend`; native, editable boxes and arrows         |

## Content limits

These come from the template's guidance. Keep to them, because longer text overflows the layouts.

- Presentation title: two lines at most (about 45 characters).
- Slide title: one line (about 50 characters). Subtitle: one line.
- Divider title: three lines at most.
- Bullets: at most 6 per slide, one line each where possible. Split long content across slides instead of shrinking it.
- Column, card and stat text: one or two short sentences. Stat `value`: 4 characters or fewer (`75%`, `3x`, `$2M`).
- Table cells and headers: two lines at most.
- Put details in `notes` rather than on the slide.

## Limitations

- The `three_column` slide keeps the template's sample icons (gear, shield, clipboard). Tell the user to swap them in PowerPoint (right-click, Change Picture) or set `icons: false`.
- `diagram` places boxes on a grid (`grid: [cols, rows]`, default 12x6) over the area below the subtitle. Each node has `id`, `label`, optional `text`, `at: [x, y, w, h]` in grid units (fractions allowed) and `style`: `live` (red border), `planned` (gray dashed), `external` (gray border) or `actor` (gray fill). `groups` are labeled frames (`style: planned` makes them dashed) and can be link ends. `links` take `from`, `to`, optional `label` and `both: true` for two-way arrows. Arrows run between facing sides, straight when centers line up and elbowed otherwise, so align boxes for clean lines. `legend.at` places a key for the styles in use. Keep it to about 16 nodes.
- Charts, timelines, images and photo layouts are not supported. To add one, add its template slide index to `SOURCE_SLIDES` in `scripts/build_deck.py` with a builder function. The builder fills placeholders by their sample text role: `marker`, `subheading`, `source`, `card`, `number` and so on.
