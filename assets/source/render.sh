#!/bin/sh
# Re-render the README images from the HTML sources in this folder into assets/ (needs Google Chrome; ffmpeg for the GIF).
#   assets/source/render.sh
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/.."
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
render() { # name height
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
    --window-size="960,$2" --screenshot="$OUT/diagram-$1.png" "file://$HERE/diagrams.html?d=$1" 2>/dev/null
  echo "assets/diagram-$1.png"
}
render day 560
render ladder 550
render install 520
render setup 640
# report screenshots: the prototype pages in core/reports/prototypes/, full height at 1280px wide
PROTO="$HERE/../../core/reports/prototypes"
shot() { # prototype name
  TMPH="$(mktemp -d)"
  sed 's#</body>#<script>document.title=Math.ceil(document.documentElement.scrollHeight)</script></body>#' \
    "$PROTO/$1.html" >"$TMPH/page.html"
  H=$("$CHROME" --headless=new --disable-gpu --window-size=1280,800 --dump-dom "file://$TMPH/page.html" 2>/dev/null |
    sed -n 's/.*<title>\([0-9]*\)<\/title>.*/\1/p')
  rm -rf "$TMPH"
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
    --window-size="1280,${H:-1400}" --screenshot="$OUT/$1.png" "file://$PROTO/$1.html" 2>/dev/null
  echo "assets/$1.png"
}
shot day-terminal
shot day-blueprint
shot day-editorial
shot progress-terminal
# three-theme gallery (built from the day-*.png screenshots above)
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files --force-device-scale-factor=2 \
  --window-size=1200,352 --screenshot="$OUT/themes.png" "file://$HERE/themes.html" 2>/dev/null
echo "assets/themes.png"
# hero GIF: three searches on a Christmas tree (needs ffmpeg)
if command -v ffmpeg >/dev/null 2>&1; then
  TMP="$(mktemp -d)"
  N=$("$CHROME" --headless=new --disable-gpu --dump-dom "file://$HERE/tree.html?info=1" 2>/dev/null | sed -n 's/.*<title>\([0-9]*\)<\/title>.*/\1/p')
  i=0
  while [ "$i" -lt "$N" ]; do
    "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 --window-size=960,470 \
      --screenshot="$TMP/f$(printf %03d "$i").png" "file://$HERE/tree.html?f=$i" 2>/dev/null
    i=$((i + 1))
  done
  LAST="f$(printf %03d $((N - 1))).png"
  { echo "file '$LAST'"; echo "duration 1.8"
    for f in $(cd "$TMP" && ls f*.png); do echo "file '$f'"; echo "duration 0.16"; done
    echo "file '$LAST'"; echo "duration 2.6"; echo "file '$LAST'"; } > "$TMP/list.txt"
  (cd "$TMP" && ffmpeg -loglevel error -y -f concat -i list.txt \
    -vf "scale=900:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=none" \
    -loop 0 "$OUT/tree.gif")
  rm -rf "$TMP"
  echo "assets/tree.gif"
fi
