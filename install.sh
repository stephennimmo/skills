#!/usr/bin/env bash
# Link every skill in this repository into the Claude Code and Cursor Agent
# personal skills directories, and remove links to skills that no longer exist.
#
# Usage: ./install.sh [--dry-run]
#
# - Links each top-level folder that contains a SKILL.md.
# - Removes symlinks that point into this repository but whose target is gone
#   (for example after a skill is renamed or deleted).
# - Never touches anything else in the target directories.
# - Enables the repository pre-commit hook in .githooks/.
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGETS=("$HOME/.claude/skills" "$HOME/.cursor/skills")
DRY_RUN=false
[[ "${1:-}" == "--dry-run" ]] && DRY_RUN=true

run() {
  if $DRY_RUN; then
    echo "  would run: $*"
  else
    "$@"
  fi
}

for target in "${TARGETS[@]}"; do
  echo "$target"
  run mkdir -p "$target"

  # Link every skill.
  for skill_md in "$REPO"/*/SKILL.md; do
    skill_dir="$(dirname "$skill_md")"
    name="$(basename "$skill_dir")"
    link="$target/$name"
    if [[ -L "$link" && "$(readlink "$link")" == "$skill_dir" ]]; then
      continue
    fi
    if [[ -e "$link" && ! -L "$link" ]]; then
      echo "  skip $name: $link exists and is not a symlink"
      continue
    fi
    echo "  link $name"
    run ln -sfn "$skill_dir" "$link"
  done

  # Remove links into this repository whose skill no longer exists.
  [[ -d "$target" ]] || continue
  for link in "$target"/*; do
    [[ -L "$link" ]] || continue
    dest="$(readlink "$link")"
    [[ "$dest" == "$REPO"/* ]] || continue
    if [[ ! -f "$dest/SKILL.md" ]]; then
      echo "  remove $(basename "$link") (points to missing $dest)"
      run rm "$link"
    fi
  done
done

# Enable this repository's pre-commit hook (skills check + gitleaks).
echo "$REPO"
if [[ "$(git -C "$REPO" config --get core.hooksPath || true)" != ".githooks" ]]; then
  echo "  enable pre-commit hook (.githooks)"
  run git -C "$REPO" config core.hooksPath .githooks
fi
