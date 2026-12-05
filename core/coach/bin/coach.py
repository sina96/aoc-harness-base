#!/usr/bin/env python3
"""AoC Coach command line (Python 3.11+ stdlib only).

Learner commands (agents: these are user-only, the guard blocks them):
  mode coach|old-school            switch mode
  set KEY VALUE                    change a setting in .coach/config.toml (e.g. set examples on)

Agent and learner commands:
  context                          print the one-line coach line
  status                           human-readable status
  day YEAR DAY [--part N]          set the current puzzle
  part N                           set the current part
  hint RUNG [--part N]             record a hint rung given (0-5) for the current day
  solved PART                      record a part as solved (after part 2, also prints what's next)
  next                             is the next day out yet, and has it been started?
  toured                           record that the learner has had the repo tour
  new-day YEAR DAY                 scaffold a day from the language pack (never overwrites)
  report day DATA.json [--theme T] [--out PATH]
                                   render the day breakdown page (default: the day folder)
  report progress [--theme T]      render the progress page
  doctor                           check the toolchain and list global agent config that also loads here
  update [--ref REF]               refresh the coach (vendor: re-install from its source; plugin: how to update)
  rules                            print the coach's rules

Hook entry points:
  session-start --harness H        SessionStart hook (claude|codex)
  prompt --harness H               UserPromptSubmit hook; handles ::commands
  statusline                       Claude Code status line
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(__file__))
import coachlib as lib  # noqa: E402

RUNG_NAMES = ["Clarify", "Nudge", "Name it", "Pseudocode", "Skeleton", "Solution"]


# ---------------------------------------------------------------- state helpers
def current(state):
    c = state.get("current") or {}
    return c.get("year"), c.get("day"), c.get("part") or 1


def day_entry(state, year, day):
    return state["days"].setdefault(lib.day_key(year, day), {"hints": {}, "solved": {}})


AOC_TZ = dt.timezone(dt.timedelta(hours=-5))  # puzzles unlock at midnight US Eastern (EST in December)


def days_in_year(year: int) -> int:
    return 25 if year <= 2024 else 12  # from 2025 on, Advent of Code has 12 days


def next_info(year: int, day: int, now: dt.datetime | None = None) -> str:
    """One line on the day after YEAR/DAY: out or not yet, and whether the repo has files for it."""
    if day >= days_in_year(year):
        return f"next: {year} is complete after day {day}. Older years are all open."
    nd = day + 1
    unlock = dt.datetime(year, 12, nd, tzinfo=AOC_TZ)
    now = now or dt.datetime.now(dt.UTC)
    if now < unlock:
        mins = int((unlock - now).total_seconds() // 60)
        return f"next: {year} day {nd:02d} unlocks in {mins // 60}h {mins % 60:02d}m (midnight US Eastern)."
    folder = day_dir(year, nd)
    started = (lib.ROOT / folder).exists()
    return f"next: {year} day {nd:02d} is out" + (f" and already started in {folder}." if started else ".")


def day_dir(year: int, day: int) -> str:
    """The pack's folder for YEAR/DAY, relative to the repo root."""
    template = lib.load_pack().get("layout", {}).get("day_dir", "{year}/day{day2}")
    return template.format(year=year, day=day, day2=f"{day:02d}")


def day_report_path(year: int, day: int) -> pathlib.Path:
    """Day reports go in DAY_FOLDER/reports/ when the pack gives each day its own folder, else .coach/reports/."""
    name = f"day-{year}-{day:02d}.html"
    template = lib.load_pack().get("layout", {}).get("day_dir", "{year}/day{day2}")
    folder = lib.ROOT / day_dir(year, day)
    if "{day" in template and folder.is_dir():
        return folder / "reports" / name
    return lib.COACH / "reports" / name


def require_day(state):
    y, d, p = current(state)
    if not (y and d):
        sys.exit("No current day. Run: coach.py day YEAR DAY")
    return y, d, p


