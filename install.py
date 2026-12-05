#!/usr/bin/env python3
"""Install or update AoC Coach in an Advent of Code repo. Python 3.11+ stdlib only.

Interactive when options are missing and stdin is a terminal; otherwise uses defaults.

  install.py [--target DIR] [--lang go|kotlin|rust|typescript|python]
             [--mode fresh|adopt] [--git|--no-git] [--install plugin|vendor] [--harness claude,pi,codex] [--module NAME]
             [--theme terminal|blueprint|editorial] [--global-profile] [--no-setup] [--yes]

fresh  = scaffold the repo from the language pack (existing files are kept)
adopt  = the repo already has AoC code; the coach is added and your layout stays as it is
plugin = the coach's code installs as a Claude Code plugin, Codex plugin and Pi package, enabled for this repo
         only; the repo keeps your data and a few small stubs (default)
vendor = the coach's code is copied into the repo (other agents, offline use, frozen setups)
Re-running updates the managed files and never touches your code or .coach data (profile, state, concepts, notes).
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tomllib  # Python 3.11+; install.sh checks the version first

BASE = pathlib.Path(__file__).resolve().parent
CORE = BASE / "core"
PACKS = BASE / "packs"
VERSION = "0.1.2"
START_PROMPT = "Start AoC Coach"
HARNESSES = ("claude", "pi", "codex")
START, END = "aoc-coach:start", "aoc-coach:end"
QUIET_FILES = {".git", ".gitignore", "README.md", "README", "LICENSE", ".DS_Store", ".idea", ".vscode"}

ui = {"interactive": False}  # set once in main()
log_lines: list[str] = []


COLOR = sys.stdout.isatty() and not os.environ.get("NO_COLOR") and os.environ.get("TERM") != "dumb"


def _sgr(code: str):
    return lambda t: f"\033[{code}m{t}\033[0m" if COLOR else str(t)


bold, dim, cyan, green, yellow, red = (_sgr(c) for c in ("1", "2", "36", "32", "33", "31"))


def say(msg: str) -> None:
    print(msg)


def heading(title: str) -> None:
    say("\n" + bold(cyan(title)))


def done(msg: str) -> None:
    say(f"  {green('✓')} {msg}")


def toolchain_lines(text: str) -> None:
    """Restyle `coach.py doctor` output: '# Toolchain' becomes a heading, ok/OLD/MISSING become marks."""
    for line in text.splitlines():
        if line.startswith("# "):
            heading(line[2:])
        elif line.startswith("- ok "):
            done(line[5:].strip())
        elif line.startswith("- OLD "):
            say(f"  {yellow('!')} {line[6:].strip()}")
        elif line.startswith("- MISSING "):
            say(f"  {red('✗')} {line[10:].strip()}")
        elif line.strip():
            say("  " + line.removeprefix("- "))


def ask(question: str, default: str, choices: list[str] | None = None) -> str:
    if not ui["interactive"]:
        return default
    hint = f" [{'/'.join(choices)}]" if choices else ""
    while True:
        ans = input(f"{cyan('?')} {bold(question)}{dim(hint)} {dim(f'({default})')}: ").strip() or default
        if not choices or ans in choices:
            return ans
        print(yellow(f"  choose one of: {', '.join(choices)}"))


def yes(question: str, default: bool = True) -> bool:
    if not ui["interactive"]:
        return default
    ans = input(f"{cyan('?')} {bold(question)} {dim('[Y/n]' if default else '[y/N]')}: ").strip().lower()
    return default if not ans else ans.startswith("y")


# ---------------------------------------------------------------- managed writes
class Writer:
    def __init__(self, target: pathlib.Path):
        self.target = target
        self.manifest_path = target / ".coach" / "manifest.json"
        try:
            self.old = json.loads(self.manifest_path.read_text())["files"]
        except (OSError, ValueError, KeyError):
            self.old = {}
        self.new: dict[str, str] = {}

    @staticmethod
    def digest(data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()

    def write(self, rel: str, data: bytes | str, mode: int | None = None) -> None:
        """Write a managed file; back up a copy the learner edited since the last install."""
        if isinstance(data, str):
            data = data.encode()
        dst = self.target / rel
        if dst.exists() and not dst.is_symlink():
            cur = dst.read_bytes()
            if cur == data:
                self.new[rel] = self.digest(data)
                return
            if rel in self.old and self.digest(cur) != self.old[rel]:
                bak = dst.with_name(dst.name + ".coach-bak")
                shutil.copy2(dst, bak)
                log_lines.append(f"kept your edited copy as {bak.relative_to(self.target)}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
        if mode:
            dst.chmod(mode)
        self.new[rel] = self.digest(data)

    def copy_tree(self, src: pathlib.Path, rel_dst: str, skip=lambda p: False) -> None:
        for f in sorted(src.rglob("*")):
            if f.is_file() and not skip(f) and f.name != ".DS_Store":
                rel = (pathlib.Path(rel_dst) / f.relative_to(src)).as_posix()
                self.write(rel, f.read_bytes(), 0o755 if f.suffix == ".py" and f.parent.name == "bin" else None)

    def create_once(self, rel: str, text: str) -> bool:
        dst = self.target / rel
        if dst.exists():
            return False
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(text, encoding="utf-8")
        return True

    def prune(self) -> None:
        """Remove files the previous install managed and this one doesn't, unless the learner edited them."""
        for rel, dig in self.old.items():
            if rel in self.new:
                continue
            f = self.target / rel
            if not f.exists() or f.is_symlink():
                continue
            if self.digest(f.read_bytes()) != dig:
                extra = (
                    " It takes precedence over the plugin's copy; delete it to use the plugin's."
                    if (rel.startswith(".agents/skills/"))
                    else ""
                )
                log_lines.append(f"kept {rel}: you edited it, and the coach no longer manages it.{extra}")
                continue
            f.unlink()
            parent = f.parent
            while parent != self.target and parent.exists() and not any(parent.iterdir()):
                parent.rmdir()
                parent = parent.parent

    def save_manifest(self, extra: dict) -> None:
        self.prune()
        self.manifest_path.parent.mkdir(parents=True, exist_ok=True)
        self.manifest_path.write_text(json.dumps({"version": VERSION, **extra, "files": self.new}, indent=1) + "\n")


