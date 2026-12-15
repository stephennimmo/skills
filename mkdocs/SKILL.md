---
name: mkdocs
description: Documentation sites built with Zensical (the successor to Material for MkDocs) from an mkdocs.yaml. Use when creating or changing a docs site, docs content, mkdocs.yaml, GitHub Pages deploy workflows, docs assets, organization github.io documentation repositories, or migrating a Material for MkDocs site to Zensical.
---

Follow the `markdown` skill for page structure and tables.

Do not apply Red Hat branding unless the user asks for it. When they do, follow the `red-hat-branding` skill.

## Stack

- Site generator: [Zensical](https://zensical.org/), built by the Material for MkDocs team. Material for MkDocs reaches end of life on **May 5, 2027**, so don't start new sites on it.
- Config file: `mkdocs.yaml` (never `.yml`). Zensical reads it directly; don't convert it to `zensical.toml`.
- Dev server: `zensical serve` on port `8000` (live reload is built in)
- Python env: `.venv` at the repo root; install with `pip install -r requirements.txt`
- Hosting: GitHub Pages, deployed by GitHub Actions with `actions/deploy-pages`
- Org docs repos are named `${organization_name}.github.io` under `~/projects/github/${organization_name}/`

Prefer markdown extensions and theme features over custom HTML/JS/CSS for site functionality. Zensical supports the Material theme settings and Python Markdown extensions; check [MkDocs compatibility](https://zensical.org/docs/compatibility/mkdocs/) before adding a plugin.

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
# Copy templates/mkdocs.yaml to ./mkdocs.yaml and templates/ci.yaml to .github/workflows/ci.yaml.
zensical build --clean
```

- Write `.gitignore` before the first `git add` so `.venv/` and `site/` are never committed.
- Don't run `zensical new`; it writes a `zensical.toml`. Start from `templates/mkdocs.yaml` instead.
- Add the logo at `docs/assets/images/logo.png`, or remove the `logo` and `favicon` lines from `mkdocs.yaml`.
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
├── mkdocs.yaml
├── README.md
└── requirements.txt
```

- Put images, stylesheets, and javascript under `docs/assets/`. Content pages stay outside that folder.
- The Creating a Site script writes `.gitignore`. Keep `.venv/`, `site/`, `.cache/`, `__pycache__/` and `*.pyc` in it.

## `mkdocs.yaml` Baseline

Copy `templates/mkdocs.yaml` from this skill's folder to the repo root, then adjust `site_*`, `repo_*`, logo, palette and `nav` for the project. Keep its theme features and markdown extensions. The default theme is plain (`theme.name: material`, which Zensical renders), not Red Hat branded.

`docs/assets/stylesheets/extra.css` is for site-specific overrides. Leave it empty unless the project needs custom CSS (including Red Hat branding when requested).

## GitHub Actions Deploy

Copy `templates/ci.yaml` from this skill's folder to `.github/workflows/ci.yaml`. On push to `main` it runs `zensical build --clean` and publishes `site/` with `actions/upload-pages-artifact` and `actions/deploy-pages`, following [Zensical's publishing guide](https://zensical.org/docs/publish-your-site/). It needs **Pages → Source** set to **GitHub Actions**; it does not push a `gh-pages` branch.

## Migrating a Material for MkDocs Site

Migrate an existing site when you are already changing it, not as a separate task unless the user asks:

1. In `requirements.txt`, replace `mkdocs-material` with `zensical`, then reinstall into `.venv`.
2. Run `zensical build --clean` and `zensical serve`, and compare the site with the old one. Keep `mkdocs.yaml` as it is.
3. Check every plugin in `mkdocs.yaml` against [Zensical's plugin support](https://zensical.org/docs/compatibility/mkdocs/) and its list of unsupported settings.
4. Replace `.github/workflows/ci.yaml` with `templates/ci.yaml`, set **Pages → Source** to **GitHub Actions**, then delete the old `gh-pages` branch once the new deploy works.
5. Update the README's local development commands.

## Writing Docs

- Prefer admonitions, tabs, details, code annotations, and Mermaid fences over custom widgets.

## `requirements.txt`

Keep dependencies in `requirements.txt` (at least `zensical`). Never `pip install` packages ad hoc without recording them there.
