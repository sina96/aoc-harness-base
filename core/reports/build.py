#!/usr/bin/env python3
"""Render an AoC Coach report: data JSON + template + renderer + theme -> one self-contained HTML file.

Usage:
  build.py day|progress DATA.json OUT.html [--theme NAME | --theme-file PATH.css]

Themes live in themes/<NAME>.css. A user override (e.g. .coach/theme.css) can be passed with --theme-file.
Python 3 stdlib only.
"""

import argparse
import datetime
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent


def render(kind: str, data: dict, theme_css: str) -> str:
    template = (HERE / "template" / f"{kind}.html").read_text(encoding="utf-8")
    js = (HERE / "render" / f"{kind}.js").read_text(encoding="utf-8")
    # Keep the JSON safe inside <script>: no "</" sequences can close the tag.
    data_json = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    meta = data.get("meta", {})
    title = (
        f"Day {meta.get('day', '?'):0>2} · {meta.get('title', 'AoC Coach')}"
        if kind == "day"
        else meta.get("title", "Advent of Code progress")
    )
    out = template
    for key, val in (
        ("{{THEME_CSS}}", theme_css),
        ("{{RENDER_JS}}", js),
        ("{{DATA_JSON}}", data_json),
        ("{{TITLE}}", title.replace("<", "&lt;")),
    ):
        out = out.replace(key, val)
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("kind", choices=["day", "progress"])
    p.add_argument("data")
    p.add_argument("out")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--theme", default="terminal")
    g.add_argument("--theme-file")
    a = p.parse_args(argv)
    theme_path = pathlib.Path(a.theme_file) if a.theme_file else HERE / "themes" / f"{a.theme}.css"
    if not theme_path.is_file():
        print(f"theme not found: {theme_path}", file=sys.stderr)
        return 2
    data = json.loads(pathlib.Path(a.data).read_text(encoding="utf-8"))
    data.setdefault("meta", {}).setdefault("generated", datetime.date.today().isoformat())
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(a.kind, data, theme_path.read_text(encoding="utf-8")), encoding="utf-8")
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
