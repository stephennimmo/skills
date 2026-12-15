---
name: mkdocs
description: Material for MkDocs documentation sites. Use when creating or changing an MkDocs site, docs content, mkdocs.yaml, GitHub Pages deploy workflows, docs assets, or organization github.io documentation repositories.
---

Follow the `markdown` skill for page structure and tables.

Do not apply Red Hat branding unless the user asks for it. When they do, follow the `red-hat-branding` skill.

## Stack

- Theme: [Material for MkDocs](https://squidfunk.github.io/mkdocs-material)
- Config file: `mkdocs.yaml` (never `.yml`)
- Dev server: port `8000`, always with `--livereload`
- Python env: `.venv` at the repo root; install with `pip install -r requirements.txt`
- Hosting: GitHub Pages via GitHub Actions
- Org docs repos are named `${organization_name}.github.io` under `~/projects/github/${organization_name}/`

Prefer markdown extensions and Material theme features over custom HTML/JS/CSS for site functionality.

## Creating a Site

Follow [Creating your site](https://squidfunk.github.io/mkdocs-material/creating-your-site) and [Publishing with GitHub Actions](https://squidfunk.github.io/mkdocs-material/publishing-your-site/#with-github-actions).

```shell
ORG=exarep
SITE_DIR=~/projects/github/${ORG}/${ORG}.github.io
mkdir -p ${SITE_DIR} && cd ${SITE_DIR}
git init

cat > .gitignore <<'EOF'
.venv/
site/
.cache/
__pycache__/
*.pyc
EOF

python3 -m venv .venv
source .venv/bin/activate
echo "mkdocs-material" > requirements.txt
pip install -r requirements.txt

mkdocs new .
mv mkdocs.yml mkdocs.yaml
mkdir -p docs/assets/images docs/assets/stylesheets
touch docs/assets/stylesheets/extra.css
```

- Write `.gitignore` before the first `git add` so `.venv/` and `site/` are never committed.
- Replace the generated `mkdocs.yaml` with `templates/mkdocs.yaml`, then add `.github/workflows/ci.yaml` from `templates/ci.yaml` (see below).

Always add a `README.md` covering clone, create the venv, install deps, and start the dev server.

## Local Development

```shell
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdocs serve --livereload
```

Site: http://localhost:8000

## Layout

```
${org}.github.io/
├── docs/
│   ├── assets/                 # site chrome only (images, stylesheets, javascript)
│   │   ├── images/
│   │   └── stylesheets/
│   │       └── extra.css
│   ├── index.md
│   └── ...                     # everything outside assets/ is content
├── .github/workflows/ci.yaml
├── .gitignore
├── mkdocs.yaml
├── README.md
└── requirements.txt
```

- Put images, stylesheets, and javascript under `docs/assets/`. Content pages stay outside that folder.
- The Creating a Site script writes `.gitignore`. Keep `.venv/`, `site/`, `.cache/`, `__pycache__/` and `*.pyc` in it.

## `mkdocs.yaml` Baseline

Copy `templates/mkdocs.yaml` from this skill's folder to the repo root, then adjust `site_*`, `repo_*`, logo, palette and `nav` for the project. Keep its theme features and markdown extensions. The default theme is plain Material, not Red Hat branded.

`docs/assets/stylesheets/extra.css` is for site-specific overrides. Leave it empty unless the project needs custom CSS (including Red Hat branding when requested).

## GitHub Actions Deploy

Copy `templates/ci.yaml` from this skill's folder to `.github/workflows/ci.yaml`. It deploys on push to `main` with `mkdocs gh-deploy --force`, following Material's GitHub Actions guide, and caches `.cache` weekly.

## Writing Docs

- Prefer admonitions, tabs, details, code annotations, and Mermaid fences over custom widgets.

## `requirements.txt`

Keep dependencies in `requirements.txt` (at least `mkdocs-material`). Never `pip install` packages ad hoc without recording them there.
