#!/usr/bin/env python3
"""HTML of the graduate defense deck: one self-contained file.

`scripts/presentacion.py` calls `render(deck, ...)`. Styles, navigation and
MathJax 3.2.2 (`scripts/assets/presentacion/`) are embedded, and so are the
figures, so the file opens without a server or a network. The look and the way
equations are handled come from LIAUNAL/presentacion-piml: `$...$` inline,
`$$...$$` in an equation box, typeset slide by slide.
"""

from __future__ import annotations

import base64
import json
import re
from html import escape
from pathlib import Path
from typing import Any

ASSETS = Path(__file__).resolve().parent / "assets" / "presentacion"
MATHJAX = "mathjax-tex-svg-full.js"
IMAGE_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".svg": "image/svg+xml"}
REFS_PER_SLIDE = 12
ROOMY_TEXT = 900  # characters below which a slide gets the larger type

# (id, Spanish label, English label, tone). The order is the order of the deck.
MODULES = (
    ("portada", "Portada", "Cover", "cyan"),
    ("motivacion", "Motivación", "Motivation", "green"),
    ("problema", "Problema", "Problem statement", "red"),
    ("estado_arte", "Estado del arte", "State of the art", "purple"),
    ("objetivos", "Objetivos", "Aims", "blue"),
    ("aportes", "Aportes", "Contributions", "magenta"),
    ("datos", "Datos", "Data", "cyan"),
    ("propuesta", "Metodología", "Methodology", "orange"),
    ("resultados", "Resultados esperados", "Expected results", "green"),
    ("productos", "Productos", "Products", "yellow"),
    ("conclusiones", "Conclusiones", "Conclusions", "blue"),
    ("cierre", "Cierre", "Closing", "cyan"),
    ("referencias", "Referencias", "References", "purple"),
    ("respaldo", "Respaldo", "Backup", "yellow"),
)
MODULE_IDS = tuple(m[0] for m in MODULES)
GENERATED = ("portada", "cierre", "referencias")
FINAL_LABELS = {"propuesta": ("Propuesta y resultados", "Proposal and results")}

WORDS = {
    "es": {"contenido": "Contenido", "gracias": "Gracias", "referencias": "Referencias", "fuente": "Fuente",
           "autor": "Autor", "director": "Dirección", "pendiente": "[Por definir]", "anterior": "Anterior",
           "siguiente": "Siguiente", "modulos": "Módulos", "sin_fecha": "s. f.", "y": "y",
           "borrador": "Borrador automático", "desactualizada": "El manuscrito cambió",
           "borrador_ayuda": "Texto extraído del manuscrito. /propuesta-presentacion lo redacta para exponer.",
           "desactualizada_ayuda": "Vuelve a ejecutar /propuesta-presentacion para ponerla al día."},
    "en": {"contenido": "Outline", "gracias": "Thank you", "referencias": "References", "fuente": "Source",
           "autor": "Author", "director": "Advisor", "pendiente": "[To be defined]", "anterior": "Previous",
           "siguiente": "Next", "modulos": "Modules", "sin_fecha": "n.d.", "y": "&",
           "borrador": "Automatic draft", "desactualizada": "The manuscript changed",
           "borrador_ayuda": "Text extracted from the manuscript. /propuesta-presentacion writes it for the talk.",
           "desactualizada_ayuda": "Run /propuesta-presentacion again to bring it up to date."},
}

ACCENTS = {"'": "\u0301", "`": "\u0300", "^": "\u0302", '"': "\u0308", "~": "\u0303"}
CITE_RE = re.compile(r"\\cite(?P<kind>[a-z]*)\*?(?:\[[^\]]*\]){0,2}\{(?P<keys>[^}]*)\}")
MATH_RE = re.compile(r"\$\$.+?\$\$|(?<!\\)\$(?:\\.|[^$\\])+\$|\\\(.+?\\\)|\\\[.+?\\\]", re.S)


# --- LaTeX to text --------------------------------------------------------------

