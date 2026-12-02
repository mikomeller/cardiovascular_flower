"""
Author:   Miko Meller
Version:  0.1.2
Purpose:  Command-line entry point: uv run cardioflow "<request>" --case <id> --backend mock|nebius|flower
          With --backend nebius the models visible to NEBIUS_API_KEY are listed and the model is chosen
          interactively (number or id). --model / NEMOTRON_MODEL skip the prompt.
Filename: __main__.py
Pathname: cardiovascular_flower/src/cardioflow/__main__.py
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from .agent import CardioFlowAgent
from .llm import DEFAULT_MODEL, NebiusBackend, make_backend

DEFAULT_REQUEST = ("Simulate the blood flow through this patient's aorta and calculate pressure gradient, "
                   "velocity distribution and wall shear stress.")


def print_models(models: list[str], default: str | None = None) -> None:
    for i, m in enumerate(models, 1):
        print(f"{i:3d}) {m}{'   [default]' if m == default else ''}")


def choose_model(models: list[str], default: str | None, label: str, allow_skip: bool = False) -> str | None:
    """Ask for a model by number or id. Enter = default. Non-interactive runs take the default."""
    print(f"\n{label}:")
    if allow_skip:
        print("  0) skip")
    print_models(models, default)
    if not sys.stdin.isatty():
        print(f"(non-interactive: using {default})")
        return default
    while True:
        sel = input(f"Select {label.lower()} [number or id, Enter = {default}]: ").strip()
        if not sel:
            return default
        if allow_skip and sel == "0":
            return None
        if sel.isdigit() and 1 <= int(sel) <= len(models):
            return models[int(sel) - 1]
        if sel in models:
            return sel
        print("  invalid choice, try again")


def setup_nebius(model_arg: str | None) -> NebiusBackend:
    llm = NebiusBackend(model_arg or "pending")
    if model_arg or os.environ.get("NEMOTRON_MODEL"):
        llm.model = model_arg or os.environ["NEMOTRON_MODEL"]
    else:
        models = llm.list_models()
        default = DEFAULT_MODEL if DEFAULT_MODEL in models else next(
            (m for m in models if "nemotron" in m.lower()), models[0] if models else None)
        llm.model = choose_model(models, default, "Model for planning, tool use and summary")
        if "vl" not in llm.model.lower() and not os.environ.get("NEMOTRON_VL_MODEL"):
            vls = [m for m in models if "vl" in m.lower() or "vision" in m.lower()]
            if vls:
                vl_default = next((m for m in vls if "nemotron" in m.lower()), vls[0])
                llm.vl_model = choose_model(vls, vl_default, "Vision model for reading CFD figures",
                                            allow_skip=True) or ""
    llm.name = f"nebius:{llm.model}" + (f" + vision:{llm.vl_model}" if llm.vl_model else "")
    return llm


def main() -> None:
    ap = argparse.ArgumentParser(prog="cardioflow", description="CardioFlow Agent (research use only)")
    ap.add_argument("request", nargs="?", default=DEFAULT_REQUEST)
    ap.add_argument("--case", default="0014_H_AO_COA")
    ap.add_argument("--backend", choices=["mock", "nebius", "flower"], default="mock")
    ap.add_argument("--model", default=None, help="model id (nebius: skips the interactive selection)")
    ap.add_argument("--cases-dir", default=str(Path("cases")))
    ap.add_argument("--runs-dir", default=str(Path("runs")))
    ap.add_argument("--max-steps", type=int, default=16)
    ap.add_argument("--list-models", action="store_true", help="list models visible to NEBIUS_API_KEY and exit")
    a = ap.parse_args()
    if a.list_models:
        print_models(NebiusBackend("list-only").list_models())
        return
    llm = setup_nebius(a.model) if a.backend == "nebius" else make_backend(a.backend, a.case, a.model)
    print(f"\nCardioFlow Agent | backend={getattr(llm, 'name', a.backend)} | case={a.case}")
    CardioFlowAgent(llm, a.cases_dir, a.runs_dir, a.max_steps).run(a.request, a.case)


if __name__ == "__main__":
    main()