def marker_block(existing: str, block: str, comment=("<!--", "-->")) -> str:
    """Insert or replace the managed block between aoc-coach markers."""
    o, c = comment
    pat = re.compile(rf"{re.escape(o)} ?{START}.*?{END} ?{re.escape(c)}\n?", re.S)
    if pat.search(existing):
        return pat.sub(lambda _: block, existing, count=1)
    sep = "" if not existing or existing.endswith("\n\n") else ("\n" if existing.endswith("\n") else "\n\n")
    return existing + sep + block


def merge_hooks(dst: dict, src: dict) -> dict:
    """Merge hook settings (Claude/Codex shape) without duplicating our commands."""
    for event, groups in src.get("hooks", {}).items():
        cur = dst.setdefault("hooks", {}).setdefault(event, [])
        have = {h.get("command") for g in cur for h in g.get("hooks", [])}
        for g in groups:
            if not any(h.get("command") in have for h in g.get("hooks", [])):
                cur.append(g)
    return dst


# ---------------------------------------------------------------- generated files
def config_toml(lang: str, module: str, harnesses: list[str], theme: str, global_profile: bool) -> str:
    return f"""# AoC Coach settings. Change them by typing ::set <key> <value> to your agent (or edit this file).
[coach]
language = "{lang}"
module = "{module}"
harnesses = {json.dumps(harnesses)}
theme = "{theme}"            # terminal | blueprint | editorial (or your own .coach/theme.css)
global_profile = {"true" if global_profile else "false"}    # share profile + defaults via ~/.config/aoc-coach/
tools = ""                    # your own tools if they differ from the pack (e.g. "pnpm + tsx", "maven")
standards_source = ""         # optional external standards skill (e.g. spf13/go-skills "go"), used at strict

[toggles]
examples = false
follow_up_questions = false
visualize = "offer"           # offer | off | always
post_solve_review = "offer"   # offer | off
review_depth = "quick"        # quick | thorough
language_tips = "occasional"  # occasional | off | always
stuck_nudge = false
tests = "offer"               # offer | off
standards = "light"           # off | light | strict: language standards in reviews (your own: .coach/standards.md)

[privacy]
commit_journal = false
commit_notes = false

[fetch]
user_agent = ""               # fetch.py is used only when you ask; set a contact here, e.g. "github.com/you/aoc-go"

[layout]
# Adopt mode: the coach maps where your days live and your daily routine (days, inputs, read_input, new_day,
# get_input, examples, run, test), then sets mapped = true.
"""


