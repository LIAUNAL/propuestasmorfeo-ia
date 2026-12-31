"""The interactive guide (`docs/guia/`) keeps pointing at things that exist.

`docs/guia/index.html` carries its scenes as one JSON block. These tests read
that block, so a renamed screenshot, a unit nobody explains or a private path
left in a caption fails here instead of in front of a reader.
"""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from morfeo.core.pipeline_units import PIPELINE_UNITS  # noqa: E402

GUIDE = REPO / "docs" / "guia"
PAGE = GUIDE / "index.html"
BOARD = REPO / "src" / "morfeo" / "dashboard" / "static" / "index.html"

#: Units of the SGR flow; the guide walks the base flow.
SGR_ONLY = re.compile(r"_sgr$|^fase6_3$|^fase6_47$")


def base_units() -> list[dict]:
    return [u for u in PIPELINE_UNITS if not SGR_ONLY.search(u["id"])]


def guide_data() -> dict:
    html = PAGE.read_text(encoding="utf-8")
    block = re.search(r'<script type="application/json" id="guia-data">(.*?)</script>', html, re.S)
    assert block, "the page has no guia-data block"
    return json.loads(block.group(1))


def boxes() -> dict:
    text = (GUIDE / "shots.js").read_text(encoding="utf-8")
    return json.loads(text[text.index("{"):].rstrip().rstrip(";"))


