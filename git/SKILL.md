---
name: git
description: Repository hygiene and commit conventions. Use before any git commit, when initializing a repository, or when writing commit messages or .gitignore files. Owns the cross-cutting rules other skills defer to — no secrets in git, keeping the README in sync, and .yaml file naming.
---

## Branching

- Commit and push directly to `main` by default. Do not create feature branches or pull requests unless the user asks for them.

## Before Every Commit

1. Scan the staged changes for secrets with [gitleaks](https://github.com/gitleaks/gitleaks), and fix every finding before committing:
   ```shell
   gitleaks git --pre-commit --staged --redact
   ```
   If gitleaks is not installed, tell the user, then review `git diff --staged` for secrets by hand. Never skip the check.
2. Update the README and any other docs the change affects. Follow the `markdown` skill for how to write them.
3. Run the project's tests and linters (for example `./mvnw verify`, `ng test`, `ansible-lint`). Commit only when they pass.

## Secrets

- Never put passwords, keys, tokens or client secrets in the repository, including test fixtures, sample configs and commit messages. Each stack skill says where secrets come from instead (environment variables in Quarkus `%prod`, Ansible Vault).
- Exception: well-known throwaway credentials for local dev services (for example the `alice`/`alice` and `bob`/`bob` users in a dev Keycloak realm) may be committed, as long as they only work against a local container and never against a real system.
- Add local secret files (`.env`, vault password files) to `.gitignore`.
- If a secret has already been committed, tell the user right away that it must be rotated. Rewriting history does not make a pushed secret safe.

## New Repositories

- Write `.gitignore` before the first `git add`. Each stack skill's init script lists its entries.
- Git does not track empty folders. Seed each scaffolded folder with the starter file it needs instead of leaving it empty.

## File Naming

- YAML files end in `.yaml`, never `.yml`. Rename tool-generated `.yml` files, unless the tool only accepts `.yml`.

## Commit Messages

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat(customer): add edit endpoint

PUT /api/v1/customers/{customerId} so the UI can update names
without recreating records.
```

- Format: `type(scope): summary`. The scope is optional.
- Types: `feat`, `fix`, `docs`, `refactor`, `test`, `build`, `ci`, `chore`.
- Summary: imperative, lowercase, no trailing period, 72 characters or fewer.
- Body: explain why, not what. Wrap at 72 characters.
- Breaking changes: add `!` after the type (`feat!:`) and a `BREAKING CHANGE:` footer.
- One logical change per commit.