# ---------------------------------------------------------------- context line
def context_line() -> str:
    state, cfg = lib.load_state(), lib.load_config()
    t = cfg["toggles"]
    y, d, p = current(state)
    where = f"{y} day {int(d):02d} part {p}" if (y and d) else "no day selected"
    hints = ""
    if y and d:
        e = state["days"].get(lib.day_key(y, d), {})
        h = e.get("hints", {}).get(str(p))
        hints = f" · hint used: L{h} {RUNG_NAMES[h]}" if h is not None else " · no hints yet"
        if e.get("solved", {}).get(str(p)):
            hints += " · solved"
    lang = cfg["coach"].get("language", "?")
    on = lambda v: "on" if v is True else "off" if v is False else str(v)  # noqa: E731
    toggles = " ".join(f"{k}={on(v)}" for k, v in t.items())
    return f"AoC Coach: mode={state['mode']} · lang={lang} · {where}{hints} · {toggles}"


def _copy_if_changed(src: pathlib.Path, dst: pathlib.Path) -> None:
    data = src.read_bytes()
    if dst.exists() and dst.read_bytes() == data:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)


def sync_engine() -> None:
    """Plugin mode: mirror the engine's docs, language pack, report kit and launchers into .coach/.

    Skills refer to stable .coach/ paths, so they work the same in plugin and vendor mode, and the
    mirrored files follow plugin updates. The mirrored folders are gitignored.
    """
    if lib.VENDORED or not lib.IN_PROJECT or lib.ENGINE is None:
        return
    eng, coach = lib.ENGINE, lib.COACH
    lang = lib.load_config()["coach"].get("language", "")
    trees = [(eng / "core" / "coach" / "docs", coach / "docs"), (eng / "packs" / lang, coach / "pack")]
    trees += [
        (eng / "core" / "reports" / sub, coach / "lib" / "reports" / sub) for sub in ("template", "render", "themes")
    ]
    for src_dir, dst_dir in trees:
        if src_dir.is_dir() and lang:
            for f in src_dir.rglob("*"):
                if f.is_file() and "__pycache__" not in f.parts and f.name != ".DS_Store":
                    _copy_if_changed(f, dst_dir / f.relative_to(src_dir))
    files = {
        eng / "docs" / "HOWTO.md": coach / "docs" / "HOWTO.md",
        eng / "core" / "reports" / "build.py": coach / "lib" / "reports" / "build.py",
        eng / "core" / "reports" / "prototypes" / "sample-day.json": coach
        / "lib"
        / "reports"
        / "prototypes"
        / "sample-day.json",
    }
    for src, dst in files.items():
        if src.exists():
            _copy_if_changed(src, dst)
    for name in ("coach.py", "guard.py", "fetch.py"):  # launchers keep `python3 .coach/bin/<name>` working
        _copy_if_changed(eng / "core" / "coach" / "launcher.py", coach / "bin" / name)
    rules = (eng / "core" / "AGENTS.md").read_text(encoding="utf-8")
    rules = "\n".join(line for line in rules.splitlines() if "aoc-coach:" not in line).strip() + "\n"
    _copy_if_changed_text(rules, coach / "docs" / "rules.md")
    _copy_if_changed_text(str(eng) + "\n", coach / ".engine")


def _copy_if_changed_text(text: str, dst: pathlib.Path) -> None:
    if dst.exists() and dst.read_text(encoding="utf-8") == text:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(text, encoding="utf-8")


def rules_text() -> str:
    """The coach's rules: the mirrored copy in plugin mode, the AGENTS.md block in vendor mode."""
    mirrored = lib.COACH / "docs" / "rules.md"
    if mirrored.exists():
        return mirrored.read_text(encoding="utf-8")
    agents = lib.ROOT / "AGENTS.md"
    text = agents.read_text(encoding="utf-8") if agents.exists() else ""
    m = re.search(r"aoc-coach:start[^\n]*\n(.*?)<!-- aoc-coach:end", text, re.S)
    return m.group(1).strip() if m else "(no AoC Coach rules found)"


