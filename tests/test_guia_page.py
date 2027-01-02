"""The interactive guide (`docs/guia/`) keeps pointing at things that exist.

`docs/guia/index.html` carries its scenes and their English text as one JSON
block; `docs/guia/es.js` holds the Spanish text by the same ids. These tests read
both, so a renamed screenshot, a unit nobody explains, a step nobody translated
or a private path left in a caption fails here instead of in front of a reader.

The guide has two paths, the applied-AI proposal (`ia`) and the thesis (`tesis`).
A chapter with a `flow` belongs to one of them; the rest are in both.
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
from morfeo.core.tesis_units import GATE_INFO, UNITS as TESIS_UNITS  # noqa: E402

GUIDE = REPO / "docs" / "guia"
PAGE = GUIDE / "index.html"
STATIC = REPO / "src" / "morfeo" / "dashboard" / "static"
BOARD = STATIC / "index.html"

#: What Morfeo prints in the terminal. The program speaks Spanish, so the English
#: page shows these lines as they are.
PRINTED = (
    "[OK] Espacio de trabajo Morfeo creado exitosamente.", "Idioma de redacción: es",
    "[OK] El kit se encuentra 100% íntegro (0 drift).", "Presiona Ctrl+C para detener el servidor.",
    "Secciones:      24 redactadas", "Bibliografía:   96 entradas (220 citas en texto)",
    "Unidad actual:  ninguna (todas las unidades aprobadas)", "Idioma de redacción: en",
    "capítulo: 70_chapter.tex", "capítulo: 79_chapter.tex", "p4: quedaron fuera del capítulo: Related Work.",
)

#: Captures of GitHub itself and of the project's own Spanish text; the rest
#: exist once per language.
SHARED = {"gh-menu", "gh-settings", "gh-list", "gh-tokens", "gh-confirm", "manuscript", "deck", "deck6", "deck16",
          "t-graph", "t-site", "t-site-map"}

#: Screens drawn by github-screens.mjs, which say that they are recreations.
DRAWN = {"gh-form", "gh-scopes", "gh-token", "site", "gh-pages", "gh-live", "t-gh-pages", "t-gh-live"}

#: Units of the SGR flow; the guide walks the base flow.
SGR_ONLY = re.compile(r"_sgr$|^fase6_3$|^fase6_47$")


def base_units() -> list[dict]:
    return [u for u in PIPELINE_UNITS if not SGR_ONLY.search(u["id"])]


def thesis_units() -> list[dict]:
    """The proposal first, then what only the final thesis adds."""
    only_final = [u for u in TESIS_UNITS if u["id"].endswith("_final")]
    return [u for u in TESIS_UNITS if u not in only_final] + only_final


def in_flow(data: dict, flow: str, key: str = "chapters") -> list[dict]:
    return [c for c in data[key] if c.get("flow", flow) == flow]


def guide_data() -> dict:
    html = PAGE.read_text(encoding="utf-8")
    block = re.search(r'<script type="application/json" id="guia-data">(.*?)</script>', html, re.S)
    assert block, "the page has no guia-data block"
    return json.loads(block.group(1))


def script_object(file: str, name: str) -> dict:
    """The object a data file assigns to `window.<name>`."""
    text = (GUIDE / file).read_text(encoding="utf-8")
    start = text.index("{", text.index(f"window.{name} ="))
    return json.JSONDecoder().raw_decode(text, start)[0]


def in_spanish(data: dict, spanish: dict) -> dict:
    """The scenes with their Spanish words, as the page builds them."""
    return {
        "chapters": [{**c, **spanish["chapters"][c["id"]],
                      "steps": [{**s, **w} for s, w in zip(c["steps"], spanish["chapters"][c["id"]]["steps"])]}
                     for c in data["chapters"]],
        "gates": [{**g, **spanish["gates"][g["id"]]} for g in data["gates"]],
        "tabs": [{**t, **spanish[key][t["tab"]]} for key in ("tabs", "tabsThesis") for t in data[key]],
    }


class GuidePage(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = PAGE.read_text(encoding="utf-8")
        cls.data = guide_data()
        cls.es = script_object("es.js", "GUIDE_ES")
        cls.spanish = in_spanish(cls.data, cls.es)
        cls.boxes = script_object("shots.js", "SHOTS")
        cls.english_boxes = script_object("shots.js", "SHOTS_EN")
        cls.tabs = [*cls.data["tabs"], *cls.data["tabsThesis"]]
        cls.steps = [(c["id"], n, s) for c in cls.data["chapters"] for n, s in enumerate(c["steps"], 1)]

    def test_direct_questions_carry_both_question_marks(self) -> None:
        titles = [text for c in self.spanish["chapters"] for text in (c["title"], c["sub"])]
        titles += [t["name"] for t in self.spanish["tabs"]] + [g["ask"] for g in self.spanish["gates"]]
        titles += [s["cap"] for c in self.spanish["chapters"] for s in c["steps"]]
        titles += [text for key, text in self.es["page"].items() if key.endswith("Title") or key == "h1"]
        opens = re.compile(r"(?:qué|quién(?:es)?|cómo|cuál(?:es)?|cuándo|cuánt[oa]s?|dónde|por qué)\b", re.I)
        bare = [t for t in titles if opens.match(t) or t.count("¿") != t.replace("**?**", "").count("?")]
        self.assertEqual(bare, [])

    def test_captions_use_no_dashes_as_brackets(self) -> None:
        prose = [re.sub(r"`[^`]*`", "", s["cap"]) for d in (self.data, self.spanish) for c in d["chapters"] for s in c["steps"]]
        self.assertEqual([p for p in prose if "—" in p or "--" in p], [])

    def test_the_page_opens_in_english_with_the_dashboard_selector(self) -> None:
        self.assertIn('<html lang="en">', self.html)
        self.assertIn("let lang = 'en'", self.html)
        select = r'<select id="langSelect" class="btn" data-lang-select[^>]*>.*?</select>'
        flat = [re.sub(r">\s+<", "><", re.search(select, page, re.S).group(0)) for page in (self.html, BOARD.read_text(encoding="utf-8"))]
        self.assertEqual(flat[0], flat[1])
        self.assertIn("const STORAGE_KEY = 'morfeo.lang'", (STATIC / "i18n.js").read_text(encoding="utf-8"))
        self.assertIn("localStorage.getItem('morfeo.lang')", self.html)

    def test_every_text_exists_in_both_languages(self) -> None:
        self.assertEqual(set(self.es["ui"]), set(self.data["ui"]))
        marked = set(re.findall(r'data-i18n="(\w+)"', self.html)) | set(re.findall(r'data-i18n-attr="[\w-]+:(\w+)"', self.html))
        self.assertEqual(set(self.es["page"]), marked)
        self.assertEqual(list(self.es["chapters"]), [c["id"] for c in self.data["chapters"]])
        self.assertEqual(list(self.es["gates"]), [g["id"] for g in self.data["gates"]])
        for key in ("tabs", "tabsThesis"):
            self.assertEqual(list(self.es[key]), [t["tab"] for t in self.data[key]])

        def figures(text: str) -> list[str]:
            return sorted(re.findall(r"\d+", re.sub(r"(?<=\d)[.,](?=\d)", "", text)))

        for chapter in self.data["chapters"]:
            words = self.es["chapters"][chapter["id"]]["steps"]
            with self.subTest(chapter=chapter["id"]):
                self.assertEqual(len(words), len(chapter["steps"]))
                for n, (step, spanish) in enumerate(zip(chapter["steps"], words), 1):
                    self.assertLessEqual(set(spanish), {"cap", "cmd", "term"}, n)
                    self.assertNotEqual(spanish["cap"], step["cap"], n)
                    self.assertEqual(figures(step["cap"]), figures(spanish["cap"]), n)
                    if "term" in spanish:
                        self.assertEqual([line[:2] for line in spanish["term"]], [line[:2] for line in step["term"]], n)
        for key, text in self.data["ui"].items():
            self.assertEqual(sorted(re.findall(r"\{\w+\}", text)), sorted(re.findall(r"\{\w+\}", self.es["ui"][key])), key)

    def test_no_spanish_is_left_in_the_english_page(self) -> None:
        html = self.html
        for line in PRINTED:
            self.assertIn(line, html)
            html = html.replace(line, "")
        self.assertEqual(re.findall(r".{0,20}[áéíóúñ¿¡«»].{0,20}", html), [])
        shown = set(re.findall(r">\s*([^<>{}]+?)\s*<", html[html.index("<body>"):]))
        spanish = {**self.es["page"], **self.es["ui"]}.values()
        english = set(self.data["ui"].values())
        self.assertEqual({t for t in spanish if t in shown and t not in english}, set())

    def test_the_terminal_lines_are_what_morfeo_prints(self) -> None:
        source = "".join((REPO / "src" / "morfeo" / "core" / f"{name}.py").read_text(encoding="utf-8") for name in ("init", "audit", "ui"))
        for line in ("Espacio de trabajo Morfeo creado exitosamente.", "Presiona Ctrl+C para detener el servidor."):
            self.assertIn(line, source)

    def test_every_board_capture_exists_in_english(self) -> None:
        used = {s["shot"] for _, _, s in self.steps if "shot" in s} | {t["shot"] for t in self.tabs}
        self.assertEqual(set(self.english_boxes), used - SHARED)
        self.assertEqual({p.stem for p in (GUIDE / "shots" / "en").iterdir()}, used - SHARED)
        for chapter, n, step in self.steps:
            if step.get("shot", "gh-menu") not in SHARED:
                with self.subTest(chapter=chapter, step=n):
                    if step.get("mark"):
                        self.assertIn(step["mark"], self.english_boxes[step["shot"]])
                    if step.get("clip"):
                        self.assertTrue((GUIDE / "shots" / "en" / f"{step['shot']}.webm").is_file())

    def test_every_step_shows_a_screen_and_says_something(self) -> None:
        for chapter, n, step in self.steps:
            with self.subTest(chapter=chapter, step=n):
                self.assertTrue(step["cap"].strip())
                self.assertIn(step["who"], {"You", "Morfeo", "Agent", "Gate", "Overview"})
                self.assertTrue(("shot" in step) != ("term" in step), "a step is a capture or a terminal")

    def test_captures_and_marks_exist(self) -> None:
        shots = [(f"{c}:{n}", s["shot"], s.get("mark"), s.get("clip")) for c, n, s in self.steps if "shot" in s]
        shots += [(f"tab {t['tab']}", t["shot"], None, None) for t in self.tabs]
        for where, shot, mark, clip in shots:
            with self.subTest(where=where, shot=shot):
                self.assertTrue((GUIDE / "shots" / f"{shot}.webp").is_file())
                self.assertIn(shot, self.boxes)
                if mark:
                    self.assertIn(mark, self.boxes[shot])
                if clip:
                    self.assertTrue((GUIDE / "shots" / f"{shot}.webm").is_file())

    def test_no_capture_is_published_unused(self) -> None:
        used = {s["shot"] for _, _, s in self.steps if "shot" in s} | {t["shot"] for t in self.tabs}
        self.assertEqual({p.stem for p in (GUIDE / "shots").iterdir() if p.is_file()} - used, set())
        spec = json.loads((GUIDE / "shots.spec.json").read_text(encoding="utf-8"))
        self.assertEqual({s["id"] for s in spec}, used)

    def test_the_base_flow_is_walked_in_order(self) -> None:
        walked = [p for c in in_flow(self.data, "ia") for p in c.get("phases", [])]
        self.assertEqual(walked, [u["id"] for u in base_units()])

    def test_every_gate_of_the_base_flow_is_explained(self) -> None:
        # The board files G0.5 under fase0 and the guide under g0_5; both agree on the set.
        real = {u["gate"] for u in base_units() if u["gate"]}
        self.assertEqual({g["id"] for g in in_flow(self.data, "ia", "gates")}, real)
        self.assertEqual({g for c in in_flow(self.data, "ia") for g in c.get("gates", [])}, real)

    def test_the_thesis_is_walked_from_the_proposal_to_the_final_document(self) -> None:
        chapters = in_flow(self.data, "tesis")
        self.assertEqual([p for c in chapters for p in c.get("phases", [])], [u["id"] for u in thesis_units()])
        gate_of = {u["id"]: u["gate"] for u in TESIS_UNITS}
        for c in chapters:
            with self.subTest(chapter=c["id"]):
                self.assertEqual(c.get("gates", []), [gate_of[p] for p in c.get("phases", []) if gate_of[p]])
        rows = in_flow(self.data, "tesis", "gates")
        self.assertEqual({g["id"] for g in rows}, {g for g in gate_of.values() if g})
        who = {g["id"]: g["by"] for g in rows}
        said = {"Revisor & Usuario": "Both", "Revisor": "Agent", "Usuario": "You"}
        self.assertEqual(who, {g: said[GATE_INFO[g]["reviewer"]] for g in who})

    def test_both_paths_share_the_preparation(self) -> None:
        shared = [c["id"] for c in self.data["chapters"] if "flow" not in c]
        self.assertEqual(shared, ["terminal", "instalar", "github"])
        self.assertEqual({c["flow"] for c in self.data["chapters"] if "flow" in c}, {"ia", "tesis"})
        self.assertEqual({g["flow"] for g in self.data["gates"]}, {"ia", "tesis"})
        self.assertEqual(re.findall(r'<button type="button" data-path="(\w+)"', self.html), ["ia", "tesis"])
        self.assertEqual(set(re.findall(r'data-flow="(\w+)"', self.html)), {"ia", "tesis"})
        inits = {f: [s["cmd"] for c in in_flow(self.data, f) for s in c["steps"] if s.get("cmd", "").startswith("morfeo init")]
                 for f in ("ia", "tesis")}
        self.assertEqual(inits["ia"][0], "morfeo init")
        self.assertEqual(inits["tesis"], ["morfeo init --flujo tesis --modalidad propuesta"])

    def test_each_path_publishes_its_page(self) -> None:
        for flow in ("ia", "tesis"):
            pages = [c for c in in_flow(self.data, flow) if c["id"].endswith("publicar")]
            with self.subTest(flow=flow):
                self.assertEqual(len(pages), 1)
                said = json.dumps(pages[0]["steps"], ensure_ascii=False)
                for part in ("gh repo create", "--public", "index.html", "**Settings**, **Pages**", "**Deploy from a branch**", "**outside**", "**Unpublish site**"):
                    self.assertIn(part, said)

    def test_the_fourth_paper_is_presented_as_a_simulation(self) -> None:
        final = [(c, n, s) for c, n, s in self.steps if c in {"tesis-final", "tesis-capitulos", "tesis-cierre"}]
        self.assertTrue(final)
        for chapter, n, step in self.steps:
            with self.subTest(chapter=chapter, step=n):
                simulated = step.get("shot", "") in {"t-link", "t-f-board", "t-f-link", "t-f-trace", "t-f-phases"}
                self.assertEqual(step.get("sim", False), simulated or chapter in {"tesis-final", "tesis-capitulos", "tesis-cierre"})
        self.assertIn("**simulation**", final[0][2]["cap"])
        self.assertIn("t(step.sim ? 'simulated'", self.html)

    def test_every_dashboard_tab_is_explained(self) -> None:
        real = set(re.findall(r'class="tab-nav__btn[^"]*" onclick="navigateTab\(\'([a-z]+)\'\)"', BOARD.read_text(encoding="utf-8")))
        self.assertTrue(real)
        self.assertEqual({t["tab"] for t in self.data["tabs"]}, real)
        hidden = re.search(r"PROPOSAL_TABS = \[([^\]]+)\]", BOARD.read_text(encoding="utf-8")).group(1)
        self.assertEqual({t["tab"] for t in self.data["tabsThesis"]}, real - set(re.findall(r"'(\w+)'", hidden)) | {"tesis"})

    def test_slash_commands_exist(self) -> None:
        known = {p.stem for p in (REPO / ".claude" / "commands").glob("*.md")}
        said = set(re.findall(r'(?<![\w/.~<:])/((?:propuesta|compilar)[a-z-]*)', json.dumps([self.data, self.spanish], ensure_ascii=False)))
        self.assertTrue(said)
        self.assertEqual(said - known, set())

    def test_github_is_connected_right_after_the_installation(self) -> None:
        for flow in ("ia", "tesis"):
            order = [c["id"] for c in in_flow(self.data, flow)]
            self.assertEqual(order[order.index("instalar") + 1], "github")
        steps = next(c["steps"] for c in self.data["chapters"] if c["id"] == "github")
        said = json.dumps(steps, ensure_ascii=False)
        for scope in ("repo", "workflow", "read:org", "gist"):
            self.assertIn(f"`{scope}`", said)
        self.assertIn("gh auth login", [s.get("cmd") for s in steps])

    def test_drawn_screens_are_labelled_as_recreations(self) -> None:
        for chapter, n, step in self.steps:
            with self.subTest(chapter=chapter, step=n):
                self.assertEqual(step.get("shot") in DRAWN, step.get("drawn", False))
        self.assertIn("step.term || step.drawn ? 'drawn' : 'real')", self.html)
        self.assertEqual((self.data["ui"]["drawn"], self.es["ui"]["drawn"]), ("Recreation", "Recreación"))

    def test_no_github_token_is_published(self) -> None:
        for path in [*GUIDE.glob("*.*"), REPO / "docs" / "github-token.md"]:
            if path.suffix in {".html", ".js", ".mjs", ".json", ".md"}:
                self.assertIsNone(re.search(r"(?:gh[a-z]_|github_pat_)\w{8,}", path.read_text(encoding="utf-8")), path.name)

    def test_nothing_private_is_published(self) -> None:
        text = "".join((GUIDE / name).read_text(encoding="utf-8") for name in ("index.html", "es.js", "shots.js"))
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
                for anchor in re.findall(re.escape(site) + r"(?:\?flow=thesis)?#([\w-]+)", text):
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