class GuidePage(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = PAGE.read_text(encoding="utf-8")
        cls.data = guide_data()
        cls.boxes = boxes()
        cls.steps = [(c["id"], n, s) for c in cls.data["chapters"] for n, s in enumerate(c["steps"], 1)]

    def test_direct_questions_carry_both_question_marks(self) -> None:
        titles = [text for c in self.data["chapters"] for text in (c["title"], c["sub"])]
        titles += [t["name"] for t in self.data["tabs"]] + [g["ask"] for g in self.data["gates"]]
        titles += [s["cap"] for _, _, s in self.steps]
        titles += re.findall(r"<h[1-3]>([^<]+)</h[1-3]>", self.html)
        opens = re.compile(r"(?:qué|quién(?:es)?|cómo|cuál(?:es)?|cuándo|cuánt[oa]s?|dónde|por qué)\b", re.I)
        bare = [t for t in titles if opens.match(t) or t.count("¿") != t.replace("**?**", "").count("?")]
        self.assertEqual(bare, [])

    def test_captions_use_no_dashes_as_brackets(self) -> None:
        prose = [re.sub(r"`[^`]*`", "", s["cap"]) for _, _, s in self.steps]
        self.assertEqual([p for p in prose if "—" in p or "--" in p], [])

    def test_every_step_shows_a_screen_and_says_something(self) -> None:
        for chapter, n, step in self.steps:
            with self.subTest(chapter=chapter, step=n):
                self.assertTrue(step["cap"].strip())
                self.assertIn(step["who"], {"Tú", "Morfeo", "Agente", "Gate", "Resumen"})
                self.assertTrue(("shot" in step) != ("term" in step), "a step is a capture or a terminal")

    def test_captures_and_marks_exist(self) -> None:
        shots = [(f"{c}:{n}", s["shot"], s.get("mark"), s.get("clip")) for c, n, s in self.steps if "shot" in s]
        shots += [(f"tab {t['tab']}", t["shot"], None, None) for t in self.data["tabs"]]
        for where, shot, mark, clip in shots:
            with self.subTest(where=where, shot=shot):
                self.assertTrue((GUIDE / "shots" / f"{shot}.webp").is_file())
                self.assertIn(shot, self.boxes)
                if mark:
                    self.assertIn(mark, self.boxes[shot])
                if clip:
                    self.assertTrue((GUIDE / "shots" / f"{shot}.webm").is_file())

    def test_no_capture_is_published_unused(self) -> None:
        used = {s["shot"] for _, _, s in self.steps if "shot" in s} | {t["shot"] for t in self.data["tabs"]}
        self.assertEqual({p.stem for p in (GUIDE / "shots").iterdir()} - used, set())
        spec = json.loads((GUIDE / "shots.spec.json").read_text(encoding="utf-8"))
        self.assertEqual({s["id"] for s in spec}, used)

    def test_the_base_flow_is_walked_in_order(self) -> None:
        walked = [p for c in self.data["chapters"] for p in c.get("phases", [])]
        self.assertEqual(walked, [u["id"] for u in base_units()])

    def test_every_gate_of_the_base_flow_is_explained(self) -> None:
        # The board files G0.5 under fase0 and the guide under g0_5; both agree on the set.
        real = {u["gate"] for u in base_units() if u["gate"]}
        self.assertEqual({g["id"] for g in self.data["gates"]}, real)
        self.assertEqual({g for c in self.data["chapters"] for g in c.get("gates", [])}, real)

    def test_every_dashboard_tab_is_explained(self) -> None:
        real = set(re.findall(r'class="tab-nav__btn[^"]*" onclick="navigateTab\(\'([a-z]+)\'\)"', BOARD.read_text(encoding="utf-8")))
        self.assertTrue(real)
        self.assertEqual({t["tab"] for t in self.data["tabs"]}, real)

    def test_slash_commands_exist(self) -> None:
        known = {p.stem for p in (REPO / ".claude" / "commands").glob("*.md")}
        said = set(re.findall(r'(?<![\w/.~<:])/((?:propuesta|compilar)[a-z-]*)', json.dumps(self.data, ensure_ascii=False)))
        self.assertTrue(said)
        self.assertEqual(said - known, set())

    def test_github_is_connected_right_after_the_installation(self) -> None:
        order = [c["id"] for c in self.data["chapters"]]
        self.assertEqual(order[order.index("instalar") + 1], "github")
        steps = next(c["steps"] for c in self.data["chapters"] if c["id"] == "github")
        said = json.dumps(steps, ensure_ascii=False)
        for scope in ("repo", "workflow", "read:org", "gist"):
            self.assertIn(f"`{scope}`", said)
        self.assertIn("gh auth login", [s.get("cmd") for s in steps])

    def test_drawn_screens_are_labelled_as_recreations(self) -> None:
        for chapter, n, step in self.steps:
            with self.subTest(chapter=chapter, step=n):
                self.assertEqual(step.get("shot") in {"gh-form", "gh-scopes", "gh-token"}, step.get("drawn", False))
        self.assertIn("step.term || step.drawn ? 'Recreación' : 'Captura real'", self.html)

    def test_no_github_token_is_published(self) -> None:
        for path in [*GUIDE.glob("*.*"), REPO / "docs" / "github-token.md"]:
            if path.suffix in {".html", ".js", ".mjs", ".json", ".md"}:
                self.assertIsNone(re.search(r"(?:gh[a-z]_|github_pat_)\w{8,}", path.read_text(encoding="utf-8")), path.name)

    def test_nothing_private_is_published(self) -> None:
        text = self.html + (GUIDE / "shots.js").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"/(?:home|Users)/[a-z]", text))
        self.assertIsNone(re.search(r"token=[\w-]{8,}", text))
        self.assertEqual(re.findall(r"[\w.+-]+@[\w-]+(?:\.[A-Za-z]{2,})+", text), [])

    def test_the_readme_links_the_guide(self) -> None:
        readme = (REPO / "README.md").read_text(encoding="utf-8")
        self.assertIn("https://liaunal.github.io/propuestasmorfeo-ia/", readme)
        self.assertIn("docs/guia/index.html", readme)

    def test_the_documentation_links_parts_of_the_guide_that_exist(self) -> None:
        site = "https://liaunal.github.io/propuestasmorfeo-ia/"
        docs = [REPO / "README.md", *(REPO / "docs").glob("*.md"), REPO / "docs" / "diagrams" / "README.md"]
        chapters = {c["id"]: len(c["steps"]) for c in self.data["chapters"]}
        sections = set(re.findall(r'<section id="([\w-]+)"', self.html))
        for path in docs:
            text = path.read_text(encoding="utf-8")
            with self.subTest(doc=path.name):
                self.assertIn(site, text)
                for anchor in re.findall(re.escape(site) + r"#([\w-]+)", text):
                    chapter, _, step = anchor.rpartition("-")
                    known = anchor in sections or (step.isdigit() and 1 <= int(step) <= chapters.get(chapter, 0))
                    self.assertTrue(known, anchor)
        self.assertIn(f'Documentation = "{site}"', (REPO / "pyproject.toml").read_text(encoding="utf-8"))

    def test_pages_publishes_only_the_guide(self) -> None:
        workflow = (REPO / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"^\s+path: (.+)$", workflow, re.M), ["docs/guia"])
        self.assertIn("branches: [main]", workflow)

    def test_repository_files_linked_from_the_page_exist(self) -> None:
        linked = re.findall(r"propuestasmorfeo-ia/blob/main/([^\"#]+)", self.html)
        self.assertTrue(linked)
        self.assertEqual([path for path in linked if not (REPO / path).is_file()], [])


if __name__ == "__main__":
    unittest.main()
