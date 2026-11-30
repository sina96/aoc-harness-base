#!/bin/sh
# Install AoC Coach into an Advent of Code repo, from a clone or straight from GitHub.
#
#   curl -fsSL https://raw.githubusercontent.com/sina96/aoc-harness-base/main/install.sh | sh -s -- --target path/to/your-aoc-repo --lang go
#   ./install.sh --target path/to/your-aoc-repo --lang go   # from a clone
#   --target defaults to the current folder
#   ./install.sh --help
#
# Environment:
#   AOC_COACH_REPO     GitHub repo to download from (default below)
#   AOC_COACH_REF      branch or tag to install (default: main), e.g. v0.1.0
#   AOC_COACH_TARBALL  full tarball URL, overriding the two above (e.g. a fork or a file:// test archive)
#   PYTHON             Python 3.11+ interpreter (default: python3)
set -e

DEFAULT_REPO="sina96/aoc-harness-base"
REPO="${AOC_COACH_REPO:-$DEFAULT_REPO}"
REF="${AOC_COACH_REF:-main}"
PY="${PYTHON:-python3}"

if ! command -v "$PY" >/dev/null 2>&1; then
  echo "AoC Coach needs Python 3.11+ (stdlib only). Install it, e.g. 'brew install python' or 'uv python install', and re-run." >&2
  exit 1
fi
if ! "$PY" -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
  echo "AoC Coach needs Python 3.11+ (found $("$PY" -V 2>&1)). Set PYTHON=/path/to/python3.11+ or upgrade." >&2
  exit 1
fi

# 1. Running from a clone: use the files next to this script.
# (Piped into `sh`, $0 is the shell's name rather than this file, so a clone in the current folder doesn't count.)
HERE=""
if [ "$(basename "$0")" = "install.sh" ] && [ -f "$0" ]; then HERE="$(cd "$(dirname "$0")" && pwd)"; fi
if [ -n "$HERE" ] && [ -f "$HERE/install.py" ] && [ -d "$HERE/core" ]; then
  BASE="$HERE"
  SOURCE="local:$BASE"
else
  # 2. Piped from curl: download the repo as a tarball into a cache folder.
  URL="${AOC_COACH_TARBALL:-https://codeload.github.com/$REPO/tar.gz/$REF}"
  CACHE="${XDG_CACHE_HOME:-$HOME/.cache}/aoc-harness-base"
  BASE="$CACHE/$(printf '%s' "$URL" | cksum | cut -d' ' -f1)"
  TMP="$(mktemp -d)"
  trap 'rm -rf "$TMP"' EXIT
  if [ -t 1 ] && [ -z "${NO_COLOR:-}" ] && [ "${TERM:-}" != dumb ]; then
    printf '\033[2mDownloading AoC Coach (%s)…\033[0m\n' "$URL"
  else
    echo "Downloading AoC Coach ($URL)…"
  fi
  if command -v curl >/dev/null 2>&1; then curl -fsSL "$URL" -o "$TMP/base.tgz"
  elif command -v wget >/dev/null 2>&1; then wget -qO "$TMP/base.tgz" "$URL"
  else echo "Need curl or wget to download AoC Coach." >&2; exit 1; fi
  mkdir -p "$TMP/x" && tar -xzf "$TMP/base.tgz" -C "$TMP/x" --strip-components=1
  rm -rf "$BASE" && mkdir -p "$CACHE" && mv "$TMP/x" "$BASE"
  if [ -n "$AOC_COACH_TARBALL" ]; then SOURCE="tarball:$AOC_COACH_TARBALL"; else SOURCE="github:$REPO@$REF"; fi
fi

# When piped from curl, stdin is the script itself: read answers from the terminal instead.
if [ ! -t 0 ] && (: </dev/tty) 2>/dev/null; then
  exec "$PY" "$BASE/install.py" --source "$SOURCE" "$@" </dev/tty
fi
exec "$PY" "$BASE/install.py" --source "$SOURCE" "$@"
