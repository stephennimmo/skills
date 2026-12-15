#!/usr/bin/env python3
"""Build a presentation from a YAML spec using the Red Hat standard template.

Each slide in the spec names a slide ``type``. The matching example slide is
copied from the template, keeping its design elements, and its placeholders
are filled with the spec's text. The template's example and guidance slides
are removed from the output.

Usage:
    python build_deck.py deck.yaml [-o out.pptx] [-t template.pptx]
"""

import argparse
import copy
import sys
from pathlib import Path

import yaml
from pptx import Presentation
from pptx.oxml.ns import qn

DEFAULT_TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "red-hat-standard-template.pptx"

# Example slide (0-based index in the template) for each slide type.
SOURCE_SLIDES = {
    "title": 9,
    "title_dark": 11,
    "closing": 10,
    "closing_dark": 12,
    "divider": 21,
    "divider_alt": 22,
    "agenda": 25,
    "agenda_columns": 27,
    "bullets": 32,
    "two_column": 34,
    "three_column": 41,
    "stats_lead": 54,  # lead text + 2 stats
    "stats": 55,  # 3 stats
    "quotes": 49,
    "table": 58,
}

R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
SKIP_RELS = ("slideLayout", "notesSlide")


# --------------------------------------------------------------------------
# Slide copying
# --------------------------------------------------------------------------

def clone_slide(prs, src):
    """Append a copy of ``src`` (same layout, shapes, background and images)."""
    new = prs.slides.add_slide(src.slide_layout)
    rid_map = {}
    for rid, rel in src.part.rels.items():
        if any(rel.reltype.endswith(s) for s in SKIP_RELS):
            continue
        if rel.is_external:
            rid_map[rid] = new.part.relate_to(rel.target_ref, rel.reltype, is_external=True)
        else:
            rid_map[rid] = new.part.relate_to(rel.target_part, rel.reltype)

    csld = copy.deepcopy(src._element.find(qn("p:cSld")))
    for el in csld.iter():
        for attr, val in list(el.attrib.items()):
            if attr.startswith("{%s}" % R_NS) and val in rid_map:
                el.set(attr, rid_map[val])
    # Copy into the existing spTree: python-pptx caches the slide's shape
    # collection, so the spTree element itself must stay in place.
    new_csld = new._element.find(qn("p:cSld"))
    sp_tree = new_csld.find(qn("p:spTree"))
    for child in list(sp_tree):
        sp_tree.remove(child)
    for child in csld.find(qn("p:spTree")):
        sp_tree.append(child)
    bg = csld.find(qn("p:bg"))
    if bg is not None:
        new_csld.insert(0, bg)
    return new


def remove_slides(prs, count):
    """Remove the first ``count`` slides (the template's own slides)."""
    sld_id_lst = prs.slides._sldIdLst
    for sld_id in list(sld_id_lst)[:count]:
        prs.part.drop_rel(sld_id.rId)
        sld_id_lst.remove(sld_id)


# --------------------------------------------------------------------------
# Shape helpers
# --------------------------------------------------------------------------

def all_text(shape):
    if shape.has_text_frame:
        return shape.text_frame.text
    if shape.shape_type == 6:  # group
        return " ".join(all_text(s) for s in shape.shapes)
    return ""


def delete(shape):
    el = shape._element
    el.getparent().remove(el)


def overlaps(a, b):
    return not (
        a.left + a.width <= b.left or b.left + b.width <= a.left
        or a.top + a.height <= b.top or b.top + b.height <= a.top
    )


def remove_quick_tips(slide):
    """Remove the teal "Quick tip" guidance callouts and their icons."""
    tips = [s for s in slide.shapes if all_text(s).strip().startswith("Quick tip")]
    for shape in list(slide.shapes):
        if shape in tips:
            continue
        if shape.shape_type == 13 and any(overlaps(shape, t) for t in tips):
            delete(shape)
    for t in tips:
        delete(t)


