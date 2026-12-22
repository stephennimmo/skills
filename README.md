# skills

Personal [Claude Code](https://claude.com/claude-code) and [Cursor Agent](https://cursor.com) skills for Git, containers, Java, Quarkus, Angular, Ansible, Markdown, Zensical docs sites, Red Hat branding, Red Hat slide decks, OpenShift documentation and OpenShift deployment work. Each folder is one skill, with a `SKILL.md` that the agent loads when the task matches the skill's description. Some skills also have a `templates/` folder of files to copy verbatim into a project, a `scripts/` folder of tools the agent runs, or an `assets/` folder of files those tools read.

## Getting Started

Clone the repository and symlink each skill into the personal skills directories for Claude Code (`~/.claude/skills/`) and the Cursor Agent (`~/.cursor/skills/`):

```shell
git clone git@github.com:stephennimmo/skills.git ~/projects/github/stephennimmo/skills
cd ~/projects/github/stephennimmo/skills
./install.sh
```

Verify the links:

```shell
ls -l ~/.claude/skills ~/.cursor/skills
```

- Because the skills are symlinked, edits in this repository take effect in the next Claude Code or Cursor Agent session without reinstalling.
- Rerun `./install.sh` after adding, renaming or deleting a skill. It links every folder that has a `SKILL.md` and removes links into this repository whose skill no longer exists. It is safe to run again, and `./install.sh --dry-run` shows what it would change.
- It never touches anything else in those directories, and skips (with a message) any existing file or folder that has a skill's name.
- It also enables the repository's pre-commit hook (`git config core.hooksPath .githooks`). The hook runs the skills check and, when [gitleaks](https://github.com/gitleaks/gitleaks) is installed (`sudo dnf install gitleaks`), scans staged changes for secrets. Bypass it once with `git commit --no-verify`.
- `red-hat-slides` needs the Red Hat standard presentation template, which is not in git. Copy it to `red-hat-slides/assets/red-hat-standard-template.pptx` after cloning.
- Leave `~/.claude/skills/synced/` (managed by claude.ai) and `~/.cursor/skills-cursor/` (Cursor's built-in skills) alone. Skill names here must not clash with anything in those folders.

## Skills

| Skill              | Covers                                                                                                                                                               |
| :---               | :---                                                                                                                                                                 |
| `angular`          | Angular conventions: zoneless signals, ng-bootstrap, `inject()`, generator suffixes, OIDC via angular-auth-oidc-client, Vitest                                       |
| `ansible`          | Ansible conventions: FQCN modules, `pb-` playbook prefix, roles, inventories, Vault secrets, `ansible-lint`, Podman modules, `ansible.cfg` template                  |
| `containers`       | Container conventions: Podman, `Containerfile`/`.containerignore` naming, Red Hat Hardened Images, UID 65532, exec-form `ENTRYPOINT`                                 |
| `git`              | Repo hygiene: commit and push only when asked, always on `main`, secret scan, README upkeep, `.gitignore` first, `.yaml` naming                                      |
| `java`             | Java conventions: Java 25 LTS, `./mvnw`, records, `Optional`, constructor injection, validation, JBoss Logging, exceptions, `.editorconfig`, test naming             |
| `markdown`         | Markdown conventions: summary-then-commands structure, aligned tables with alignment colons                                                                          |
| `openshift`        | OpenShift Solution Architect answers: OpenShift 5 by default, grounded in the Red Hat documentation MCP server, then the web                                         |
| `openshift-deploy` | OpenShift deployment: Kustomize base and dev/test/prod overlays, Route, health probes, config and secrets, Argo CD Applications, image promotion                     |
| `quarkus`          | Quarkus projects: creation, extensions, health, `/api` REST root, profiles, dev services, Panache, Flyway/PostgreSQL, test data, Containerfile templates             |
| `quarkus-quinoa`   | Quarkus + Angular via Quinoa: UI in `src/main/webui`, `/api` REST root for SPA routing, dev Keycloak realm, UI routing tests                                         |
| `quarkus-rest`     | Quarkus REST APIs: Resource/Service/Repository layering, records, paging, `ErrorResponse` mappers, OpenAPI, `@RolesAllowed`, tested templates                        |
| `red-hat-branding` | Red Hat brand standards: core palette, color families, information colors, typography, links; docs and Angular overlays only when requested                          |
| `red-hat-slides`   | PowerPoint decks from the Red Hat standard template: YAML deck spec, bundled build script, slide types, editable architecture diagrams, content limits, visual check |
| `zensical`         | Documentation sites: Zensical with classic Material theme, `zensical.toml`, `.venv`, assets, GitHub Pages deploy, MkDocs migration                                   |

## Details

### How the skills fit together

Skills build on each other and reference each other by name instead of repeating rules:

```
java ──► quarkus ──► quarkus-rest
              │            │
              ▼            ▼
          quarkus-quinoa ◄─┘
              ▲
              │
           angular ┄ (optional, when asked) ─► red-hat-branding

markdown ──► zensical
                  ┊ (optional, when asked)
         red-hat-branding

red-hat-slides ──► red-hat-branding (colors for custom content)

ansible          (references markdown for docs, containers for Podman)

containers ◄── quarkus, ansible

git              (base for every repo; quarkus, ansible, angular and markdown defer to it)

openshift        (uses the Red Hat documentation MCP server)
    ▲
    ┊ (for anything beyond app deployment)
openshift-deploy (deploys images from containers, configured by quarkus)
```

- `git` applies to every repository. It owns when to commit and push (only when explicitly asked), branching (always on `main` unless told otherwise), secrets, README upkeep, `.gitignore`, `.yaml` naming and commit messages, and other skills point to it instead of repeating those rules.
- `java` applies to all Java code.
- `quarkus` builds on `java` and `containers` and owns project-wide rules: configuration, persistence, testing setup and the JVM/native Containerfile templates.
- `quarkus-rest` builds on `java` and `quarkus` and owns the REST layering, security and endpoint tests.
- `angular` stands on its own for any Angular code. Apps are not Red Hat branded by default.
- `quarkus-quinoa` combines `quarkus`, `quarkus-rest` and `angular` for a Quarkus project that serves an Angular UI.
- `markdown` applies to all Markdown writing.
- `zensical` builds on `markdown` and owns Zensical docs sites (the successor to Material for MkDocs), the `zensical.toml` and deploy workflow templates, and assets. Sites are not Red Hat branded by default.
- `red-hat-branding` owns Red Hat colors, typography and brand CSS. Apply it only when the user asks (including overlaying a Zensical docs site or Angular app).
- `red-hat-slides` owns building PowerPoint decks from the Red Hat standard template with its bundled script, and defers to `red-hat-branding` for colors in custom content. The template `.pptx` is gitignored because this repository is public, so copy it into `red-hat-slides/assets/red-hat-standard-template.pptx` after cloning.
- `containers` owns Podman, `Containerfile` and `.containerignore` naming, and Red Hat Hardened Image rules. `quarkus` and `ansible` build on it.
- `ansible` owns Ansible project scaffolding, playbook/role conventions, FQCN usage, Vault secrets, linting, and Podman container modules. It follows `markdown` for documentation and `containers` for images.
- `openshift-deploy` owns the `deploy/` Kustomize layout, Argo CD Applications, cluster-side config and secrets, and release promotion. It follows `containers` for the image and `quarkus` for health checks and `%prod` settings, and points to `openshift` for other OpenShift questions.
- `openshift` stands on its own. It defaults to OpenShift 5 and answers from official Red Hat docs through the Red Hat documentation MCP server (`red-hat-documentation`), which must be configured in Claude Code or Cursor.

### Adding a skill

1. Create a folder named after the skill.
2. Add a `SKILL.md` with `name` and `description` frontmatter. Write the description so it says when the skill should be used, since the agent relies on it to decide when to load the skill.
3. Run `./install.sh`, and add the skill to the Skills table above.
4. Put long, copy-as-is files (Containerfiles, config files, CI workflows) in the skill's `templates/` folder and point to them from `SKILL.md`, instead of inlining them. Put scripts the agent runs in `scripts/` (pin their dependencies in `scripts/requirements.txt`) and files they read in `assets/`. Gitignore any asset that must not be public.
5. Keep each rule in exactly one skill. When skills build on each other, reference the other skill by name (for example, `quarkus-rest` says to follow `java` and `quarkus`) instead of copying its rules.
6. The pre-commit hook runs the checks on every commit. To run them by hand:

   ```shell
   python3 .github/scripts/check_skills.py
   ```

   It verifies that each frontmatter `name` matches its folder and is lowercase-hyphenated (64 characters max), descriptions are not empty and stay within 1024 characters, every GitHub Action uses one version across workflows and templates, every `` `name` skill `` reference and `templates/` file exists, every skill is in the table above, and Markdown tables are aligned. Add `--fix` to realign Markdown tables in place first. The `check` GitHub Actions workflow runs it on every push to `main`.