def plain(text: str) -> str:
    """LaTeX text without its markup: accents, dashes, escapes. Math and \\cite stay."""
    import unicodedata

    def accent(match: re.Match) -> str:
        letter = match.group(2) or match.group(3)
        letter = {"\\i": "i", "\\j": "j"}.get(letter, letter)
        return unicodedata.normalize("NFC", letter + ACCENTS[match.group(1)])

    text = re.sub(r"\\(['`^\"~])\s*(?:\{(\\?[A-Za-z])\}|(\\i|\\j|[A-Za-z]))", accent, text)
    text = re.sub(r"\\c\{([cC])\}", lambda m: "ç" if m.group(1) == "c" else "Ç", text)
    text = re.sub(r"\\(?:textbf|bfseries)\{([^{}]*)\}", r"**\1**", text)
    text = re.sub(r"\\(?:emph|textit)\{([^{}]*)\}", r"*\1*", text)
    text = re.sub(r"\\(?:label|index|footnote|vspace|hspace)\*?\{[^{}]*\}", "", text)
    text = re.sub(r"\\(?:texttt|textrm|textsc|textsf|mbox|url|text)\{([^{}]*)\}", r"\1", text)
    text = text.replace("---", ", ").replace("--", "–").replace("``", "«").replace("''", "»")
    text = re.sub(r"(?<!\\)~", " ", text)
    text = re.sub(r"\\([%&_#])", r"\1", text)
    text = re.sub(r"\\[,;:! ]", " ", text)
    return text


def outside_math(text: str, change) -> str:
    """`change` applied to everything but the math segments."""
    out, position = [], 0
    for match in MATH_RE.finditer(text):
        out += [change(text[position:match.start()]), match.group(0)]
        position = match.end()
    return "".join(out + [change(text[position:])])


# --- Bibliography ---------------------------------------------------------------

def parse_bib(text: str) -> dict[str, dict[str, str]]:
    """Entries of a .bib as {key: {field: value}}, with nested braces."""
    entries: dict[str, dict[str, str]] = {}
    for match in re.finditer(r"^[ \t]*@(\w+)\s*\{\s*([^,\s{}]+)\s*,", text, re.M):
        if match.group(1).lower() in ("comment", "string", "preamble"):
            continue
        fields: dict[str, str] = {}
        position = match.end()
        while field := re.compile(r"\s*,?\s*([A-Za-z][\w-]*)\s*=\s*").match(text, position):
            start = field.end()
            if text[start:start + 1] == "{":
                depth, end = 0, start
                while end < len(text):
                    if text[end] == "\\":
                        end += 2
                        continue
                    depth += {"{": 1, "}": -1}.get(text[end], 0)
                    end += 1
                    if depth == 0:
                        break
                value = text[start + 1:end - 1]
            elif text[start:start + 1] == '"':
                end = text.find('"', start + 1) + 1 or len(text)
                value = text[start + 1:end - 1]
            else:
                bare = re.compile(r"[^,}\s]*").match(text, start)
                end, value = bare.end(), bare.group(0)
            fields[field.group(1).lower()] = re.sub(r"\s+", " ", value).strip()
            position = end
        entries[match.group(2)] = fields
    return entries


def _clean(value: str) -> str:
    return re.sub(r"[{}]", "", plain(value)).replace("*", "").strip()


def surnames(entry: dict[str, str]) -> list[str]:
    names = []
    for raw in re.split(r"\s+and\s+", entry.get("author") or entry.get("editor") or ""):
        raw = raw.strip()
        if not raw:
            continue
        if raw == "others":  # BibTeX for "et al.": never one more name
            names += ["", ""]
        elif raw.startswith("{") and raw.endswith("}"):
            names.append(_clean(raw))
        elif "," in raw:
            names.append(_clean(raw.split(",", 1)[0]))
        else:
            names.append(_clean(raw).split()[-1])
    return names


def cite_text(entry: dict[str, str] | None, key: str, lang: str) -> tuple[str, str]:
    """(authors, year) of a citation, author-year as in the manuscript."""
    if entry is None:
        return key, "?"
    names = surnames(entry) or [key]
    joined = names[0] if len(names) == 1 else (
        f"{names[0]} {WORDS[lang]['y']} {names[1]}" if len(names) == 2 else f"{names[0]} et al.")
    return joined, _clean(entry.get("year", "")) or WORDS[lang]["sin_fecha"]