def classify(shape):
    """Return the role of a placeholder based on the template's sample text."""
    if shape.placeholder_format.idx == 0:
        return "title"
    text = shape.text_frame.text.strip()
    for prefix, role in (
        ("Optional section marker", "marker"),
        ("Optional subhead", "subheading"),
        ("Source:", "source"),
        ("Presenter", "presenter"),
        ("000", "number"),
        ("Body headline", "card"),
        ("“", "quote"),
        ("John Doe", "attribution"),
        ("Agenda", "label"),
        ("Topic", "topics"),
    ):
        if text.startswith(prefix):
            return role
    return "body"


def roles(slide):
    """Map role -> placeholders, each list sorted left-to-right, top-to-bottom."""
    out = {}
    for shape in slide.placeholders:
        out.setdefault(classify(shape), []).append(shape)
    for shapes in out.values():
        shapes.sort(key=lambda s: (s.left, s.top))
    return out


def set_paragraphs(shape, items):
    """Replace the text of ``shape``.

    ``items`` is a list of ``(prototype_index, text)``. Each new paragraph is a
    copy of the shape's original paragraph at ``prototype_index`` so that its
    formatting (bullets, colour, size, spacing) is kept.
    """
    fill_body(shape.text_frame._txBody, items)


def fill_body(body, items):
    protos = body.findall(qn("a:p"))
    for p in protos:
        body.remove(p)
    for idx, text in items:
        p = copy.deepcopy(protos[min(idx, len(protos) - 1)])
        runs = p.findall(qn("a:r"))
        for extra in runs[1:] + p.findall(qn("a:br")) + p.findall(qn("a:fld")):
            p.remove(extra)
        if runs:
            runs[0].find(qn("a:t")).text = str(text)
        else:
            r = p.makeelement(qn("a:r"), {})
            t = r.makeelement(qn("a:t"), {})
            t.text = str(text)
            r.append(t)
            end = p.find(qn("a:endParaRPr"))
            if end is not None:
                end.addprevious(r)
            else:
                p.append(r)
        body.append(p)


def set_lines(shape, text):
    """Set text, keeping the first paragraph's formatting; '\\n' splits lines."""
    set_paragraphs(shape, [(0, line) for line in str(text).split("\n")])


def fill_or_delete(shapes, value, setter=set_lines):
    """Fill the first shape with ``value``; delete all of them if it is empty."""
    for i, shape in enumerate(shapes):
        if i == 0 and value:
            setter(shape, value)
        else:
            delete(shape)


def fill_common(r, spec):
    """Title, section marker, subheading and source, present on most slides."""
    fill_or_delete(r.get("title", []), spec.get("title"))
    fill_or_delete(r.get("marker", []), spec.get("section"))
    fill_or_delete(r.get("subheading", []), spec.get("subtitle"))
    fill_or_delete(
        r.get("source", []), spec.get("source"),
        lambda s, v: set_paragraphs(s, [(0, "Source:")] + [(1, line) for line in str(v).split("\n")]),
    )


def text_and_bullets(spec):
    """Paragraph items for a body with optional intro text and bullets."""
    items = []
    if spec.get("text"):
        items += [(0, line) for line in str(spec["text"]).split("\n")]
    items += [(1, b) for b in spec.get("bullets", [])]
    return items


def card_items(spec):
    items = []
    if spec.get("heading"):
        items.append((0, spec["heading"]))
    if spec.get("text"):
        items.append((1, spec["text"]))
    return items


def need(spec, key, kind):
    if key not in spec:
        sys.exit(f"error: slide type '{kind}' needs '{key}'")
    return spec[key]


# --------------------------------------------------------------------------
# Slide types
# --------------------------------------------------------------------------

def build_title(slide, r, spec):
    pics = sorted((s for s in slide.shapes if s.shape_type == 13), key=lambda s: s.left)
    if pics and not spec.get("product_logo"):
        delete(pics[0])  # product logo, e.g. "Red Hat Enterprise Linux"
    fill_or_delete(r.get("title", []), need(spec, "title", "title"))
    fill_or_delete(r.get("subheading", []), spec.get("subtitle"))
    presenters = spec.get("presenters", [])
    for i, shape in enumerate(r.get("presenter", [])):
        if i < len(presenters):
            p = presenters[i]
            lines = [p] if isinstance(p, str) else [p.get("name", ""), p.get("title", "")]
            set_paragraphs(shape, [(i, l) for i, l in enumerate(lines) if l])
        else:
            delete(shape)