def layout_mapped(cfg: dict) -> bool:
    """False only for an adopted repo whose layout the coach hasn't mapped yet."""
    try:
        man = json.loads((lib.COACH / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return True
    return man.get("mode") != "adopt" or bool(cfg.get("layout", {}).get("mapped"))


OPENS = 'when the learner opens the conversation (a greeting, or "Start AoC Coach" from the installer)'


def session_text() -> str:
    parts = [context_line(), "", "Ladder rules: .coach/docs/ladder.md. Language pack: .coach/pack/."]
    if not lib.VENDORED:
        parts = [rules_text().strip(), "", *parts]
    cfg = lib.load_config()
    prof = lib.COACH / "profile.md"
    mapped = layout_mapped(cfg)
    if not mapped:
        parts += [
            "",
            f"Adopted repo, layout not mapped yet: {OPENS}, say in one line that you'll first "
            "map where their days live (skill coach-setup, step 3), and do it before anything else.",
        ]
    if prof.exists():
        parts += ["", "Learner profile (.coach/profile.md):", prof.read_text(encoding="utf-8")[:2500].strip()]
    else:
        when = "after the layout is mapped," if not mapped else f"{OPENS}, welcome them in one line and"
        parts += [
            "",
            f"No profile yet: {when} start onboarding (skill coach-onboard, fast by default); they can skip it.",
        ]
    gp = pathlib.Path(os.path.expanduser("~/.config/aoc-coach/profile.md"))
    if cfg["coach"].get("global_profile") and gp.exists():
        parts += ["", "Global profile (~/.config/aoc-coach/profile.md):", gp.read_text(encoding="utf-8")[:1500].strip()]
    return "\n".join(parts)


def hook_json(event: str, text: str) -> str:
    return json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}})


# ---------------------------------------------------------------- user commands
def set_mode(mode: str) -> str:
    if mode not in ("coach", "old-school"):
        raise SystemExit("mode must be coach or old-school")
    state = lib.load_state()
    state["mode"] = mode
    lib.save_state(state)
    meaning = {
        "old-school": "the learner writes all puzzle code (agent edits to it are blocked), shares an attempt "
        "before any puzzle hint, and L5 opens only after the part is solved; language help "
        "and tests stay available",
        "coach": "normal coaching: hints at the rung the learner asks for, skeletons/solutions only on request",
    }[mode]
    return f"mode → {mode} ({meaning})"


def parse_value(v: str):
    low = v.lower()
    if low in ("on", "true", "yes"):
        return True
    if low in ("off", "false", "no"):
        return False
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    return v