def reference_line(entry: dict[str, str], key: str, lang: str) -> str:
    authors = []
    for raw in re.split(r"\s+and\s+", entry.get("author") or entry.get("editor") or key):
        if raw.strip() == "others":
            authors.append("et al.")
        elif "," in raw and not raw.startswith("{"):
            last, first = raw.split(",", 1)
            initials = " ".join(f"{w[0]}." for w in _clean(first).replace("-", " ").split() if w)
            authors.append(f"{_clean(last)}, {initials}".strip(" ,"))
        else:
            authors.append(_clean(raw))
    if len(authors) > 6:
        authors = authors[:6] + ["et al."]
    where = _clean(entry.get("journal") or entry.get("booktitle") or entry.get("publisher") or "")
    year = _clean(entry.get("year", "")) or WORDS[lang]["sin_fecha"]
    line = f"{escape(', '.join(authors))} ({escape(year)}). {escape(_clean(entry.get('title', key)).rstrip('.'))}."
    if where:
        line += f" <em>{escape(where)}</em>."
    if entry.get("doi"):
        line += f" doi:{escape(_clean(entry['doi']).removeprefix('https://doi.org/'))}"
    return line


# --- Pieces of a slide ------------------------------------------------------------

class Renderer:
    def __init__(self, bib: dict[str, dict[str, str]], lang: str) -> None:
        self.bib, self.lang, self.cited = bib, lang, []

    def _cite(self, match: re.Match) -> str:
        parts = []
        for key in (k.strip() for k in match.group("keys").split(",")):
            if not key:
                continue
            if key in self.bib and key not in self.cited:
                self.cited.append(key)
            who, year = cite_text(self.bib.get(key), key, self.lang)
            parts.append(f"{who} ({year})" if match.group("kind") == "t" else f"{who}, {year}")
        text = "; ".join(parts)
        return text if match.group("kind") == "t" else f"({text})"

    def inline(self, text: str) -> str:
        """Slide text to HTML: **bold**, *italics*, \\citep/\\citet; `$...$` is left for MathJax."""
        def words(chunk: str) -> str:
            out, position = [], 0
            for match in CITE_RE.finditer(chunk):
                out += [marks(chunk[position:match.start()]), f'<span class="cite">{escape(self._cite(match))}</span>']
                position = match.end()
            return "".join(out + [marks(chunk[position:])])

        def marks(chunk: str) -> str:
            chunk = escape(chunk, quote=False)
            chunk = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", chunk)
            return re.sub(r"(?<!\*)\*([^*\s][^*]*)\*", r"<em>\1</em>", chunk)

        out, position = [], 0
        for match in MATH_RE.finditer(text):
            out += [words(text[position:match.start()]), escape(match.group(0), quote=False)]
            position = match.end()
        return "".join(out + [words(text[position:])])

    def bullets(self, items: list[str]) -> str:
        return '<ul class="slide-list">' + "".join(f"<li>{self.inline(i)}</li>" for i in items) + "</ul>" if items else ""

    def equations(self, items: list[dict]) -> str:
        boxes = []
        for eq in items:
            heading = f'<p class="eq-heading">{self.inline(eq["titulo"])}</p>' if eq.get("titulo") else ""
            note = f'<p class="eq-conn">{self.inline(eq["nota"])}</p>' if eq.get("nota") else ""
            tex = escape(eq["tex"].strip(), quote=False)
            boxes.append(f'<div class="eq-box">{heading}<div class="eq-display">$${tex}$$</div>{note}</div>')
        return f'<div class="math-stack">{"".join(boxes)}</div>' if boxes else ""

    def table(self, rows: list[list[str]]) -> str:
        if not rows:
            return ""
        head = "".join(f"<th>{self.inline(c)}</th>" for c in rows[0])
        body = "".join("<tr>" + "".join(f"<td>{self.inline(c)}</td>" for c in row) + "</tr>" for row in rows[1:])
        return f'<table class="reading-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'

    def cards(self, cards: list[dict], active: int | None) -> str:
        if not cards:
            return ""
        framework = active is not None
        classes = "cards" + (" is-framework" if framework else "") + (" has-active" if active else "")
        style = f' style="--n: {len(cards)}"' if framework else ""
        body = "".join(
            f'<div class="card{" is-active" if active == n else ""}"><h3>{self.inline(card["titulo"])}</h3>'
            + (f'<p>{self.inline(card["texto"])}</p>' if card.get("texto") else "")
            + self.bullets(card.get("vinetas") or []) + "</div>"
            for n, card in enumerate(cards, start=1))
        return f'<div class="{classes}"{style}>{body}</div>'

    def body(self, slide: dict) -> str:
        parts = [self.inline_block(slide)]
        parts += [
            f'<div class="statement">{self.inline(slide["destacado"])}</div>' if slide.get("destacado") else "",
            self.bullets(slide.get("vinetas") or []),
            self.cards(slide.get("tarjetas") or [], slide.get("activo")),
            self.equations(slide.get("ecuaciones") or []),
            self.table(slide.get("tabla") or []),
            f'<p class="takeaway">{self.inline(slide["mensaje"])}</p>' if slide.get("mensaje") else "",
        ]
        return "".join(parts)

    def inline_block(self, slide: dict) -> str:
        kicker = f'<p class="slide-kicker">{self.inline(slide["antetitulo"])}</p>' if slide.get("antetitulo") else ""
        return f'{kicker}<h2>{self.inline(slide["titulo"])}</h2>'