def policy_json(pack: dict) -> str:
    lay = pack.get("layout", {})
    return (
        json.dumps(
            {
                "protect_always": [".coach/state.json", ".coach/policy.json", ".coach/bin/**", ".coach/manifest.json"],
                "solution_globs": lay.get("solution_globs", []),
                "test_globs": lay.get("test_globs", []),
                "user_only": [r"coach\.py[\"']?\s+(mode|set)\b"],
            },
            indent=2,
        )
        + "\n"
    )


def gitignore_block(pack: dict, cfg: dict, plugin: bool = False) -> str:
    priv = cfg.get("privacy", {})
    lines = [
        f"# {START} (managed by aoc-harness-base)",
        "# Puzzle inputs and text stay private (AoC asks people not to redistribute them).",
        "inputs/",
        "scratch/",
        ".coach/state.json",
        ".coach/profile.md",
        ".coach/reports/",
        "**/reports/day-*.html",
        ".coach/.last-fetch",
        ".coach/*.tmp",
        ".coach/bin/__pycache__/",
        "*.coach-bak",
        ".claude/settings.local.json",
    ]
    if not priv.get("commit_journal"):
        lines.append(".coach/journal/")
    if not priv.get("commit_notes"):
        lines.append("notes/")
    if plugin:  # mirrored from the plugin at each session start
        lines += [".coach/docs/", ".coach/pack/", ".coach/lib/", ".coach/.engine", ".pi/git/"]
    lines += pack.get("layout", {}).get("gitignore", [])
    lines.append(f"# {END}")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- install steps
def install_core(w: Writer, lang: str) -> None:
    agents = (CORE / "AGENTS.md").read_text()
    path = w.target / "AGENTS.md"
    w.write("AGENTS.md", marker_block(path.read_text() if path.exists() else "", agents))
    for skill in sorted((CORE / "skills").iterdir()):
        if skill.is_dir():
            w.copy_tree(skill, f".agents/skills/{skill.name}")
    w.copy_tree(CORE / "coach" / "bin", ".coach/bin", skip=lambda p: "__pycache__" in p.parts)
    w.copy_tree(CORE / "coach" / "docs", ".coach/docs")
    w.write(".coach/docs/HOWTO.md", (BASE / "docs" / "HOWTO.md").read_bytes())
    rep = CORE / "reports"
    for sub in ("template", "render", "themes"):
        w.copy_tree(rep / sub, f".coach/lib/reports/{sub}")
    w.write(".coach/lib/reports/build.py", (rep / "build.py").read_bytes())
    for sample in ("sample-day.json", "sample-progress.json"):
        w.write(f".coach/lib/reports/prototypes/{sample}", (rep / "prototypes" / sample).read_bytes())
    w.copy_tree(PACKS / lang, ".coach/pack")