def build_closing(slide, r, spec):
    set_lines(r["title"][0], spec.get("title", "Thank you"))
    if "text" in spec:
        fill_or_delete(r.get("body", []), spec["text"])


def build_divider(slide, r, spec):
    fill_common(r, spec)
    fill_or_delete(r.get("body", []), spec.get("text"))


def agenda_items(items):
    out = []
    for i, item in enumerate(items):
        topic, details = (item, None) if isinstance(item, str) else (item["topic"], item.get("details"))
        out.append((0 if i == 0 else 2, topic))
        if details:
            out.append((1, details))
    return out


def build_agenda(slide, r, spec):
    set_lines(r["label"][0], spec.get("label", "Agenda"))
    set_lines(r["title"][0], spec.get("title", "What we’ll discuss today"))
    set_paragraphs(r["topics"][0], agenda_items(need(spec, "items", "agenda")))


def build_agenda_columns(slide, r, spec):
    set_lines(r["label"][0], spec.get("label", "Agenda"))
    set_lines(r["title"][0], spec.get("title", "What we’ll discuss today"))
    items = need(spec, "items", "agenda_columns")
    half = (len(items) + 1) // 2
    for shape, chunk in zip(r["topics"], (items[:half], items[half:])):
        if chunk:
            set_paragraphs(shape, [(0, t) for t in chunk])
        else:
            delete(shape)


def build_bullets(slide, r, spec):
    fill_common(r, spec)
    set_paragraphs(r["body"][0], text_and_bullets(spec))


def build_two_column(slide, r, spec):
    fill_common(r, spec)
    cols = need(spec, "columns", "two_column")
    for shape, col in zip(r["body"], cols + [{}] * 2):
        items = text_and_bullets(col)
        if items:
            set_paragraphs(shape, items)
        else:
            delete(shape)


def build_three_column(slide, r, spec):
    if not spec.get("icons", True):
        for s in list(slide.shapes):
            if s.shape_type == 13:
                delete(s)
    fill_common(r, spec)
    cols = need(spec, "columns", "three_column")
    for shape, col in zip(r["card"], cols + [{}] * 3):
        items = card_items(col)
        if items:
            set_paragraphs(shape, items)
        else:
            delete(shape)


def build_stats(slide, r, spec):
    fill_common(r, spec)
    if "body" in r:
        fill_or_delete(r["body"], spec.get("text"))
    stats = need(spec, "stats", "stats")
    for num, card, stat in zip(r["number"], r["card"], stats + [None] * 3):
        if stat:
            set_lines(num, stat["value"])
            set_paragraphs(card, card_items(stat))
        else:
            delete(num)
            delete(card)


def build_quotes(slide, r, spec):
    fill_common(r, spec)
    quotes = need(spec, "quotes", "quotes")
    lines = sorted((s for s in slide.shapes if s.shape_type == 9), key=lambda s: s.left)
    for i, (q_shape, a_shape) in enumerate(zip(r["quote"], r["attribution"])):
        if i < len(quotes):
            q = quotes[i]
            set_lines(q_shape, f"“{q['text']}”")
            set_paragraphs(a_shape, card_items({"heading": q.get("name"), "text": q.get("role")}))
        else:
            delete(q_shape)
            delete(a_shape)
            if i < len(lines):
                delete(lines[i])


