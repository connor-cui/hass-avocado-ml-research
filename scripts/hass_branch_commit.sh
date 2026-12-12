#!/usr/bin/env bash
# AI-written (Claude). Same as hass_commit.sh, but for any branch: commit the working-tree versions of the given
# paths onto <branch> and push, WITHOUT checking it out (temporary index), so the session holding the shared
# working tree on another branch is not disturbed. The branch must already exist locally.
# Usage: scripts/hass_branch_commit.sh <branch> "commit message" path [path ...]
set -euo pipefail
branch="$1"; msg="$2"; shift 2
cd "$(git rev-parse --show-toplevel)"
idx="$(mktemp)"; rm -f "$idx"
export GIT_INDEX_FILE="$idx"
trap 'rm -f "$idx"' EXIT
parent="$(git rev-parse "refs/heads/$branch")"
git read-tree "$parent"
git add -A -- "$@"
tree="$(git write-tree)"
if [ "$tree" = "$(git rev-parse "$parent^{tree}")" ]; then echo "hass_branch_commit: nothing changed"; exit 0; fi
commit="$(printf '%s\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n' "$msg" |
  git -c "user.name=David Cui" -c user.email=connor-cui@users.noreply.github.com commit-tree "$tree" -p "$parent")"
git update-ref "refs/heads/$branch" "$commit" "$parent"
GIT_TERMINAL_PROMPT=0 git push -q -u origin "$branch"
echo "hass_branch_commit: $branch -> $(git rev-parse --short "$commit")"