def install_claude(w: Writer) -> None:
    src = CORE / "adapters" / "claude"
    path = w.target / "CLAUDE.md"
    w.write("CLAUDE.md", marker_block(path.read_text() if path.exists() else "", (src / "CLAUDE.md").read_text()))
    ours = json.loads((src / ".claude" / "settings.json").read_text())
    sp = w.target / ".claude" / "settings.json"
    try:
        cur = json.loads(sp.read_text()) if sp.exists() else {}
    except ValueError:
        sys.exit(f"{sp} is not valid JSON; fix it and re-run.")
    if not cur:
        merged = ours
    else:
        merged = merge_hooks(cur, ours)
        deny = merged.setdefault("permissions", {}).setdefault("deny", [])
        deny += [d for d in ours["permissions"]["deny"] if d not in deny]
        for key in ("outputStyle", "statusLine"):
            if key not in merged:
                merged[key] = ours[key]
            elif merged[key] != ours[key]:
                log_lines.append(
                    f".claude/settings.json already sets {key}; kept yours "
                    f"(AoC Coach's is in {src}/.claude/settings.json)"
                )
    sp.parent.mkdir(parents=True, exist_ok=True)
    sp.write_text(json.dumps(merged, indent=2) + "\n")
    w.copy_tree(src / "output-styles", ".claude/output-styles")
    w.copy_tree(src / "agents", ".claude/agents")
    # Claude Code doesn't scan .agents/skills: link it.
    link = w.target / ".claude" / "skills"
    if link.is_symlink() or not link.exists():
        if link.is_symlink():
            link.unlink()
        link.symlink_to(pathlib.Path("..") / ".agents" / "skills", target_is_directory=True)
    else:  # an existing real skills dir: link our skills one by one
        for skill in (w.target / ".agents" / "skills").iterdir():
            if skill.name.startswith("coach-"):
                one = link / skill.name
                if one.is_symlink() or not one.exists():
                    if one.is_symlink():
                        one.unlink()
                    one.symlink_to(
                        pathlib.Path("..") / ".." / ".agents" / "skills" / skill.name, target_is_directory=True
                    )


def install_codex(w: Writer) -> None:
    src = CORE / "adapters" / "codex" / ".codex"
    ours = (src / "config.toml").read_text()
    cp = w.target / ".codex" / "config.toml"
    block = f"# {START}\n{ours.rstrip()}\n# {END}\n"
    if cp.exists():
        cur = cp.read_text()
        if START not in cur and re.search(r"^\s*developer_instructions\s*=", cur, re.M):
            log_lines.append(
                ".codex/config.toml already has developer_instructions: "
                "AoC Coach's block was not added (merge by hand)."
            )
        else:
            w.write(".codex/config.toml", marker_block(cur, block, ("#", "")))
    else:
        w.write(".codex/config.toml", block)
    hp = w.target / ".codex" / "hooks.json"
    ours_h = json.loads((src / "hooks.json").read_text())
    cur_h = json.loads(hp.read_text()) if hp.exists() else {}
    hp.parent.mkdir(parents=True, exist_ok=True)
    hp.write_text(json.dumps(merge_hooks(cur_h, ours_h) if cur_h else ours_h, indent=2) + "\n")


def install_pi(w: Writer) -> None:
    src = CORE / "adapters" / "pi" / ".pi"
    w.copy_tree(src / "extensions", ".pi/extensions")
    for f in sorted((src / "prompts").glob("*.md")):
        rel = f".pi/prompts/{f.name}"
        if (w.target / rel).exists() and rel not in w.old:
            log_lines.append(f"{rel} exists and isn't ours; skipped (the coach-* skills still work).")
            continue
        w.write(rel, f.read_bytes())


# ---------------------------------------------------------------- plugin mode
PLUGIN_ID = "aoc-coach@aoc-coach"
PLUGIN_STUB = f"""<!-- {START} (managed by aoc-harness-base; edit outside these markers) -->
# AoC Coach

This repo uses AoC Coach as a plugin. You are the learner's **tutor**: they write the puzzle logic, and you help \
at the rung they ask for. The full rules arrive with each session; read them any time with \
`python3 .coach/bin/coach.py rules`.
<!-- {END} -->
"""


def plugin_sources(source: str) -> dict | None:
    """Per-harness install sources for the place this installer came from."""
    if source.startswith("local:"):
        path = source.removeprefix("local:")
        return {"claude": path, "codex": [path], "pi": path, "claude_market": {"source": "directory", "path": path}}
    if source.startswith("github:"):
        repo, _, ref = source.removeprefix("github:").partition("@")
        ref = ref or "main"
        pinned = ref != "main"
        market = {"source": "github", "repo": repo, **({"ref": ref} if pinned else {})}
        return {
            "claude": repo + (f"#{ref}" if pinned else ""),
            "codex": [repo, *(["--ref", ref] if pinned else [])],
            "pi": f"git:github.com/{repo}" + (f"@{ref}" if pinned else ""),
            "claude_market": market,
        }
    return None


