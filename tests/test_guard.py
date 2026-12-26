"""Shell-command decisions of core/coach/bin/guard.py, from the cases shared with tests/guard.test.ts.

Run: python3 -m unittest discover tests
"""

from __future__ import annotations

import importlib
import json
import os
import pathlib
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
BIN = HERE.parent / "core" / "coach" / "bin"
CASES = json.loads((HERE / "guard_cases.json").read_text())["shell"]
POLICY = {
    "protect_always": [".coach/state.json", ".coach/policy.json", ".coach/bin/**", ".coach/manifest.json"],
    "solution_globs": ["[0-9][0-9][0-9][0-9]/day*/**/*.go"],
    "test_globs": ["**/*_test.go"],
    "user_only": ["coach\\.py[\\\"']?\\s+(mode|set)\\b"],
}


def make_repo(root: pathlib.Path) -> None:
    coach = root / ".coach"
    coach.mkdir()
    (coach / "config.toml").write_text("")
    (coach / "policy.json").write_text(json.dumps(POLICY))


class GuardShellTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = pathlib.Path(cls.tmp.name).resolve()
        make_repo(cls.root)
        os.environ["AOC_COACH_PROJECT"] = str(cls.root)
        sys.path.insert(0, str(BIN))
        for name in ("guard", "coachlib"):  # coachlib finds the repo at import time
            sys.modules.pop(name, None)
        cls.guard = importlib.import_module("guard")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()
        os.environ.pop("AOC_COACH_PROJECT", None)
        sys.path.remove(str(BIN))

    def test_cases(self) -> None:
        for case in CASES:
            mode = case.get("mode", "coach")
            (self.root / ".coach" / "state.json").write_text(json.dumps({"mode": mode}))
            with self.subTest(cmd=case["cmd"], mode=mode):
                reason = self.guard.decide("shell", [], case["cmd"], str(self.root))
                self.assertEqual("deny" if reason else "allow", case["want"], reason or case.get("why", ""))


if __name__ == "__main__":
    unittest.main()
