#!/usr/bin/env python3
"""Response letter to the external jurors, and the manuscript with its changes highlighted in blue.

The letter has a fixed structure: the title with the proposal and the list of
reviewers; the thanks, with the note that the changes are highlighted in blue;
a general clarification of the cross-cutting changes; and then, on a new page
per juror, a tailored thanks and every point of that juror, each with the
juror's own words (the quote of `scripts/evaluaciones.py`) and the response
(the answer of the plan item in `scripts/plan_mejora.py`), followed by the
sections where the change can be seen: the ones the item recorded with
`resolver --ver`, or else the changed sections of the item. Number, title and
page come from `redaccion/main.toc`, so the manuscript is compiled first. The
letter never prints loose sentences of the manuscript: out of context they say
little. Applied points with no section are listed in `sin_ubicacion`. The
script writes no prose of its own beyond the fixed labels: the redactor writes
the thanks and the general clarification (`carta_textos_borrador.json`, from
`carta_paquete.json`), and `armar` assembles the letter only when every point
is answered, every text is there, no dash breaks the style rules and every
citation exists in `refs.bib`. `armar` also writes a copy of the sections with
each new paragraph in blue and `redaccion/main_cambios.tex`, which compiles it;
paragraphs that carry environments, tables or labels are listed in
`sin_resaltar` instead of being wrapped. Standard library only.

Usage:
  python3 scripts/carta_respuesta.py paquete [RUN_ROOT] [--ronda N]
  python3 scripts/carta_respuesta.py armar   [RUN_ROOT] [--ronda N]

Files: artefactos/evaluaciones/ronda-N/{carta_paquete.json,
carta_textos_borrador.json (agent, removed once used), carta_textos.json};
redaccion/respuesta/ronda-N/carta.tex, redaccion/respuesta/ronda-N/cambios/sections/
and redaccion/main_cambios.tex.

Output is JSON on stdout. Exit codes: 0 done; 1 refused by a rule or invalid
texts ({"ok": false, "code", "message"} or the list of "problemas"); 2 missing
input.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load_script(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


EVAL = _load_script("evaluaciones")
PLAN = _load_script("plan_mejora")
LANGUAGE = _load_script("language")
Refused = EVAL.Refused

LABELS = {
    "es": {"titulo": "Respuesta a las observaciones de los evaluadores", "propuesta": "Propuesta",
           "evaluadores": "Evaluadores", "azul": "Los cambios introducidos en el documento aparecen resaltados en azul, y cada respuesta indica "
                   "las secciones donde puede verse el cambio, con la página en que empiezan.",
           "aclaracion": "Aclaración general", "punto_a_punto": "A continuación se presentan las respuestas punto por punto.",
           "punto": "Punto", "respuesta": "Respuesta", "donde": "Dónde ver los cambios:", "seccion": "Sección", "capitulo": "Capítulo",
           "babel": "spanish",
           "referencias": "Referencias"},
    "en": {"titulo": "Response to the reviewers' comments", "propuesta": "Proposal", "evaluadores": "Reviewers",
           "azul": "All changes to the document are highlighted in blue, and each response lists the sections where "
                   "the change can be seen, with the page on which they start.", "aclaracion": "General clarification",
           "punto_a_punto": "The point-by-point responses follow.", "punto": "Point", "respuesta": "Response",
           "donde": "Where to see the changes:", "seccion": "Section", "capitulo": "Chapter",
           "babel": "english", "referencias": "References"},
}
TEXT_LIMITS = {"titulo": (5, 300), "agradecimiento": (20, 2000), "aclaracion_general": (20, 4000), "jurado": (10, 1500)}
DASH_RE = re.compile(r"—|--")
CITE_RE = re.compile(r"\\cite[tp]?\{([^{}]+)\}")
BIB_KEY_RE = re.compile(r"@\w+\s*\{\s*([^,\s]+)\s*,")
SPECIALS = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
            "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
UNSAFE_RE = re.compile(r"\\(?:begin|end|item|section|subsection|subsubsection|paragraph|caption|label|input|include"
                       r"|newpage|clearpage|bibliography|centering)\b|(?<!\\)&|\\\\|(?<!\\)%")
TOC_RE = re.compile(r"^\\contentsline \{(chapter|section|subsection|subsubsection)\}"
                    r"\{\\numberline \{([^{}]+)\}(.*)\}\{([^{}]*)\}\{[^{}]*\}%?$", re.MULTILINE)
HEADING_RE = re.compile(r"\\(?:chapter|section|subsection|subsubsection)(?:\[[^\]]*\])?\{(.+)\}")
PARAGRAPH_SPLIT = re.compile(r"(\n[ \t]*\n)")


def escape(text: str) -> str:
    """Plain text for LaTeX; \\cite, \\citet and \\citep commands are kept as they are."""
    out, last = [], 0
    for match in CITE_RE.finditer(text):
        out.append("".join(SPECIALS.get(c, c) for c in text[last:match.start()]))
        out.append(match.group(0))
        last = match.end()
    out.append("".join(SPECIALS.get(c, c) for c in text[last:]))
    return "".join(out)


def _out(run: Path, ronda: int) -> Path:
    return EVAL._out(run, ronda)


def _items(run: Path) -> dict[str, dict]:
    """Plan items by source, the current plan over the archived rounds."""
    paths = PLAN._paths(run)
    found: dict[str, dict] = {}
    archived = sorted(paths["planes"].glob("ronda-*.json")) if paths["planes"].is_dir() else []
    for path in archived:
        for item in json.loads(path.read_text(encoding="utf-8")).get("items", []):
            found[item["fuente"]] = item
    for item in PLAN._load(run)["items"]:
        found[item["fuente"]] = item
    return found


def build_package(run: Path, ronda: int) -> dict:
    data = EVAL._read_json(_out(run, ronda) / "observaciones.json", "OBSERVACIONES_AUSENTES",
                           "las observaciones registradas (corre evaluaciones.py registrar)")
    items = _items(run)
    missing, open_items, jurors = [], [], []
    for juror in data["jurados"]:
        points = []
        for obs in juror["observaciones"]:
            item = items.get(f"jurado:{obs['id']}")
            if item is None:
                missing.append(obs["id"])
                continue
            if item["estado"] == "abierto":
                open_items.append(item["id"])
            points.append({"observacion": obs["id"], "tipo": obs["tipo"], "cita_jurado": obs["cita"],
                           "resumen": obs["resumen"], "item": item["id"], "estado": item["estado"],
                           "respuesta": item.get("respuesta"), "citas": item.get("citas") or [],
                           "ubicaciones": item.get("ubicaciones") or [], "secciones": item.get("secciones") or [],
                           "cambios": item.get("cambios") or []})
        jurors.append({"id": juror["id"], "tratamiento": juror["tratamiento"], "tono": juror["tono"],
                       "sintesis": juror["sintesis"], "puntos": points})
    if missing:
        raise Refused("PUNTO_SIN_ITEM", f"observaciones sin ítem en el plan: {', '.join(missing)} "
                                        "(corre evaluaciones.py plan).")
    if open_items:
        raise Refused("PUNTOS_ABIERTOS", f"la carta responde cada punto; siguen abiertos: {', '.join(open_items)}.")
    transversal = [{"item": i["id"], "fuente": i["fuente"], "texto": i["texto"], "respuesta": i.get("respuesta"),
                    "cambios": i.get("cambios") or []}
                   for i in items.values() if not i["fuente"].startswith("jurado:") and i["estado"] == "aplicado"]
    return {"schema": "morfeo.carta-paquete/v1", "ronda": ronda, "lang": LANGUAGE.run_lang(run),
            "jurados": jurors, "transversales": transversal,
            "salida": (EVAL.OUT_DIR / f"ronda-{ronda}" / "carta_textos_borrador.json").as_posix()}


def package(run: Path, ronda: int | None) -> dict:
    ronda = EVAL._round(run, ronda, from_artifacts=True)
    data = build_package(run, ronda)
    EVAL._write_json(_out(run, ronda) / "carta_paquete.json", data)
    return {"ok": True, "ronda": ronda, "puntos": sum(len(j["puntos"]) for j in data["jurados"]),
            "transversales": len(data["transversales"])}


# --- Where each change is -----------------------------------------------------------

def contents(run: Path) -> dict[str, dict]:
    """Numbered headings of the compiled manuscript: {number: {nivel, titulo, pagina}}."""
    try:
        toc = (run / "redaccion" / "main.toc").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    return {m.group(2): {"nivel": m.group(1), "titulo": m.group(3).strip(), "pagina": m.group(4)}
            for m in TOC_RE.finditer(toc)}


def _plain(title: str) -> str:
    return re.sub(r"\\[A-Za-z]+\s*|[{}\s]", "", title).casefold()


def places(run: Path, point: dict, toc: dict[str, dict]) -> list[dict]:
    """Sections of a point: the recorded ones, or the heading of each changed section file of its item."""
    if point["ubicaciones"] or not point["secciones"]:
        return point["ubicaciones"]
    by_title = {_plain(entry["titulo"]): number for number, entry in reversed(list(toc.items()))}
    found = []
    for rel in point["cambios"]:
        path = run / "redaccion" / rel
        heading = HEADING_RE.search(path.read_text(encoding="utf-8", errors="replace")) if path.is_file() else None
        number = by_title.get(_plain(heading.group(1))) if heading else None
        if number:
            found.append({"seccion": number, "que": ""})
    return found


# --- Validation ---------------------------------------------------------------------

def _problem(problems: list, code: str, where: str, message: str) -> None:
    problems.append({"codigo": code, "donde": where, "mensaje": message})


def _check_text(problems: list, where: str, value, kind: str) -> None:
    low, high = TEXT_LIMITS[kind]
    if not isinstance(value, str) or not value.strip():
        _problem(problems, "TEXTO_FALTANTE", where, "falta este texto de la carta.")
    elif not low <= len(value.strip()) <= high:
        _problem(problems, "TEXTO_INVALIDO", where, f"entre {low} y {high} caracteres.")
    elif DASH_RE.search(value):
        _problem(problems, "RAYA_PROHIBIDA", where, "sin rayas ni dobles guiones: usa comas, punto y coma o paréntesis.")


def validate(run: Path, package_data: dict, texts) -> list[dict]:
    problems: list[dict] = []
    if not isinstance(texts, dict):
        _problem(problems, "ESQUEMA_INVALIDO", "raíz", "los textos son un objeto JSON.")
        return problems
    if texts.get("schema") != "morfeo.carta-textos/v1":
        _problem(problems, "ESQUEMA_INVALIDO", "schema", "debe ser morfeo.carta-textos/v1.")
    if texts.get("ronda") != package_data["ronda"]:
        _problem(problems, "RONDA_DISTINTA", "ronda", f"la carta es de la ronda {package_data['ronda']}.")
    for key in ("titulo", "agradecimiento", "aclaracion_general"):
        _check_text(problems, key, texts.get(key), key)
    per_juror = texts.get("jurados") if isinstance(texts.get("jurados"), dict) else {}
    ids = [j["id"] for j in package_data["jurados"]]
    for juror_id in ids:
        _check_text(problems, f"jurados.{juror_id}", per_juror.get(juror_id), "jurado")
    for juror_id in per_juror:
        if juror_id not in ids:
            _problem(problems, "JURADO_DESCONOCIDO", f"jurados.{juror_id}", "no es un jurado de la ronda.")
    try:
        bib = (run / "redaccion" / "refs.bib").read_text(encoding="utf-8", errors="replace")
    except OSError:
        bib = ""
    known = set(BIB_KEY_RE.findall(bib))
    prose = [texts.get("agradecimiento"), texts.get("aclaracion_general"), *per_juror.values(),
             *(p["respuesta"] for j in package_data["jurados"] for p in j["puntos"]),
             *(t["respuesta"] for t in package_data["transversales"])]
    unknown = sorted({k.strip() for text in prose if isinstance(text, str)
                      for match in CITE_RE.finditer(text) for k in match.group(1).split(",")} - known)
    if unknown:
        _problem(problems, "CITA_BIB_DESCONOCIDA", "citas", f"claves que no están en refs.bib: {', '.join(unknown)}.")
    named = [(p["item"], u["seccion"]) for j in package_data["jurados"] for p in j["puntos"] for u in p["ubicaciones"]]
    toc = contents(run)
    if named and not toc:
        _problem(problems, "MANUSCRITO_SIN_COMPILAR", "redaccion/main.toc",
                 "la carta toma de ahí el título y la página de cada sección: compila main.tex primero.")
    else:
        for item, number in named:
            if number not in toc:
                _problem(problems, "SECCION_DESCONOCIDA", item, f"la sección {number} no está en el manuscrito compilado.")
    return problems


# --- Letter -------------------------------------------------------------------------

def render(package_data: dict, texts: dict, toc: dict[str, dict]) -> str:
    labels = LABELS.get(package_data["lang"], LABELS["es"])
    cites = any(CITE_RE.search(p.get("respuesta") or "") for j in package_data["jurados"] for p in j["puntos"]) or \
        any(CITE_RE.search(texts.get(k) or "") for k in ("agradecimiento", "aclaracion_general")) or \
        any(CITE_RE.search(v) for v in texts["jurados"].values())
    lines = [r"\documentclass[11pt,a4paper]{article}", r"\usepackage[utf8]{inputenc}", r"\usepackage[T1]{fontenc}",
             rf"\usepackage[{labels['babel']}]{{babel}}", r"\usepackage[margin=2.5cm]{geometry}",
             r"\usepackage{natbib}", r"\setlength{\parskip}{0.6em}",
             r"\setlength{\parindent}{0pt}", r"\begin{document}", "",
             r"\begin{center}", rf"{{\Large\bfseries {escape(labels['titulo'])}}}\\[0.6em]",
             rf"{labels['propuesta']}: \emph{{{escape(texts['titulo'])}}}", r"\end{center}", "",
             rf"\textbf{{{labels['evaluadores']}:}}", r"\begin{itemize}"]
    lines += [rf"  \item {escape(j['tratamiento'])}" for j in package_data["jurados"]]
    lines += [r"\end{itemize}", "", escape(texts["agradecimiento"]) + " " + escape(labels["azul"]), "",
              rf"\section*{{{labels['aclaracion']}}}", escape(texts["aclaracion_general"]), "",
              escape(labels["punto_a_punto"]), ""]
    for juror in package_data["jurados"]:
        lines += [r"\clearpage", rf"\section*{{{escape(juror['tratamiento'])}}}",
                  escape(texts["jurados"][juror["id"]]), ""]
        for n, point in enumerate(juror["puntos"], 1):
            lines += [rf"\paragraph{{{labels['punto']} {n}.}}", r"\begin{quote}\itshape",
                      escape(point["cita_jurado"]), r"\end{quote}", "",
                      rf"\paragraph{{{labels['respuesta']}.}} {escape(point['respuesta'] or '')}", ""]
            if point["ubicaciones"]:
                lines += [escape(labels["donde"]) + r"\nopagebreak", r"\begin{itemize}"]
                for place in point["ubicaciones"]:
                    entry = toc[place["seccion"]]
                    kind = labels["capitulo" if entry["nivel"] == "chapter" else "seccion"]
                    what = f": {escape(place['que'])}" if place["que"] else ""
                    lines.append(rf"  \item {kind} {place['seccion']}, \emph{{{entry['titulo']}}} (p.~{entry['pagina']}){what}.")
                lines += [r"\end{itemize}", ""]
    if cites:
        lines += [rf"\renewcommand{{\refname}}{{{labels['referencias']}}}", r"\bibliographystyle{apalike}",
                  r"\bibliography{../../refs}", ""]
    lines.append(r"\end{document}")
    return "\n".join(lines) + "\n"


# --- Manuscript with the changes in blue --------------------------------------------------

def mark_paragraphs(old: str, new: str) -> tuple[str, int]:
    """`new` with every paragraph absent from `old` wrapped in blue, and how many could not be wrapped."""
    seen = {" ".join(p.split()) for p in PARAGRAPH_SPLIT.split(old) if p.strip()}
    out, skipped = [], 0
    for part in PARAGRAPH_SPLIT.split(new):
        if not part.strip() or PARAGRAPH_SPLIT.fullmatch(part) or " ".join(part.split()) in seen:
            out.append(part)
            continue
        if UNSAFE_RE.search(part):
            skipped += 1
            out.append(part)
            continue
        body = part.rstrip()
        out.append("{\\color{blue}" + body.lstrip() + "}" + part[len(body):])
    return "".join(out), skipped


def mark_manuscript(run: Path, ronda: int) -> dict:
    plan = PLAN._load(run)
    iteration = (plan.get("aprobado") or {}).get("iteracion")
    if iteration is None:
        raise Refused("SIN_COPIA", "no hay copia del manuscrito: el plan no está aprobado.")
    before = PLAN._paths(run)["iteraciones"] / f"{iteration:02d}" / "redaccion"
    red = run / "redaccion"
    target = red / "respuesta" / f"ronda-{ronda}" / "cambios" / "sections"
    if target.exists():
        shutil.rmtree(target)
    if (red / "sections").is_dir():
        shutil.copytree(red / "sections", target)
    diff = PLAN.changes(run, iteration, plan)
    unwrapped, marked = [], []
    for rel in diff["modificados"] + diff["nuevos"]:
        if not rel.startswith("sections/"):
            continue
        old_path = before / rel
        old = old_path.read_text(encoding="utf-8") if old_path.is_file() else ""
        text, skipped = mark_paragraphs(old, (red / rel).read_text(encoding="utf-8"))
        (target / rel[len("sections/"):]).write_text(text, encoding="utf-8")
        marked.append(rel)
        if skipped:
            unwrapped.append(rel)
    main = red / "main.tex"
    if main.is_file():
        text = main.read_text(encoding="utf-8").replace("{sections/", f"{{respuesta/ronda-{ronda}/cambios/sections/")
        (red / "main_cambios.tex").write_text(text, encoding="utf-8")
    return {"marcados": sorted(marked), "sin_resaltar": sorted(unwrapped)}


def assemble(run: Path, ronda: int | None) -> dict:
    ronda = EVAL._round(run, ronda, from_artifacts=True)
    data = build_package(run, ronda)
    draft = _out(run, ronda) / "carta_textos_borrador.json"
    if not draft.is_file():
        raise Refused("TEXTOS_AUSENTES", f"el redactor escribe {draft.relative_to(run)} a partir de carta_paquete.json.", 2)
    try:
        texts = json.loads(draft.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return {"ok": False, "problemas": [{"codigo": "JSON_INVALIDO", "donde": draft.name, "mensaje": str(exc)}]}
    problems = validate(run, data, texts)
    if problems:
        return {"ok": False, "problemas": problems}
    toc = contents(run)
    points = [p for j in data["jurados"] for p in j["puntos"]]
    for point in points:
        point["ubicaciones"] = places(run, point, toc)
    unplaced = [p["item"] for p in points if p["estado"] == "aplicado" and not p["ubicaciones"]]
    letter = run / "redaccion" / "respuesta" / f"ronda-{ronda}" / "carta.tex"
    letter.parent.mkdir(parents=True, exist_ok=True)
    letter.write_text(render(data, texts, toc), encoding="utf-8")
    marks = mark_manuscript(run, ronda)
    EVAL._write_json(_out(run, ronda) / "carta_textos.json", texts)
    draft.unlink()
    return {"ok": True, "ronda": ronda, "problemas": [], "carta": letter.relative_to(run).as_posix(),
            "manuscrito_cambios": "redaccion/main_cambios.tex", "sin_ubicacion": unplaced, **marks}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    verbs = parser.add_subparsers(dest="verb", required=True)
    for name in ("paquete", "armar"):
        sub = verbs.add_parser(name)
        sub.add_argument("run_root", nargs="?", metavar="RUN_ROOT")
        sub.add_argument("--ronda", type=int)
    args = parser.parse_args(argv)
    try:
        run = Path(args.run_root) if args.run_root else EVAL.REC._active_run()
        if not run.is_dir():
            raise Refused("CORRIDA_AUSENTE", f"no existe la corrida {run}.", 2)
        result = package(run, args.ronda) if args.verb == "paquete" else assemble(run, args.ronda)
    except (Refused, PLAN.Refused) as refusal:
        print(json.dumps({"ok": False, "code": refusal.code, "message": refusal.message}, ensure_ascii=False))
        return refusal.exit_code
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
