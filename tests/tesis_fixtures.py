"""Synthetic thesis workspace and papersmith projects for the thesis tests."""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

PAPER = r"""\documentclass[11pt]{article}
\usepackage[numbers]{natbib}
\usepackage{booktabs}
\usepackage{wasysym}
\newcolumntype{Y}{>{\raggedright\arraybackslash}X}
\newcommand{\model}{GateNet}
\newcommand{\unused}{never}
\DeclareMathOperator{\softmax}{softmax}
\title{\Large\textbf{Reliability-Gated Fusion of Field Views}}
\begin{document}
\begin{abstract}A paper.\end{abstract}
\section{Introduction}\label{sec:introduction}
%% paper-writing block introduction.slot-1 begin sha256=abc
Sensors fail in the field \cite{alfa2021}, as \citet{beta2022} show. \Cref{sec:rw} reviews the methods.
%% paper-writing block introduction.slot-1 end
\section{Related Work}\label{sec:rw}
Fusion methods \cite{gamma2020} reach 77.7\%.
\section{Materials and Methods}
\input{methods}
\section{Results}
\model{} reaches 91.4\% on 1,240 plots (\cref{fig:main}, \cref{eq:gate}).
\begin{figure*}[t]\centering\includegraphics[width=0.8\linewidth]{Figures/main}\caption{Accuracy.}\label{fig:main}\end{figure*}
\section{Conclusions}\label{sec:conclusions}
This paper proposed \model{}, a fusion model that weights every view by its reliability before the prediction. The gate kept
the accuracy when one view failed, with 91.4\% on the field dataset, and it named the failed view in each plot. The model
needs views that were aligned beforehand, so its use in plots without georeference remains open. Future work will extend the
gate to more crops, to other sensors and to seasons that the training data did not cover, with the same evaluation protocol.
\section*{Acknowledgments}
Grant 55555.
\bibliographystyle{unsrt}
\bibliography{refs}
\end{document}
"""
METHODS = "The gate is\n\\begin{equation}\\label{eq:gate} g = \\softmax(z) \\end{equation}\n"
BIB = """@article{alfa2021, title={Failing {Sensors}}, author={Alfa, A.}, journal={J}, year={2021}, doi={10.1/alfa}}

@article{beta2022,
  title={Gates}, author={Beta, B.}, journal={J}, year={2022}}

@article{gamma2020, title={Fusion}, author={Gamma, G.}, journal={J}, year={2020}}
"""
PDF = b"%PDF-1.4\n"


def load_script(name: str):
    if str(REPO / "scripts") not in sys.path:
        sys.path.insert(0, str(REPO / "scripts"))
    spec = importlib.util.spec_from_file_location(name, REPO / "scripts" / f"{name}.py")
    module = sys.modules.get(name) or importlib.util.module_from_spec(spec)
    if name not in sys.modules:
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return module


def make_project(root: Path, name: str = "paperA", source: str = PAPER, bib: str = BIB) -> Path:
    paper = root / name / "paper"
    (paper / "Figures").mkdir(parents=True)
    (paper / "main.tex").write_text(source, encoding="utf-8")
    (paper / "methods.tex").write_text(METHODS, encoding="utf-8")
    (paper / "refs.bib").write_text(bib, encoding="utf-8")
    (paper / "Figures" / "main.pdf").write_bytes(PDF)
    (paper / "Figures" / "main.provenance.json").write_text('{"approved": "pending operator approval"}')
    return root / name


def make_run(root: Path, modalidad: str = "propuesta", run_id: str = "2026-01-tesis") -> Path:
    """A thesis run created by init-run.sh in a throwaway copy of the framework."""
    for rel in ("plantilla", "plantilla-tesis", "scripts"):
        shutil.copytree(REPO / rel, root / rel, ignore=shutil.ignore_patterns("__pycache__"))
    (root / ".morfeo").mkdir()
    (root / ".morfeo" / "config.json").write_text(
        json.dumps({"flujo": "tesis", "lang": "en", "modalidad": modalidad}), encoding="utf-8")
    result = subprocess.run(["bash", "scripts/init-run.sh", run_id, "idea"], cwd=root, capture_output=True, text=True)
    if result.returncode != 0:
        raise AssertionError(result.stdout + result.stderr)
    return root / "proposals" / run_id


def filled(data: dict) -> dict:
    """The structure of a small but complete thesis, common part."""
    data["pregunta"] = "How can views be fused when some of them fail?"
    data["objetivo_general"] = "To develop a fusion model for field views."
    for n, problem in enumerate(data["subproblemas"], 1):
        problem.update(titulo=f"Problem {n}", familias=["Early fusion", "Late fusion"])
    for n, objective in enumerate(data["objetivos"], 1):
        objective["texto"] = f"To build component number {n} of the model."
    data["hipotesis"] = [{"id": "H1", "texto": "A gate keeps accuracy.", "objetivos": ["OE1", "OE2", "OE3"],
                          "comprobacion": "Balanced accuracy against late fusion on the field dataset."}]
    data["aportes"] = [{"id": f"A{n}", "texto": f"Contribution {n} with 50% & more.", "objetivos": [f"OE{n}"]}
                       for n in (1, 2, 3)]
    data["datasets"] = [{"id": "D1", "nombre": "Field_set", "descripcion": "Plots", "licencia": "CC BY 4.0",
                         "etica": "Not human data", "objetivos": ["OE1"]}]
    return data


def filled_proposal(data: dict) -> dict:
    filled(data)
    data["duracion_meses"] = 36
    data["actividades"] = [{"id": f"ACT{n}", "objetivo": f"OE{n}", "texto": f"Activity {n}",
                            "inicio": 12 * (n - 1) + 1, "fin": 12 * n} for n in (1, 2, 3)]
    data["resultados"] = [{"objetivo": f"OE{n}", "resultado": f"Result {n}", "entregable": f"Deliverable {n}",
                           "verificacion": "Repository"} for n in (1, 2, 3)]
    return data


def with_fourth_pair(data: dict) -> dict:
    """A complete proposal plus the optional fourth pair, exploratory and with its own hypothesis."""
    data["subproblemas"].append({"id": "P4", "titulo": "Problem 4", "familias": ["Assistants"]})
    data["objetivos"].append({"id": "OE4", "subproblema": "P4", "texto": "To explore the transfer to possible users.",
                              "aceptacion": "Every figure is traced to its source."})
    data["hipotesis"].append({"id": "H4", "objetivos": ["OE4"], "texto": "Users answer better with the assistant.",
                              "comprobacion": "Share of correct answers with and without it."})
    data["aportes"].append({"id": "A4", "texto": "A tested transfer.", "objetivos": ["OE4"]})
    data["actividades"].append({"id": "ACT4", "objetivo": "OE4", "texto": "Activity 4", "inicio": 30, "fin": 36})
    data["resultados"].append({"objetivo": "OE4", "resultado": "Result 4", "entregable": "Prototype",
                               "verificacion": "User test"})
    return data


def codes(findings: list[dict], severity: str | None = None) -> set[str]:
    return {f["code"] for f in findings if severity in (None, f["severity"])}
