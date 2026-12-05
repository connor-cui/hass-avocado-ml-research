#!/usr/bin/env bash
# AI-written (Claude). Commit the working-tree versions of the given paths onto branch `main` and push, WITHOUT
# checking main out (a temporary index is used), so a session working on another branch in this folder is not
# disturbed. Usage, from anywhere inside the repo:
#   scripts/hass_commit.sh "commit message" path [path ...]
set -euo pipefail
msg="$1"; shift
cd "$(git rev-parse --show-toplevel)"
idx="$(mktemp)"; rm -f "$idx"
export GIT_INDEX_FILE="$idx"
trap 'rm -f "$idx"' EXIT
parent="$(git rev-parse refs/heads/main)"
git read-tree "$parent"
git add -A -- "$@"
tree="$(git write-tree)"
if [ "$tree" = "$(git rev-parse "$parent^{tree}")" ]; then echo "hass_commit: nothing changed"; exit 0; fi
commit="$(printf '%s\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n' "$msg" |
  git -c "user.name=David Cui" -c user.email=connor-cui@users.noreply.github.com commit-tree "$tree" -p "$parent")"
git update-ref refs/heads/main "$commit" "$parent"
GIT_TERMINAL_PROMPT=0 git push -q origin main
echo "hass_commit: main -> $(git rev-parse --short "$commit")"
