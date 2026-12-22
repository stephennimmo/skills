---
name: zensical
description: Documentation sites built with Zensical (the successor to Material for MkDocs) using the classic Material theme, from a zensical.toml. Use whenever the user asks for a documentation site, docs site or docs, and when creating or changing a docs site, docs content, zensical.toml, GitHub Pages deploy workflows, docs assets, organization github.io documentation repositories, or migrating an MkDocs / Material for MkDocs site (mkdocs.yml) to Zensical.
---

When the user asks for a documentation site, build a Zensical site with the classic Material look using this skill. Don't offer MkDocs, Docusaurus or another generator unless they ask for one by name.

Follow the `markdown` skill for page structure and tables.

Do not apply Red Hat branding unless the user asks for it. When they do, follow the `red-hat-branding` skill.

## Stack

- Site generator: [Zensical](https://zensical.org/), built by the Material for MkDocs team. Material for MkDocs reaches end of life on **May 5, 2027**, so never start new sites on MkDocs.
- Theme: `variant = "classic"` in `[project.theme]`, which gives the Material for MkDocs look. Keep it unless the user asks for the newer `modern` variant.
- Config file: `zensical.toml` at the repo root. Every setting lives under `[project]` (theme under `[project.theme]`, extensions under `[project.markdown_extensions]`).
- Dev server: `zensical serve` on port `8000` (live reload is built in)
- Python env: `.venv` at the repo root; install with `pip install -r requirements.txt`
- Hosting: GitHub Pages, deployed by GitHub Actions with `actions/deploy-pages`
- Org docs repos are named `${organization_name}.github.io` under `~/projects/github/${organization_name}/`

Prefer markdown extensions and theme features over custom HTML/JS/CSS for site functionality. Search is built in; don't add a search plugin.

## Creating a Site

```shell
ORG=example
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
echo "zensical" > requirements.txt
pip install -r requirements.txt

mkdir -p docs/assets/images docs/assets/stylesheets .github/workflows
echo '# Home' > docs/index.md
touch docs/assets/stylesheets/extra.css
# Copy templates/zensical.toml to ./zensical.toml and templates/ci.yaml to .github/workflows/ci.yaml.
zensical build --clean
```

- Write `.gitignore` before the first `git add` so `.venv/` and `site/` are never committed.
- Don't run `zensical new`; it writes sample pages and a `.github/workflows/docs.yml` that don't follow these conventions. Start from `templates/zensical.toml` instead.
- Add the logo at `docs/assets/images/logo.png`, or remove the `logo` and `favicon` lines from `zensical.toml`.
- In the GitHub repository settings, set **Pages → Source** to **GitHub Actions**.

Always add a `README.md` covering clone, create the venv, install deps, and start the dev server.

## Local Development

```shell
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
zensical serve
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
├── README.md
├── requirements.txt
└── zensical.toml
```

- Put images, stylesheets, and javascript under `docs/assets/`. Content pages stay outside that folder.
- The Creating a Site script writes `.gitignore`. Keep `.venv/`, `site/`, `.cache/`, `__pycache__/` and `*.pyc` in it.

## `zensical.toml` Baseline

Copy `templates/zensical.toml` from this skill's folder to the repo root, then adjust `site_*`, `repo_*`, logo, palette and `nav` for the project. Keep its theme features and markdown extensions. Keep `variant = "classic"`. The default theme is plain Material, not Red Hat branded.

- `nav` is an array of inline tables: `{ "Section" = [ { "Page" = "section/page.md" } ] }`.
- Extension options use dotted keys (`toc.permalink = true`); an extension with no options is `name = {}`.
- Run `zensical build --clean --strict` to fail on broken links and other warnings.

`docs/assets/stylesheets/extra.css` is for site-specific overrides. Leave it empty unless the project needs custom CSS (including Red Hat branding when requested).

## GitHub Actions Deploy

Copy `templates/ci.yaml` from this skill's folder to `.github/workflows/ci.yaml`. On push to `main` it runs `zensical build --clean` and publishes `site/` with `actions/upload-pages-artifact` and `actions/deploy-pages`. It needs **Pages → Source** set to **GitHub Actions**; it does not push a `gh-pages` branch.

## Migrating an MkDocs Site

Migrate an existing MkDocs / Material for MkDocs site when you are already changing it, not as a separate task unless the user asks:

1. In `requirements.txt`, replace `mkdocs` and `mkdocs-material` (and any MkDocs plugins) with `zensical`, then reinstall into `.venv`.
2. Convert `mkdocs.yml` / `mkdocs.yaml` to `zensical.toml`: top-level keys go under `[project]`, `theme:` under `[project.theme]`, `palette:` entries become `[[project.theme.palette]]`, and `markdown_extensions:` under `[project.markdown_extensions]`. Python tags like `!!python/name:pymdownx.superfences.fence_code_format` become plain strings. Use `templates/zensical.toml` as the reference, then delete the old YAML file.
3. Drop the `search` plugin (built in). For any other plugin, check whether Zensical supports it; if not, tell the user what is lost before removing it.
4. Run `zensical build --clean --strict` and `zensical serve`, and compare the site with the old one.
5. Replace the old deploy workflow with `templates/ci.yaml`, set **Pages → Source** to **GitHub Actions**, then delete the old `gh-pages` branch once the new deploy works.
6. Update the README's local development commands (`mkdocs serve` → `zensical serve`).

## Writing Docs

- Prefer admonitions, tabs, details, code annotations, and Mermaid fences over custom widgets.

## `requirements.txt`

Keep dependencies in `requirements.txt` (at least `zensical`). Never `pip install` packages ad hoc without recording them there.