def run_cli(cmd: list[str], cwd: pathlib.Path, env: dict | None = None) -> bool:
    say(dim("  $ " + " ".join(cmd)))
    # stdin may be /dev/tty (piped install); macOS kqueue rejects it and Bun-based CLIs crash with EINVAL
    r = subprocess.run(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL, check=False)
    if r.returncode != 0:
        log_lines.append(f"command failed: {' '.join(cmd)} (run it yourself in {cwd})")
    return r.returncode == 0


def install_core_plugin(w: Writer) -> None:
    path = w.target / "AGENTS.md"
    w.write("AGENTS.md", marker_block(path.read_text() if path.exists() else "", PLUGIN_STUB))
    launcher = (CORE / "coach" / "launcher.py").read_bytes()
    for name in ("coach.py", "guard.py", "fetch.py"):
        w.write(f".coach/bin/{name}", launcher, 0o755)


def install_claude_plugin(w: Writer, src: dict, run: bool) -> None:
    adapters = CORE / "adapters" / "claude"
    path = w.target / "CLAUDE.md"
    w.write("CLAUDE.md", marker_block(path.read_text() if path.exists() else "", (adapters / "CLAUDE.md").read_text()))
    ours = json.loads((adapters / ".claude" / "settings.json").read_text())
    sp = w.target / ".claude" / "settings.json"
    cur = json.loads(sp.read_text()) if sp.exists() else {}
    for event, groups in list(cur.get("hooks", {}).items()):  # vendor-mode hooks are the plugin's job now
        kept = [g for g in groups if not any("/.coach/bin/" in h.get("command", "") for h in g.get("hooks", []))]
        cur["hooks"][event] = kept
        if not kept:
            del cur["hooks"][event]
    if cur.get("hooks") == {}:
        del cur["hooks"]
    if cur.get("outputStyle") == ours["outputStyle"]:
        del cur["outputStyle"]  # the plugin's style turns itself on (force-for-plugin)
    cur.setdefault("statusLine", ours["statusLine"])
    deny = cur.setdefault("permissions", {}).setdefault("deny", [])
    deny += [d for d in ours["permissions"]["deny"] if d not in deny]
    sp.parent.mkdir(parents=True, exist_ok=True)
    sp.write_text(json.dumps(cur, indent=2) + "\n")
    link = w.target / ".claude" / "skills"
    if link.is_symlink() and os.readlink(link) == str(pathlib.Path("..") / ".agents" / "skills"):
        link.unlink()
    if not run:
        log_lines.append(f"Claude Code: claude plugin install aoc-coach --marketplace {src['claude']} --scope local")
        return
    cmd = ["claude", "plugin", "install", "aoc-coach", "--marketplace", src["claude"], "--scope", "local"]
    if run_cli(cmd, w.target) and src["claude_market"].get("source") == "github":  # auto-update this marketplace
        lp = w.target / ".claude" / "settings.local.json"
        local = json.loads(lp.read_text()) if lp.exists() else {}
        local.setdefault("extraKnownMarketplaces", {})["aoc-coach"] = {
            "source": src["claude_market"],
            "autoUpdate": True,
        }
        lp.write_text(json.dumps(local, indent=2) + "\n")


