"""`morfeo init --preset` chooses the models of the OpenCode agents.

The option used to be stored in config.json and read by nobody, so every preset
produced the same agents.
"""

from __future__ import annotations

import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from morfeo.cli import build_parser, main
from morfeo.core.init import init_project
from morfeo.core.upgrade import upgrade_project

REPO = Path(__file__).resolve().parents[1]
GPT = {"opus": "openai/gpt-5.6-sol", "sonnet": "openai/gpt-5.6-terra", "haiku": "openai/gpt-5.6-terra"}


def models(folder: Path) -> dict[str, str]:
    return {p.stem: re.search(r"^model: (.+)$", p.read_text(encoding="utf-8"), re.M).group(1)
            for p in sorted(folder.glob("*.md"))}


class PresetTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.target = Path(tmp.name) / "p"

    def create(self, preset: str) -> dict[str, str]:
        init_project(self.target, tools={"claude", "opencode"}, preset_name=preset, quiet=True)
        return models(self.target / ".opencode" / "agents")

    def test_gpt_follows_the_tier_of_every_agent(self) -> None:
        tiers = models(REPO / ".claude" / "agents")
        built = self.create("gpt")
        self.assertGreaterEqual(len(built), 17)
        self.assertEqual(built, {name: GPT[tiers[name]] for name in built})

    def test_opencode_go_uses_its_own_provider(self) -> None:
        self.assertEqual(set(self.create("opencode-go").values()), {"opencode-go/glm-5.2"})

    def test_the_default_preset_follows_the_tiers_too(self) -> None:
        """Its old model, gpt-5.4, left the OpenCode list and every agent named it."""
        tiers = models(REPO / ".claude" / "agents")
        built = self.create("claude")
        self.assertEqual(built, {name: GPT[tiers[name]] for name in built})
        self.assertEqual(built, models(REPO / ".opencode" / "agents"))

    def test_claude_code_keeps_its_models_with_any_preset(self) -> None:
        self.create("gpt")
        self.assertEqual(models(self.target / ".claude" / "agents"), models(REPO / ".claude" / "agents"))

    def test_upgrade_repairs_a_project_created_before_the_fix(self) -> None:
        self.create("claude")
        path = self.target / ".morfeo" / "config.json"
        config = json.loads(path.read_text(encoding="utf-8"))
        config["preset"] = "opencode-go"
        path.write_text(json.dumps(config), encoding="utf-8")
        self.assertEqual(upgrade_project(self.target, quiet=True), 0)
        self.assertEqual(set(models(self.target / ".opencode" / "agents").values()), {"opencode-go/glm-5.2"})

    def test_an_unknown_preset_is_reported(self) -> None:
        self.create("claude")
        path = self.target / ".morfeo" / "config.json"
        path.write_text(json.dumps({"preset": "gtp"}), encoding="utf-8")
        run = subprocess.run([sys.executable, "scripts/gen-opencode.py"], cwd=self.target,
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertIn("gtp", run.stderr)

    def test_the_command_line_offers_exactly_the_presets_with_models(self) -> None:
        rules = json.loads((REPO / "scripts" / "gen-opencode.rules.json").read_text(encoding="utf-8"))
        init = next(a for a in build_parser()._actions if getattr(a, "choices", None) and "init" in a.choices)
        preset = next(a for a in init.choices["init"]._actions if a.dest == "preset")
        self.assertEqual(set(preset.choices), {"claude", *(n for n in rules["preset_model_maps"] if n[0] != "_")})


class UpgradeForceTests(unittest.TestCase):
    def test_force_is_accepted_and_explained_but_not_offered(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "p"
            init_project(target, tools={"claude"}, quiet=True)
            (target / "DECISIONS.md").write_text("mine", encoding="utf-8")
            err = io.StringIO()
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["upgrade", str(target), "--force"]), 0)
            self.assertIn("--force", err.getvalue())
            self.assertEqual((target / "DECISIONS.md").read_text(encoding="utf-8"), "mine")
            quiet = io.StringIO()
            with contextlib.redirect_stderr(quiet), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["upgrade", str(target)]), 0)
            self.assertEqual(quiet.getvalue(), "")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            main(["upgrade", "--help"])
        self.assertNotIn("--force", out.getvalue())


class PromptPathTests(unittest.TestCase):
    def test_no_prompt_sends_the_operator_to_a_folder_that_does_not_exist(self) -> None:
        for folder in (".claude", ".opencode", ".pi", ".agent"):
            for path in (REPO / folder).rglob("*.md"):
                with self.subTest(prompt=str(path.relative_to(REPO))):
                    self.assertNotRegex(path.read_text(encoding="utf-8"), r"cd proposal\b")


if __name__ == "__main__":
    unittest.main()