def data_uri(path: Path) -> str:
    return f"data:{IMAGE_TYPES[path.suffix.lower()]};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def _asset(name: str, closing: str) -> str:
    """An embedded asset; one that would close its own tag breaks the page, so it is refused."""
    text = (ASSETS / name).read_text(encoding="utf-8")
    if closing in text.lower():
        raise ValueError(f"{name} contains {closing}: it cannot be embedded")
    return text


def _article(slide_id: str, module: str, tone: str, title: str, inner: str, classes: str = "") -> str:
    math = " data-math" if MATH_RE.search(inner) else ""
    return (f'<article class="slide{(" " + classes) if classes else ""}" id="s-{escape(slide_id)}" '
            f'data-module="{module}" data-tone="{tone}" aria-label="{escape(title)}"{math}>{inner}</article>')


def label_of(module: str, lang: str, modalidad: str) -> str:
    if modalidad == "final" and module in FINAL_LABELS:
        return FINAL_LABELS[module][lang == "en"]
    return next(m[2] if lang == "en" else m[1] for m in MODULES if m[0] == module)


def render(deck: dict[str, Any], redaccion: Path, bib: dict[str, dict[str, str]], lang: str,
           macros: dict[str, Any] | None = None, desactualizada: bool = False, deck_id: str = "") -> str:
    """The whole page. `deck` is a valid deck of `scripts/presentacion.py`."""
    words, modalidad = WORDS[lang], deck.get("modalidad", "propuesta")
    tones = {m[0]: m[3] for m in MODULES}
    draw = Renderer(bib, lang)
    cover = deck.get("portada") or {}
    title = deck.get("titulo") or words["pendiente"]
    articles: dict[str, list[str]] = {m: [] for m in MODULE_IDS}

    for slide in deck["diapositivas"]:
        module, figure = slide["modulo"], slide.get("figura")
        body = draw.body(slide)
        if slide.get("fuente") and deck.get("estado") == "borrador":  # for the author, never for the jury
            body += f'<p class="slide-source">{words["fuente"]}: {escape(slide["fuente"])}</p>'
        more = any(slide.get(k) for k in ("vinetas", "tarjetas", "ecuaciones", "tabla", "mensaje"))
        inner = f'<div class="slide-content{" is-centered" if slide.get("destacado") and not more and not figure else ""}">{body}</div>'
        roomy = len(re.sub(r"<[^>]+>", "", body)) < ROOMY_TEXT and len(slide.get("ecuaciones") or []) < 3 \
            and len(slide.get("vinetas") or []) < 6
        if figure:
            caption = f'<figcaption>{draw.inline(figure["leyenda"])}</figcaption>' if figure.get("leyenda") else ""
            inner += (f'<figure class="slide-figure"><img src="{data_uri(redaccion / figure["archivo"])}" '
                      f'alt="{escape(slide["titulo"])}" />{caption}</figure>')
        articles[module].append(_article(slide["id"], module, tones[module], slide["titulo"], inner,
                                         ("" if more or slide.get("destacado") else "is-figure") if figure
                                         else ("is-wide is-roomy" if roomy else "is-wide")))

    # Each logo is embedded once, in the footer; deck.js copies it to the cover and the closing slide.
    logos = "".join(f'<img data-logo="{n}" alt="{alt}" />' for n, (_, alt) in enumerate(_logos(redaccion)))
    people = "".join(f"<span>{draw.inline(line)}</span>" for line in cover.get("lineas") or [])
    author = draw.inline(cover.get("autor") or words["pendiente"])
    date = f'<span class="cover-year">{draw.inline(cover["fecha"])}</span>' if cover.get("fecha") else ""
    articles["portada"] = [_article("portada", "portada", "cyan", label_of("portada", lang, modalidad), f"""
<div class="cover-content"><p class="cover-project">{draw.inline(title)}</p>
<div class="cover-logos">{logos}</div>
<p class="cover-meta"><span class="cover-author">{author}</span>{people}{date}</p></div>""", "is-cover")]
    articles["cierre"] = [_article("cierre", "cierre", "cyan", words["gracias"], f"""
<div class="cover-content"><p class="cover-project">{words["gracias"]}</p>
<p class="cover-subtitle">{draw.inline(title)}</p><div class="cover-logos">{logos}</div>
<p class="cover-meta"><span class="cover-author">{author}</span></p></div>""", "is-cover")]
    refs = [reference_line(bib[key], key, lang) for key in sorted(draw.cited, key=lambda k: (surnames(bib[k]) or [k])[0].lower())]
    for start in range(0, len(refs), REFS_PER_SLIDE):
        items = "".join(f"<li>{line}</li>" for line in refs[start:start + REFS_PER_SLIDE])
        articles["referencias"].append(_article(
            f"referencias-{start // REFS_PER_SLIDE + 1}", "referencias", tones["referencias"], words["referencias"],
            f'<div class="slide-content"><h2>{words["referencias"]}</h2><ul class="slide-references">{items}</ul></div>',
            "is-wide is-references"))

    present = [m for m in MODULE_IDS if articles[m]]
    entries = "".join(
        f'<li><button type="button" data-goto="{m}"><span>{n}</span>{label_of(m, lang, modalidad)}</button></li>'
        for n, m in enumerate([m for m in present if m not in ("portada", "cierre", "respaldo")], start=1))
    articles["portada"].append(_article("contenido", "portada", "cyan", words["contenido"],
        f'<div class="slide-content"><h2>{words["contenido"]}</h2><ol class="toc">{entries}</ol></div>', "is-wide is-roomy"))

    rail = "".join(
        f'<div class="rail-module" data-module="{m}"><button type="button" class="rail-title">'
        f'{label_of(m, lang, modalidad)}</button><div class="rail-dots"></div></div>' for m in present)
    status = ""
    state = "borrador" if deck.get("estado") == "borrador" else ("desactualizada" if desactualizada else "")
    if state:
        status = f'<span class="deck-status" data-status="{state}" title="{words[state + "_ayuda"]}">{words[state]}</span>'
    config = {
        "tex": {"inlineMath": [["$", "$"], ["\\(", "\\)"]], "displayMath": [["$$", "$$"], ["\\[", "\\]"]],
                "processEscapes": True, "macros": macros or {}},
        "options": {"enableMenu": False},
        "svg": {"fontCache": "local"},
        "startup": {"typeset": False},
    }
    slides = "\n".join(a for m in present for a in articles[m])
    footer_logos = "".join(
        f'<img class="controls-logo" id="logo-{n}" src="{data_uri(path)}" alt="{alt}" />'
        for n, (path, alt) in enumerate(_logos(redaccion)))
    running = escape(_clean(re.sub(r"\$", "", deck.get("titulo_corto") or title)))
    config_js = json.dumps(config, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<title>{running}</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&amp;family=Source+Serif+4:wght@500;700&amp;display=swap" rel="stylesheet" />
<style>{_asset("deck.css", "</style")}</style>
</head>
<body>
<div class="ambient"></div>
<div class="deck-app" data-deck="{escape(deck_id)}">
<nav class="rail" aria-label="{words["modulos"]}">{rail}</nav>
<div class="stage-layout"><main class="viewport">
{slides}
</main></div>
<footer class="deck-controls">
<p class="running-title">{running}</p>{status}{footer_logos}
<button type="button" id="prev" class="ghost" aria-label="{words["anterior"]}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5 L8 12 L15 19" /></svg></button>
<span id="counter"></span>
<button type="button" id="next" class="solid" aria-label="{words["siguiente"]}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5 L16 12 L9 19" /></svg></button>
</footer>
</div>
<script>window.MathJax = {config_js};</script>
<script>{_asset(MATHJAX, "</script")}</script>
<script>{_asset("deck.js", "</script")}</script>
</body>
</html>
"""


def _logos(redaccion: Path) -> list[tuple[Path, str]]:
    """The shield and the lab logo of the run; the thesis template keeps its shield beside main.tex."""
    found = []
    for names, alt in ((("logos/logo_unal.png", "logos/escudo_unal.png", "escudo_unal.jpg"), "Universidad Nacional de Colombia"),
                       (("logos/logo_labIA.png",), "LabIA")):
        path = next((redaccion / n for n in names if (redaccion / n).is_file()), None)
        if path:
            found.append((path, alt))
    return found