def toml_value(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    return json.dumps(str(v))


def set_setting(key: str, value: str) -> str:
    val = parse_value(value)
    text = lib.CONFIG.read_text(encoding="utf-8") if lib.CONFIG.exists() else "[coach]\n\n[toggles]\n"
    pat = re.compile(rf"^(\s*{re.escape(key)}\s*=\s*)([^#\n]*?)(\s*(#.*)?)$", re.M)
    if pat.search(text):
        text = pat.sub(lambda m: m.group(1) + toml_value(val) + m.group(3), text, count=1)
    else:
        section = "[toggles]" if key in lib.TOGGLE_DEFAULTS else "[coach]"
        if section not in text:
            text += f"\n{section}\n"
        text = text.replace(section, f"{section}\n{key} = {toml_value(val)}", 1)
    lib.CONFIG.write_text(text, encoding="utf-8")
    return f"{key} → {toml_value(val)}"


def handle_colon(prompt: str) -> str | None:
    """Handle a ::command typed by the learner. Returns a context message, or None if not a command."""
    m = re.match(r"\s*::(\w[\w-]*)\s*(.*)", prompt)
    if not m:
        return None
    cmd, rest = m.group(1).lower(), m.group(2).split()
    try:
        if cmd == "mode" and rest:
            msg = set_mode(rest[0])
        elif cmd == "set" and len(rest) >= 2:
            msg = set_setting(rest[0], " ".join(rest[1:]))
        elif cmd == "day" and rest:
            nums = [int(x) for x in rest[:2]]
            state = lib.load_state()
            y, d = (nums[0], nums[1]) if len(nums) == 2 else (current(state)[0] or dt.date.today().year, nums[0])
            state["current"] = {"year": y, "day": d, "part": 1}
            lib.save_state(state)
            msg = f"day → {y} day {d:02d}"
        elif cmd == "part" and rest:
            state = lib.load_state()
            state["current"]["part"] = int(rest[0])
            lib.save_state(state)
            msg = f"part → {rest[0]}"
        elif cmd in ("status", "coach"):
            msg = "status requested"
        else:
            msg = f"unknown command ::{cmd} (known: ::mode, ::set, ::day, ::part, ::status)"
    except (ValueError, SystemExit) as e:
        msg = f"::{cmd} failed: {e}"
    return (
        f"The learner ran a coach command: {prompt.strip()} → {msg}. "
        f"Confirm it in one short line; there is nothing else to do for this message.\n{context_line()}"
    )


# ---------------------------------------------------------------- new day
def new_day(year: int, day: int) -> list[str]:
    pack = lib.load_pack()
    tdir = lib.PACK / "templates" / "day"
    if not tdir.is_dir():
        raise SystemExit("language pack has no templates/day")
    cfg = lib.load_config()
    tests_off = cfg["toggles"].get("tests") == "off"
    test_globs = pack.get("layout", {}).get("test_globs", [])
    module = cfg["coach"].get("module", "aoc")
    subs = {"{{YEAR}}": str(year), "{{DAY}}": str(day), "{{DAY2}}": f"{day:02d}", "{{MODULE}}": module}
    created = []
    for src in sorted(tdir.rglob("*")):
        if src.is_dir():
            continue
        rel = src.relative_to(tdir).as_posix()
        for k, v in subs.items():
            rel = rel.replace(k, v)
        rel = rel.removesuffix(".tmpl")
        if tests_off and lib.matches_any(rel, test_globs):
            continue
        dst = lib.ROOT / rel
        if dst.exists():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        text = src.read_text(encoding="utf-8")
        for k, v in subs.items():
            text = text.replace(k, v)
        dst.write_text(text, encoding="utf-8")
        created.append(rel)
    inputs = lib.ROOT / pack.get("layout", {}).get("inputs_dir", "inputs") / str(year)
    inputs.mkdir(parents=True, exist_ok=True)
    state = lib.load_state()
    state["current"] = {"year": year, "day": day, "part": 1}
    day_entry(state, year, day)
    lib.save_state(state)
    return created


# ---------------------------------------------------------------- reports
def reports_kit() -> pathlib.Path:
    return lib.COACH / "lib" / "reports"


def theme_args(theme: str | None) -> list[str]:
    cfg = lib.load_config()
    custom = lib.COACH / "theme.css"
    if theme is None and custom.exists():
        return ["--theme-file", str(custom)]
    return ["--theme", theme or cfg["coach"].get("theme", "terminal")]


def run_build(kind: str, data_path: pathlib.Path, out: pathlib.Path, theme: str | None) -> str:
    cmd = [sys.executable, str(reports_kit() / "build.py"), kind, str(data_path), str(out), *theme_args(theme)]
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    return str(out.relative_to(lib.ROOT)) if out.is_relative_to(lib.ROOT) else str(out)


def parse_concepts() -> list[dict]:
    path = lib.COACH / "concepts.md"
    out = []
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*-\s+(.+?)\s+[—-]\s+(known|learning|new)\b(.*)$", line)
        if m:
            out.append({"name": m.group(1).strip(), "status": m.group(2), "note": m.group(3).strip(" ()·")})
    return out


def repo_progress(root: pathlib.Path, label: str) -> dict:
    """Progress for one repo: state.json plus day folders found on disk (days solved without the coach count too)."""
    coach = root / ".coach"
    try:
        state = json.loads((coach / "state.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        state = {"days": {}}
    try:
        import tomllib

        pack = tomllib.loads((coach / "pack" / "pack.toml").read_text(encoding="utf-8"))
    except Exception:
        pack = {}
    days: dict[str, dict] = {}
    pattern = pack.get("layout", {}).get("day_detect", "")
    if pattern:
        rx = re.compile(pattern)
        for p in root.rglob("*"):
            if any(
                part.startswith(".") or part in ("node_modules", "target", "build")
                for part in p.relative_to(root).parts
            ):
                continue
            m = rx.search(p.relative_to(root).as_posix())
            if m:
                key = f"{int(m.group('year'))}/{int(m.group('day')):02d}"
                days.setdefault(key, {"on_disk": True})
    for key, e in state.get("days", {}).items():
        d = days.setdefault(key, {})
        d["hints"] = e.get("hints", {})
        d["solved"] = e.get("solved", {})
    return {"label": label, "days": dict(sorted(days.items()))}


def progress_data() -> dict:
    cfg = lib.load_config()
    lang = cfg["coach"].get("language", "?")
    repos = [repo_progress(lib.ROOT, lang)]
    if cfg["coach"].get("global_profile"):
        lst = pathlib.Path(os.path.expanduser("~/.config/aoc-coach/repos.txt"))
        if lst.exists():
            for raw in lst.read_text(encoding="utf-8").splitlines():
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                p = pathlib.Path(os.path.expanduser(line)).resolve()
                if p != lib.ROOT.resolve() and (p / ".coach").is_dir():
                    try:
                        import tomllib

                        other = tomllib.loads((p / ".coach" / "config.toml").read_text(encoding="utf-8"))
                        label = other.get("coach", {}).get("language", p.name)
                    except Exception:
                        label = p.name
                    repos.append(repo_progress(p, label))
    return {
        "meta": {
            "title": cfg["coach"].get("progress_title", "Advent of Code progress"),
            "generated": dt.date.today().isoformat(),
            "languages": [r["label"] for r in repos],
        },
        "repos": repos,
        "concepts": parse_concepts(),
    }


# ---------------------------------------------------------------- doctor
def version_tuple(s: str):
    m = re.search(r"(\d+)(?:\.(\d+))?(?:\.(\d+))?", s)
    return tuple(int(x or 0) for x in m.groups()) if m else None


def doctor() -> str:
    lines = ["# Toolchain"]
    pack = lib.load_pack()
    for chk in pack.get("toolchain", {}).get("checks", []):
        cmd = list(chk["cmd"])
        java_home = os.environ.get("JAVA_HOME")
        if cmd[0] == "java" and java_home and (pathlib.Path(java_home) / "bin" / "java").exists():
            cmd[0] = str(pathlib.Path(java_home) / "bin" / "java")  # Gradle builds with JAVA_HOME, so check that one
        exe = shutil.which(cmd[0])
        if not exe:
            lines.append(f"- MISSING {cmd[0]}: install → {chk.get('install', '?')}")
            continue
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=False)
            outl = [ln.strip() for ln in (out.stdout + out.stderr).splitlines() if ln.strip()]
            got = next((ln for ln in outl if re.search(r"\d", ln)), outl[0] if outl else "")
        except (OSError, subprocess.TimeoutExpired) as e:
            got = f"error: {e}"
            out = None
        if out is not None and out.returncode != 0:
            lines.append(f"- MISSING {' '.join(cmd)}: install → {chk.get('install', '?')}")
            continue
        want = chk.get("min")
        ok = True
        gv, wv = version_tuple(got), version_tuple(want or "")
        if want and gv and wv and gv < wv:
            ok = False
        rec = version_tuple(chk.get("recommend") or "")
        note = f" ({chk['recommend']} recommended)" if ok and rec and gv and gv < rec else ""
        lines.append(f"- {'ok ' if ok else 'OLD'} {' '.join(cmd)} → {got}" + (note if ok else f" (need ≥ {want})"))
    py = sys.version_info
    lines.append(f"- ok  python3 → {py.major}.{py.minor}.{py.micro} (coach scripts need ≥ 3.11)")

    lines += [
        "",
        "# Global agent config that also loads in this repo",
        "Only worth acting on when it collides with tutoring (e.g. skills that write code or run TDD loops).",
    ]
    home = pathlib.Path.home()
    for d in (
        home / ".agents" / "skills",
        home / ".claude" / "skills",
        home / ".pi" / "agent" / "skills",
        home / ".codex" / "skills",
    ):
        if d.is_dir():
            names = sorted(p.name for p in d.iterdir() if (p / "SKILL.md").exists() or p.is_dir())
            if names:
                lines.append(f"- {d}: {len(names)} skills: {', '.join(names[:40])}{' …' if len(names) > 40 else ''}")
    s = home / ".claude" / "settings.json"
    try:
        plugins = [k for k, v in json.loads(s.read_text()).get("enabledPlugins", {}).items() if v]
        if plugins:
            lines.append(f"- Claude Code plugins enabled globally: {', '.join(plugins)}")
    except (OSError, ValueError):
        pass
    for f in (home / ".pi" / "agent" / "AGENTS.md", home / ".codex" / "AGENTS.md", home / ".claude" / "CLAUDE.md"):
        if f.exists():
            lines.append(f"- global instructions file: {f}")
    lines += [
        "",
        "Per-repo ways to switch something off (only when the learner agrees):",
        '- Claude Code: .claude/settings.local.json → {"enabledPlugins": {"<plugin>@<marketplace>": false}}',
        '- Codex: .codex/config.toml → [[skills.config]] name = "<skill>" enabled = false',
        "- Pi: `pi config --local` to disable discovered resources for this project",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------- update
def update(ref: str | None) -> int:
    import tarfile
    import tempfile
    import urllib.request

    if not lib.VENDORED:
        sync_engine()
        print(
            "Plugin mode: the coach's code updates through your harness. This repo's mirrored files are refreshed.\n"
            "- Claude Code: auto-updates; or run `claude plugin update aoc-coach@aoc-coach`, then /reload-plugins\n"
            "- Codex: `codex plugin marketplace upgrade aoc-coach`\n"
            "- Pi: `pi update --extensions`"
        )
        return 0

    try:
        man = json.loads((lib.COACH / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        sys.exit("No .coach/manifest.json: run install.sh again.")
    src = man.get("source", "")
    args = ["--target", str(lib.ROOT), "--lang", man.get("language", "go"), "--yes"]
    if man.get("harnesses"):
        args += ["--harness", ",".join(man["harnesses"])]
    with tempfile.TemporaryDirectory() as tmp:
        if src.startswith("local:"):
            base = pathlib.Path(src.removeprefix("local:"))
            new_src = src
            if not (base / "install.py").exists():
                sys.exit(f"The base checkout at {base} is gone. Re-run install.sh from GitHub.")
        elif src.startswith(("github:", "tarball:")):
            if src.startswith("github:"):
                repo, _, cur = src.removeprefix("github:").partition("@")
                want = ref or cur or "main"
                url, new_src = f"https://codeload.github.com/{repo}/tar.gz/{want}", f"github:{repo}@{want}"
            else:
                url, new_src = src.removeprefix("tarball:"), src
            print(f"Downloading {url}", flush=True)
            archive = pathlib.Path(tmp) / "base.tgz"
            with urllib.request.urlopen(url, timeout=60) as r:  # URL comes from the manifest the installer wrote
                archive.write_bytes(r.read())
            base = pathlib.Path(tmp) / "base"
            with tarfile.open(archive) as tf:
                members = []
                for m in tf.getmembers():
                    parts = m.name.split("/", 1)
                    if len(parts) == 2 and parts[1]:
                        m.name = parts[1]
                        members.append(m)
                tf.extractall(base, members=members, filter="data")
        else:
            sys.exit("Unknown install source in .coach/manifest.json. Re-run install.sh.")
        r = subprocess.run([sys.executable, str(base / "install.py"), *args, "--source", new_src], check=False)
        return r.returncode


# ---------------------------------------------------------------- main
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("context")
    sub.add_parser("status")
    sub.add_parser("doctor")
    sub.add_parser("statusline")
    p = sub.add_parser("mode")
    p.add_argument("mode")
    p = sub.add_parser("set")
    p.add_argument("key")
    p.add_argument("value", nargs="+")
    p = sub.add_parser("day")
    p.add_argument("year", type=int)
    p.add_argument("day", type=int)
    p.add_argument("--part", type=int, default=1)
    p = sub.add_parser("part")
    p.add_argument("part", type=int)
    p = sub.add_parser("hint")
    p.add_argument("rung", type=int, choices=range(6))
    p.add_argument("--part", type=int)
    p = sub.add_parser("solved")
    p.add_argument("part", type=int)
    p = sub.add_parser("new-day")
    p.add_argument("year", type=int)
    p.add_argument("day", type=int)
    p = sub.add_parser("report")
    p.add_argument("kind", choices=["day", "progress"])
    p.add_argument("data", nargs="?")
    p.add_argument("--theme")
    p.add_argument("--out", help="day report path (default: DAY_FOLDER/reports/day-YYYY-DD.html)")
    sub.add_parser("progress-data")
    sub.add_parser("next")
    sub.add_parser("toured")
    p = sub.add_parser("update")
    p.add_argument("--ref", help="branch or tag to update to (GitHub installs)")
    sub.add_parser("rules")
    for name in ("session-start", "prompt"):
        p = sub.add_parser(name)
        p.add_argument("--harness", default="claude")
    a = ap.parse_args(argv)

    if not lib.IN_PROJECT:
        if a.cmd in ("session-start", "prompt", "statusline"):
            return 0  # hooks stay silent outside AoC repos (a plugin enabled too widely does nothing)
        sys.exit("Not inside an AoC Coach repo (no .coach/config.toml in this folder or above it).")
    if not lib.VENDORED and (a.cmd == "session-start" or not lib.PACK.exists()):
        sync_engine()

    if a.cmd == "rules":
        print(rules_text())
    elif a.cmd == "context":
        print(context_line())
    elif a.cmd == "status":
        print(context_line().replace(" · ", "\n  "))
    elif a.cmd == "statusline":
        with contextlib.suppress(OSError):
            sys.stdin.read()
        st = lib.load_state()
        y, d, part = current(st)
        h = st["days"].get(lib.day_key(y, d), {}).get("hints", {}).get(str(part)) if (y and d) else None
        where = f"AoC {y}·D{int(d):02d}·P{part}" if (y and d) else "AoC"
        print(f"{where} · {'L' + str(h) if h is not None else 'no hints'} · {st['mode']}")
    elif a.cmd == "mode":
        print(set_mode(a.mode))
    elif a.cmd == "set":
        print(set_setting(a.key, " ".join(a.value)))
    elif a.cmd == "day":
        st = lib.load_state()
        st["current"] = {"year": a.year, "day": a.day, "part": a.part}
        day_entry(st, a.year, a.day)
        lib.save_state(st)
        print(context_line())
    elif a.cmd == "part":
        st = lib.load_state()
        st["current"]["part"] = a.part
        lib.save_state(st)
        print(context_line())
    elif a.cmd == "hint":
        st = lib.load_state()
        y, d, part = require_day(st)
        part = a.part or part
        e = day_entry(st, y, d)
        if st["mode"] == "old-school" and a.rung == 5 and not e["solved"].get(str(part)):
            print("Old-school mode: L5 opens once this part is solved. Not recorded.")
            return 1
        prev = e["hints"].get(str(part), -1)
        e["hints"][str(part)] = max(prev, a.rung)
        lib.save_state(st)
        print(context_line())
    elif a.cmd == "solved":
        st = lib.load_state()
        y, d, _ = require_day(st)
        day_entry(st, y, d)["solved"][str(a.part)] = dt.date.today().isoformat()
        if a.part == 1:
            st["current"]["part"] = 2
        lib.save_state(st)
        print(context_line())
        if a.part == 2:
            print(next_info(y, d))
    elif a.cmd == "new-day":
        made = new_day(a.year, a.day)
        print("created:\n  " + "\n  ".join(made) if made else "nothing new (files already exist)")
        print(context_line())
    elif a.cmd == "report":
        out_dir = lib.COACH / "reports"
        if a.theme and not (reports_kit() / "themes" / f"{a.theme}.css").exists():
            names = sorted(t.stem for t in (reports_kit() / "themes").glob("*.css"))
            sys.exit(f"unknown theme {a.theme!r}; choose one of: {', '.join(names)}")
        if a.theme and a.theme != lib.load_config()["coach"].get("theme", "terminal"):
            # A theme the learner asks for becomes their default, so the next report keeps it.
            print(f"theme saved as the default: {set_setting('theme', a.theme)}")
        if a.kind == "day":
            if not a.data:
                sys.exit("report day needs DATA.json (see .coach/lib/reports/prototypes/sample-day.json)")
            data = json.loads(pathlib.Path(a.data).read_text(encoding="utf-8"))
            m = data.get("meta", {})
            if a.out:
                out = pathlib.Path(a.out).resolve()
            elif str(m.get("year", "")).isdigit() and int(m.get("day", 0)):
                out = day_report_path(int(m["year"]), int(m["day"]))
            else:
                out = out_dir / f"day-{m.get('year', 'x')}-{int(m.get('day', 0)):02d}.html"
            print(run_build("day", pathlib.Path(a.data), out, a.theme))
        else:
            out_dir.mkdir(parents=True, exist_ok=True)
            data_path = out_dir / "progress.json"
            data_path.write_text(json.dumps(progress_data(), indent=1), encoding="utf-8")
            print(run_build("progress", data_path, out_dir / "progress.html", a.theme))
    elif a.cmd == "toured":
        st = lib.load_state()
        st["toured"] = True
        lib.save_state(st)
        print("tour recorded")
    elif a.cmd == "next":
        y, d, _ = require_day(lib.load_state())
        print(next_info(y, d))
    elif a.cmd == "progress-data":
        print(json.dumps(progress_data(), indent=1))
    elif a.cmd == "doctor":
        print(doctor())
    elif a.cmd == "update":
        return update(a.ref)
    elif a.cmd == "session-start":
        print(hook_json("SessionStart", session_text()))
    elif a.cmd == "prompt":
        try:
            event = json.load(sys.stdin)
        except ValueError:
            event = {}
        prompt = str(event.get("prompt", ""))
        msg = handle_colon(prompt)
        print(hook_json("UserPromptSubmit", msg if msg is not None else context_line()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