def resize_table(table, n_rows, n_cols):
    tbl = table._tbl
    grid = tbl.tblGrid
    cols = grid.findall(qn("a:gridCol"))
    if n_cols > len(cols):
        sys.exit(f"error: table supports at most {len(cols)} columns")
    total = sum(int(c.get("w")) for c in cols)
    for c in cols[n_cols:]:
        grid.remove(c)
    for tr in tbl.tr_lst:
        for tc in tr.findall(qn("a:tc"))[n_cols:]:
            tr.remove(tc)
    # Keep the table's overall width: first column (row headers) keeps its
    # share, the rest split the remainder evenly.
    kept = grid.findall(qn("a:gridCol"))
    first = int(kept[0].get("w"))
    for c in kept[1:]:
        c.set("w", str((total - first) // max(1, len(kept) - 1)))
    rows = tbl.tr_lst
    while len(rows) < n_rows:
        rows[-1].addnext(copy.deepcopy(rows[-1]))
        rows = tbl.tr_lst
    for tr in rows[n_rows:]:
        tbl.remove(tr)


def set_cell(cell, text):
    fill_body(cell._tc.txBody, [(0, line) for line in str(text).split("\n")])


def build_table(slide, r, spec):
    fill_common(r, spec)
    header = spec.get("header")
    rows = need(spec, "rows", "table")
    data = ([header] if header else []) + rows
    n_cols = max(len(row) for row in data)
    gf = next(s for s in slide.shapes if s.has_table)
    table = gf.table
    if not header:
        # Drop the template's header row so body styling starts at the top.
        table._tbl.remove(table._tbl.tr_lst[0])
    resize_table(table, len(data), n_cols)
    for row, values in zip(table.rows, data):
        for cell, value in zip(row.cells, list(values) + [""] * n_cols):
            set_cell(cell, value)


BUILDERS = {
    "title": build_title,
    "title_dark": build_title,
    "closing": build_closing,
    "closing_dark": build_closing,
    "divider": build_divider,
    "divider_alt": build_divider,
    "agenda": build_agenda,
    "agenda_columns": build_agenda_columns,
    "bullets": build_bullets,
    "two_column": build_two_column,
    "three_column": build_three_column,
    "stats": build_stats,
    "quotes": build_quotes,
    "table": build_table,
}


# --------------------------------------------------------------------------
# Deck-level settings
# --------------------------------------------------------------------------

def set_master_footer(prs, sample_prefix, value):
    """Update or delete a master text box (confidential designator, version)."""
    for master in prs.slide_masters:
        for shape in list(master.shapes):
            if shape.has_text_frame and shape.text_frame.text.startswith(sample_prefix):
                if value:
                    set_lines(shape, value)
                else:
                    delete(shape)


def build(spec, template, output):
    prs = Presentation(template)
    n_template = len(prs.slides)
    sources = list(prs.slides)

    set_master_footer(prs, "Update confidential designator", spec.get("confidential", ""))
    set_master_footer(prs, "Version number", spec.get("version", ""))

    for n, s in enumerate(spec.get("slides", []), 1):
        kind = s.get("type")
        if kind == "stats" and s.get("text"):
            src_key = "stats_lead"
        else:
            src_key = kind
        if src_key not in SOURCE_SLIDES:
            sys.exit(f"error: slide {n}: unknown type '{kind}'. Choose from: {', '.join(BUILDERS)}")
        slide = clone_slide(prs, sources[SOURCE_SLIDES[src_key]])
        remove_quick_tips(slide)
        BUILDERS[kind](slide, roles(slide), s)
        if s.get("notes"):
            slide.notes_slide.notes_text_frame.text = s["notes"]

    remove_slides(prs, n_template)
    prs.save(output)
    print(f"wrote {output} ({len(prs.slides)} slides)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", type=Path, help="YAML deck specification")
    ap.add_argument("-o", "--output", type=Path, help="output .pptx (default: spec name)")
    ap.add_argument("-t", "--template", type=Path, default=DEFAULT_TEMPLATE)
    args = ap.parse_args()
    if not args.template.is_file():
        sys.exit(
            f"error: template not found: {args.template}\n"
            "Copy the Red Hat standard presentation template there, or pass -t."
        )
    spec = yaml.safe_load(args.spec.read_text())
    build(spec, args.template, args.output or args.spec.with_suffix(".pptx"))


if __name__ == "__main__":
    main()
