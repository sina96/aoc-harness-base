#!/bin/sh
# Push the rendered README images (assets/*.png, assets/*.gif) to the `assets` branch.
# The README and docs load them from https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/<file>,
# which keeps them out of main and so out of plugin and installer downloads.
#   assets/source/render.sh && assets/source/publish.sh
set -e
REPO="$(git rev-parse --show-toplevel)"
cd "$REPO"
TMP="$(mktemp -d)"
trap 'git worktree remove --force "$TMP" 2>/dev/null; rm -rf "$TMP"' EXIT
git fetch origin assets 2>/dev/null || true
if git rev-parse --verify -q origin/assets >/dev/null; then
  git worktree add -q -B assets "$TMP" origin/assets
else
  git worktree add -q --orphan -b assets "$TMP"   # git 2.42 or newer
fi
rm -f "$TMP"/*.png "$TMP"/*.gif
cp assets/*.png assets/*.gif "$TMP"/
printf '# README images\n\nRendered from `assets/source/` on main by `render.sh`, pushed here by `publish.sh`.\n' > "$TMP/README.md"
git -C "$TMP" add -A
if git -C "$TMP" diff --cached --quiet; then
  echo "assets branch is already up to date"
else
  git -C "$TMP" commit -q -m "Update README images"
  git -C "$TMP" push -q origin assets
  echo "pushed images to the assets branch"
fi