def install_codex_plugin(w: Writer, src: dict, run: bool) -> None:
    adapters = CORE / "adapters" / "codex" / ".codex"
    ours = (adapters / "config.toml").read_text().rstrip()
    ours += f'\n\n[plugins."{PLUGIN_ID}"]\nenabled = true  # on for this repo only; off at user level'
    cp = w.target / ".codex" / "config.toml"
    block = f"# {START}\n{ours}\n# {END}\n"
    w.write(".codex/config.toml", marker_block(cp.read_text() if cp.exists() else "", block, ("#", "")))
    hp = w.target / ".codex" / "hooks.json"  # project hooks call the launchers, so plugin updates need no re-review
    ours_h = json.loads((adapters / "hooks.json").read_text())
    cur_h = json.loads(hp.read_text()) if hp.exists() else {}
    hp.write_text(json.dumps(merge_hooks(cur_h, ours_h) if cur_h else ours_h, indent=2) + "\n")
    if not run:
        log_lines.append(
            f"Codex: codex plugin marketplace add {' '.join(src['codex'])} && codex plugin add {PLUGIN_ID}"
        )
        return
    if run_cli(["codex", "plugin", "marketplace", "add", *src["codex"]], w.target) and run_cli(
        ["codex", "plugin", "add", PLUGIN_ID], w.target
    ):
        # `codex plugin add` enables the plugin everywhere; keep it off at user level (on in this repo only).
        user_cfg = pathlib.Path(os.environ.get("CODEX_HOME", os.path.expanduser("~/.codex"))) / "config.toml"
        text = user_cfg.read_text() if user_cfg.exists() else ""
        header = f'[plugins."{PLUGIN_ID}"]'
        if header in text:
            text = re.sub(rf"({re.escape(header)}\s*\n(?:[^\[]*?\n)?)enabled\s*=\s*true", r"\1enabled = false", text)
        else:
            text += f"\n{header}\nenabled = false\n"
        user_cfg.write_text(text)
        log_lines.append(f"Codex: turned {PLUGIN_ID} off at user level in {user_cfg}; this repo turns it on.")


def install_pi_plugin(w: Writer, src: dict, run: bool) -> None:
    cmd = ["pi", "install", "-l", src["pi"]]
    if not run:
        log_lines.append("Pi: " + " ".join(cmd))
        return
    run_cli([*cmd, "--approve"], w.target)


def scaffold_repo(target: pathlib.Path, lang: str, module: str) -> list[str]:
    tdir = PACKS / lang / "templates" / "repo"
    made = []
    for f in sorted(tdir.rglob("*")):
        if not f.is_file() or f.name == ".DS_Store":
            continue
        rel = f.relative_to(tdir).as_posix().replace("{{MODULE}}", module).removesuffix(".tmpl")
        dst = target / rel
        if dst.exists():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(f.read_text().replace("{{MODULE}}", module))
        made.append(rel)
    return made


def in_git_repo(path: pathlib.Path) -> bool:
    if not shutil.which("git"):
        return False
    r = subprocess.run(
        ["git", "rev-parse", "--is-inside-work-tree"],
        cwd=path,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
    )
    return r.returncode == 0


def run_setup(target: pathlib.Path, pack: dict) -> None:
    for cmd in pack.get("commands", {}).get("setup", []):
        say(dim(f"  $ {cmd}"))
        r = subprocess.run(cmd, shell=True, cwd=target, stdin=subprocess.DEVNULL, check=False)
        if r.returncode != 0:
            log_lines.append(f"setup command failed: {cmd} (run it yourself once the toolchain is ready)")
            break


def global_profile(target: pathlib.Path) -> None:
    d = pathlib.Path(os.path.expanduser("~/.config/aoc-coach"))
    d.mkdir(parents=True, exist_ok=True)
    prof = d / "profile.md"
    if not prof.exists():
        prof.write_text(
            "# Global AoC learner profile (read only by AoC Coach skills)\n- algorithms: \n- aoc: \n- defaults: \n"
        )
    repos = d / "repos.txt"
    lines = repos.read_text().splitlines() if repos.exists() else ["# AoC language repos, one path per line"]
    if str(target) not in lines:
        lines.append(str(target))
        repos.write_text("\n".join(lines) + "\n")


