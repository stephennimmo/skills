#!/usr/bin/env python3
"""Validate the skills repository.

Checks:
  - every skill folder has a SKILL.md whose frontmatter `name` matches the
    folder and whose `description` is not empty
  - every "`<name>` skill" reference points to a skill that exists
  - every templates/<path> mentioned in a SKILL.md exists, and every file under a
    skill's templates/ folder is mentioned in its SKILL.md (by name, by path, or
    by its templates/<folder>/)
  - frontmatter names are lowercase-hyphenated and at most 64 characters, and
    descriptions are at most 1024 characters (Agent Skills limits)
  - every GitHub Action is pinned to the same version everywhere in the repo
    (templates and workflows)
  - every skill is listed in the README skills table
  - Markdown tables (outside code fences) have aligned rows and use only
    :---, :---: or ---: separator cells

Usage: python3 .github/scripts/check_skills.py [--fix] [repo_root]

  --fix  realign Markdown tables in place before checking
"""

import re
import sys
from pathlib import Path

SEPARATOR_CELL = re.compile(r"^(:---|:---:|---:)$")
SKILL_REF = re.compile(r"`([a-z0-9-]+)` skill")
NAME_FORMAT = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_NAME = 64
MAX_DESCRIPTION = 1024
ACTION_USE = re.compile(r"uses:\s*([\w.-]+/[\w./-]+)@([\w.-]+)")
TEMPLATE_REF = re.compile(r"templates/([A-Za-z0-9._/-]+)")


def parse_frontmatter(text):
    """Return a dict of top-level frontmatter keys (supports `key: value` and folded `key: >-`)."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None
    fields, key = {}, None
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        match = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if match:
            key, value = match.group(1), match.group(2).strip()
            fields[key] = "" if value in (">", ">-", "|", "|-") else value
        elif key and line.startswith((" ", "\t")):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return None


def fix_tables(path):
    """Realign every Markdown table (outside code fences) in place."""
    lines = path.read_text(encoding="utf-8").split("\n")
    out, i, in_fence = [], 0, False
    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        if not in_fence and line.startswith("|"):
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in lines[i:j]]
            columns = max(len(r) for r in rows)
            rows = [r + [""] * (columns - len(r)) for r in rows]
            widths = [max(len(r[k]) for r in rows) for k in range(columns)]
            out += ["| " + " | ".join(c.ljust(widths[k]) for k, c in enumerate(r)) + " |" for r in rows]
            i = j
            continue
        out.append(line)
        i += 1
    fixed = "\n".join(out)
    if fixed != "\n".join(lines):
        path.write_text(fixed, encoding="utf-8")


def check_tables(path, label, errors):
    in_fence, table = False, []

    def flush():
        if not table:
            return
        widths = {len(line) for _, line in table}
        if len(widths) > 1:
            first = table[0][0]
            errors.append(f"{label}:{first}: table rows are not aligned (row widths {sorted(widths)})")
        if len(table) > 1:
            lineno, sep = table[1]
            cells = [c.strip() for c in sep.strip().strip("|").split("|")]
            if not all(SEPARATOR_CELL.match(c) for c in cells):
                errors.append(f"{label}:{lineno}: separator cells must be :---, :---: or ---:")
        table.clear()

    for lineno, line in enumerate(path.read_text(encoding="utf-8").split("\n"), start=1):
        if line.lstrip().startswith("```"):
            flush()
            in_fence = not in_fence
            continue
        if not in_fence and line.startswith("|"):
            table.append((lineno, line.rstrip()))
        else:
            flush()
    flush()


def main(root, fix=False):
    errors = []
    skills = sorted(
        d for d in root.iterdir() if d.is_dir() and not d.name.startswith(".")
    )
    names = {d.name for d in skills}

    for skill in skills:
        skill_md = skill / "SKILL.md"
        rel = skill_md.relative_to(root)
        if not skill_md.is_file():
            errors.append(f"{skill.name}/: missing SKILL.md")
            continue
        text = skill_md.read_text(encoding="utf-8")
        front = parse_frontmatter(text)
        if front is None:
            errors.append(f"{rel}: missing or unterminated frontmatter")
        else:
            if front.get("name") != skill.name:
                errors.append(f"{rel}: frontmatter name {front.get('name')!r} does not match folder {skill.name!r}")
            name = front.get("name") or ""
            if not NAME_FORMAT.match(name) or len(name) > MAX_NAME:
                errors.append(f"{rel}: frontmatter name {name!r} must be lowercase-hyphenated, at most {MAX_NAME} characters")
            description = front.get("description") or ""
            if not description:
                errors.append(f"{rel}: frontmatter description is empty")
            elif len(description) > MAX_DESCRIPTION:
                errors.append(f"{rel}: frontmatter description is {len(description)} characters (max {MAX_DESCRIPTION})")

        for ref in sorted(set(SKILL_REF.findall(text))):
            if ref not in names:
                errors.append(f"{rel}: references unknown skill `{ref}`")

        templates = skill / "templates"
        for ref in sorted(set(r.rstrip(".") for r in TEMPLATE_REF.findall(text))):
            if not (templates / ref).exists():
                errors.append(f"{rel}: references missing template templates/{ref}")
        if templates.is_dir():
            for template in sorted(p for p in templates.rglob("*") if p.is_file()):
                inner = template.relative_to(templates)
                folder = f"templates/{inner.parent.as_posix()}/" if inner.parent != Path(".") else None
                mentioned = (
                    f"`{template.name}`" in text
                    or f"templates/{inner.as_posix()}" in text
                    or (folder is not None and folder in text)
                )
                if not mentioned:
                    errors.append(f"{template.relative_to(root)}: not mentioned in {skill.name}/SKILL.md")

    action_versions = {}
    for workflow in sorted(list(root.rglob("*.yaml")) + list(root.rglob("*.yml"))):
        if ".git" in workflow.parts:
            continue
        for lineno, line in enumerate(workflow.read_text(encoding="utf-8").split("\n"), start=1):
            for action, version in ACTION_USE.findall(line):
                action_versions.setdefault(action, {}).setdefault(version, []).append(f"{workflow.relative_to(root)}:{lineno}")
    for action, versions in sorted(action_versions.items()):
        if len(versions) > 1:
            where = "; ".join(f"@{v} in {', '.join(locs)}" for v, locs in sorted(versions.items()))
            errors.append(f"GitHub Action {action} is pinned to different versions: {where}")

    readme = root / "README.md"
    readme_text = readme.read_text(encoding="utf-8") if readme.is_file() else ""
    for name in sorted(names):
        if f"| `{name}` " not in readme_text:
            errors.append(f"README.md: skill `{name}` is missing from the skills table")

    for md in sorted(root.rglob("*.md")):
        if ".git" in md.parts:
            continue
        if fix:
            fix_tables(md)
        check_tables(md, md.relative_to(root), errors)

    for error in errors:
        print(f"ERROR {error}")
    print(f"{len(skills)} skills checked, {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--fix"]
    sys.exit(main(Path(args[0] if args else ".").resolve(), fix="--fix" in sys.argv[1:]))