# ---------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--target", default=".", help="the AoC repo to set up (default: the current folder)")
    ap.add_argument("--lang", choices=sorted(p.name for p in PACKS.iterdir() if (p / "pack.toml").exists()))
    ap.add_argument("--mode", choices=["fresh", "adopt"])
    ap.add_argument("--install", choices=["plugin", "vendor"], help="plugin (default) or vendor (copy the code in)")
    ap.add_argument("--harness", help="comma-separated: claude,pi,codex")
    ap.add_argument("--module", default=None, help="module/package name for fresh repos (default: aoc)")
    ap.add_argument("--theme", choices=["terminal", "blueprint", "editorial"])
    ap.add_argument("--global-profile", action="store_true", help="also set up ~/.config/aoc-coach (opt-in)")
    ap.add_argument("--no-setup", action="store_true", help="don't run the pack's setup commands (e.g. gradle wrapper)")
    ap.add_argument(
        "--git",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="fresh mode: create a git repository in the target (default: yes, unless it's already in one)",
    )
    ap.add_argument("--yes", "-y", action="store_true", help="non-interactive: accept defaults")
    ap.add_argument(
        "--source", default=f"local:{BASE}", help=argparse.SUPPRESS
    )  # set by install.sh; used by `coach.py update`
    a = ap.parse_args()
    ui["interactive"] = sys.stdin.isatty() and not a.yes

    target = pathlib.Path(os.path.expanduser(a.target)).resolve()
    target.mkdir(parents=True, exist_ok=True)
    cfg_path = target / ".coach" / "config.toml"
    existing = tomllib.loads(cfg_path.read_text()) if cfg_path.exists() else {}
    updating = bool(existing)

    say(f"{bold('AoC Coach')} {dim(VERSION)} {dim('→')} {target}" + (dim("  (update)") if updating else ""))
    langs = sorted(p.name for p in PACKS.iterdir() if (p / "pack.toml").exists())
    lang = a.lang or existing.get("coach", {}).get("language") or ask("Language", "go", langs)
    pack = tomllib.loads((PACKS / lang / "pack.toml").read_text())

    busy = [p.name for p in target.iterdir() if p.name not in QUIET_FILES and not p.name.startswith(".")]
    mode = a.mode or ("adopt" if (updating or busy) else "fresh")
    if not a.mode and not updating:
        mode = ask("Fresh repo or adopt existing code", mode, ["fresh", "adopt"])
    want_git = False
    if mode == "fresh" and not updating and not in_git_repo(target):
        if not shutil.which("git"):
            if a.git:
                log_lines.append("git isn't on your PATH; run `git init` yourself once it is")
        else:
            want_git = a.git if a.git is not None else yes("Create a git repository here?", True)
    default_h = ",".join(existing.get("coach", {}).get("harnesses", HARNESSES))
    harness = [h.strip() for h in (a.harness or ask("Harnesses", default_h)).split(",") if h.strip()]
    bad = [h for h in harness if h not in HARNESSES]
    if bad:
        sys.exit(f"unknown harness: {', '.join(bad)} (choose from {', '.join(HARNESSES)})")
    module = a.module or existing.get("coach", {}).get("module") or "aoc"
    theme = a.theme or existing.get("coach", {}).get("theme") or "terminal"
    want_global = a.global_profile or (
        not updating
        and ui["interactive"]
        and yes("Also keep a global profile in ~/.config/aoc-coach (shared across language repos)?", False)
    )

    old_install = {}
    with contextlib.suppress(OSError, ValueError):
        old_install = json.loads((target / ".coach" / "manifest.json").read_text())
    sources = plugin_sources(a.source)
    install = a.install or old_install.get("install") or "plugin"
    if not a.install and not updating:
        install = ask(
            "Install as plugins (updates through your harness) or vendor (code copied in)",
            install,
            ["plugin", "vendor"],
        )
    if install == "plugin" and sources is None:
        log_lines.append("plugin mode needs a GitHub or local source; installed in vendor mode instead")
        install = "vendor"
    run_clis = install == "plugin" and (
        not ui["interactive"] or yes("Run the harness install commands now (claude / codex / pi)?", True)
    )

    w = Writer(target)
    if install == "plugin" and sources is not None:  # sources is None only for tarball installs, set to vendor above
        install_core_plugin(w)
        clis = {"claude": install_claude_plugin, "codex": install_codex_plugin, "pi": install_pi_plugin}
        for h in harness:
            if run_clis and not shutil.which(h):
                log_lines.append(f"{h} isn't on your PATH; install the plugin later (see the commands above)")
            clis[h](w, sources, run_clis and bool(shutil.which(h)))
    else:
        install_core(w, lang)
        if "claude" in harness:
            install_claude(w)
        if "codex" in harness:
            install_codex(w)
        if "pi" in harness:
            install_pi(w)

    # learner data: created once, never overwritten
    w.create_once(".coach/config.toml", config_toml(lang, module, harness, theme, want_global))
    w.create_once(".coach/policy.json", policy_json(pack))
    w.create_once(
        ".coach/state.json",
        json.dumps(
            {"version": 1, "mode": "coach", "current": {"year": None, "day": None, "part": 1}, "days": {}}, indent=2
        )
        + "\n",
    )
    w.create_once(
        ".coach/concepts.md",
        "# Concept log\n\nFormat: `- <Concept> — <new|learning|known> (<year>/<DD>)`.\n"
        "The coach proposes updates; you approve them.\n\n",
    )
    cfg = tomllib.loads(cfg_path.read_text())
    gi = target / ".gitignore"
    gi.write_text(
        marker_block(gi.read_text() if gi.exists() else "", gitignore_block(pack, cfg, install == "plugin"), ("#", ""))
    )

    if mode == "fresh":
        made = scaffold_repo(target, lang, module)
        if made:
            done("scaffolded " + ", ".join(made))
        setup = pack.get("commands", {}).get("setup")
        if (
            setup
            and not a.no_setup
            and yes(f"Run setup for {pack.get('display', lang)} now ({'; '.join(pack['commands']['setup'])})?", True)
        ):
            run_setup(target, pack)
    if want_global:
        global_profile(target)
    if want_git and run_cli(["git", "init", "--quiet"], target):
        done("created a git repository. Commit the setup when you're ready:")
        say(cyan("      git add -A && git commit -m 'Set up AoC Coach'"))

    # the mode of the first install; older installs didn't record it, so don't ask them to map a layout now
    origin = a.mode or (old_install.get("mode", "fresh") if updating else mode)
    w.save_manifest({"language": lang, "harnesses": harness, "source": a.source, "install": install, "mode": origin})

    # plugin mode: mirror the pack and docs now, so the repo works before the first session
    engine_env = {**os.environ, "AOC_COACH_PROJECT": str(target)}
    if install == "plugin":
        subprocess.run(
            [sys.executable, str(CORE / "coach" / "bin" / "coach.py"), "rules"],
            env=engine_env,
            capture_output=True,
            check=False,
        )

    # toolchain check
    r = subprocess.run(
        [sys.executable, str(CORE / "coach" / "bin" / "coach.py"), "doctor"],
        env=engine_env,
        capture_output=True,
        text=True,
        check=False,
    )
    if r.returncode == 0:
        toolchain_lines(r.stdout.split("\n\n# Global")[0])
    else:
        heading("Toolchain")
        say(f"  {red('✗')} toolchain check failed: {r.stderr.strip()}")

    if install == "plugin":
        heading("Updates")
        say("  AoC Coach is installed as a plugin, enabled for this repo only. It updates through your harness:")
        say(f"  Claude Code auto-updates. Codex: {cyan('codex plugin marketplace upgrade aoc-coach')}.")
        say(f"  Pi: {cyan('pi update --extensions')}.")
    heading("Next")
    first = {
        "claude": "trust the folder",
        "pi": "trust the project when asked",
        "codex": "trust the folder, then approve the hooks once with /hooks",
    }
    say(f"  {bold('1.')} {cyan(f'cd {target}')}")
    say(f"  {bold('2.')} Start your agent with a first message, so the coach begins right away:")
    for h in harness:
        launch = f'{h} "{START_PROMPT}"'
        say(f"     {cyan(f'{launch:<26}')}  {dim('# ' + first[h])}")
    if mode == "adopt":
        say(
            f"  {bold('3.')} The coach maps where your days live, then asks four questions about you (about 3 minutes)."
        )
    else:
        say(f"  {bold('3.')} The coach asks four questions about you, one at a time (about 2 minutes).")
    day1 = bold('"day 1"')
    say(f"  {bold('4.')} Paste a puzzle and say {day1}. Settings: ::status, ::mode old-school (in Pi: /coach …).")
    if log_lines:
        heading("Notes")
        for line in log_lines:
            say(f"  {yellow('!')} {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
