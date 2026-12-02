"""
Author:   Miko Meller
Version:  0.1.3
Purpose:  CardioFlow agent: LLM-planned tool loop (JSON action protocol, works with any chat model) over the
          physics tools, with solver monitoring, automatic recovery, a mandatory validation gate and report.
Filename: agent.py
Pathname: cardiovascular_flower/src/cardioflow/agent.py
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

from .case import list_cases, load_case
from .report import make_plots, write_report
from .solvers.rom import run_rom
from .solvers.wave1d import run_wave1d
from .tools.geometry import geometry_metrics
from .tools.monitor import check_log
from .validation import validate

PROMPT_DIR = Path(__import__("os").environ.get("CARDIOFLOW_PROMPT_DIR", Path(__file__).resolve().parents[2] / "prompts"))


def load_prompt(name: str, default: str) -> str:
    """Read prompts/<name>.md (header comment stripped); fall back to the built-in default."""
    p = PROMPT_DIR / f"{name}.md"
    if p.exists():
        return re.sub(r"^<!--.*?-->\s*", "", p.read_text(), flags=re.S).strip() or default
    return default

SYSTEM = """You are CardioFlow Agent, a scientific-computing orchestrator for patient-specific aortic hemodynamics.
Physics solvers are the source of truth; you plan, call tools, monitor, recover from failures and explain.
Reply with EXACTLY ONE JSON object per turn and nothing else:
  {"thought": "<short reason>", "tool": "<tool name>", "args": {...}}
or, when everything is done:
  {"final": "<scientific summary in Markdown, 5-10 sentences, cite numbers from tool results, state confidence and limitations>"}
Tools:
- list_cases {} : available cases
- inspect_case {"case": str} : inputs (flow waveform, outlets, flow split, blood properties)
- geometry_metrics {"case": str, "override_min_diameter_mm": float (optional)} : coarctation geometry from STL
- run_wave1d {"case": str, "cfl": float} : 1D pulse-wave solver; CFL must be <= 1 for stability; its log is checked
  automatically and returned as "monitor" (status + advice)
- check_log {"log_path": str (optional, default last run)} : monitor solver log, detect divergence
- run_rom {"case": str, "scenario": "baseline" | "virtual_repair"} : pressure drop, velocity, WSS
- validate {"case": str} : physics validation gate (mass conservation, ranges, consistency, benchmark)
- interpret_image {"path": str (optional), "question": str (optional)} : vision model reads a CFD figure
- write_report {"case": str} : plots + Markdown report
Rules: inspect -> geometry -> run_wave1d -> read "monitor" (if diverged: reduce cfl and re-run) -> run_rom baseline
and virtual_repair -> validate -> interpret_image -> write_report -> final. Never invent numbers."""


def _public(d):
    if isinstance(d, dict):
        return {k: _public(v) for k, v in d.items() if not str(k).startswith("_")}
    if isinstance(d, list):
        return [_public(v) for v in d]
    if hasattr(d, "item"):
        return d.item()
    return d


def _parse_action(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", flags=re.S)
    if not m:
        return {"final": text or ""}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {"final": text}


class CardioFlowAgent:
    def __init__(self, llm, cases_dir: str | Path = "cases", runs_dir: str | Path = "runs",
                 max_steps: int = 16, emit=print):
        self.llm, self.cases_dir, self.max_steps, self.emit = llm, Path(cases_dir), max_steps, emit
        self.runs_dir = Path(runs_dir)
        self.state: dict = {}
        self.trace: list[dict] = []

    # ---------- tools ----------
    def _case(self, case):
        if self.state.get("case_id") != case:
            self.state = {"case_id": case, "case": load_case(self.cases_dir, case)}
            self.state["out"] = self.runs_dir / f"{time.strftime('%Y%m%d-%H%M%S')}_{case}"
            self.state["out"].mkdir(parents=True, exist_ok=True)
        return self.state["case"]

    def _geom(self, case):
        if "geom" not in self.state or self.state.get("case_id") != case:
            self.state["geom"] = geometry_metrics(self._case(case))
        return self.state["geom"]

    def tool(self, name: str, args: dict) -> dict:
        case = args.get("case") or self.state.get("case_id") or "0014_H_AO_COA"
        if name == "list_cases":
            return {"cases": list_cases(self.cases_dir)}
        if name == "inspect_case":
            return self._case(case).summary()
        if name == "geometry_metrics":
            c = self._case(case)
            self.state["geom"] = geometry_metrics(c, args.get("override_min_diameter_mm"))
            return self.state["geom"]
        if name == "run_wave1d":
            cfl = float(args.get("cfl", 0.8))
            log = self.state.get("out", Path(".")) if self.state else Path(".")
            res = run_wave1d(self._case(case), self._geom(case),
                             self.state["out"] / f"log.wave1d_cfl{cfl:.2f}", cfl=cfl)
            self.state["last_log"] = res["log_path"]
            res["monitor"] = check_log(res["log_path"])  # automatic monitoring of every solver run
            if res["status"] == "converged":
                self.state["wave"] = res
            return res
        if name == "check_log":
            return check_log(args.get("log_path") or self.state.get("last_log"))
        if name == "run_rom":
            sc = args.get("scenario", "baseline")
            res = run_rom(self._case(case), self._geom(case), sc)
            self.state["repair" if sc == "virtual_repair" else "rom"] = res
            return res
        if name == "validate":
            if "rom" not in self.state:
                self.tool("run_rom", {"case": case})
            res = validate(case, self._geom(case), self.state["rom"], self.state.get("wave"), self.cases_dir)
            self.state["validation"] = res
            return res
        if name == "interpret_image":
            path = args.get("path") or self._default_figure(case)
            if path is None:
                return {"status": "skipped", "reason": "no reference figure available in this deployment"}
            q = args.get("question") or load_prompt("vision_prompt", "Describe this CFD figure.")
            txt = self.llm.vision(q, path)
            self.state["interpretation"] = f"**Figure:** `{Path(path).name}`\n\n{txt}"
            return {"figure": str(path), "interpretation": txt}
        if name == "write_report":
            self.state["report_requested"] = True
            return {"status": "report will be written after the final summary", "out_dir": str(self.state["out"])}
        raise ValueError(f"unknown tool {name}")

    def _default_figure(self, case: str) -> Path | None:
        figs = sorted((self.cases_dir / "reference_figures").glob("*.png"))
        pref = [f for f in figs if ("bpm120" in f.name) == (case == "BPM120")]
        return (pref or figs or [None])[0]

    # ---------- loop ----------
    def run(self, request: str, case: str) -> Path:
        msgs = [{"role": "system", "content": load_prompt("system_prompt", SYSTEM)},
                {"role": "user", "content": f"Case: {case}\nRequest: {request}"}]
        final = ""
        for step in range(self.max_steps):
            reply = self.llm.chat(msgs)
            act = _parse_action(reply)
            msgs.append({"role": "assistant", "content": json.dumps(act)})
            if "final" in act:
                if not act["final"] and not self.trace and step < 2:  # empty/unparseable first reply: nudge once
                    msgs.append({"role": "user", "content": "Reply with exactly one JSON tool action as specified."})
                    continue
                final = act["final"] or ""
                break
            name, args = act.get("tool", ""), act.get("args", {}) or {}
            self.emit(f"[{step + 1:02d}] {act.get('thought', '')} -> {name} {json.dumps(args)}")
            try:
                res = _public(self.tool(name, args))
                status = res.get("status", "ok") if isinstance(res, dict) else "ok"
            except Exception as e:  # tool errors are fed back to the model for recovery
                res, status = {"error": f"{type(e).__name__}: {e}"}, "error"
            self.trace.append({"tool": name, "args": args, "status": status})
            self.emit(f"     <- {status}")
            self._log_monitor(res)
            msgs.append({"role": "user", "content": f"TOOL_RESULT {name}: {json.dumps(res)[:3500]}"})
        return self._finish(request, case, final)

    def _log_monitor(self, res) -> None:
        """Record the automatic log check that accompanies every solver run."""
        mon = res.get("monitor") if isinstance(res, dict) else None
        if mon:
            self.trace.append({"tool": "check_log", "args": {"log_path": Path(mon["log_path"]).name},
                               "status": f"{mon['status']} (auto monitor)"})
            self.emit(f"     [monitor] {mon['status']}: {mon['advice']}")

    def _finish(self, request: str, case: str, final: str) -> Path:
        # mandatory gates: a result is never reported without ROM + validation
        for tool, args in (("geometry_metrics", {"case": case}), ("run_rom", {"case": case}),
                           ("run_rom", {"case": case, "scenario": "virtual_repair"}),
                           ("validate", {"case": case})):
            key = {"geometry_metrics": "geom", "validate": "validation"}.get(tool,
                  "repair" if args.get("scenario") else "rom")
            if key not in self.state:
                self.emit(f"[gate] running missing step {tool}")
                self.tool(tool, args)
                self.trace.append({"tool": tool, "args": args, "status": "auto (validation gate)"})
        if "wave" not in self.state:
            self.emit("[gate] running stable 1D solve (CFL 0.8)")
            res = _public(self.tool("run_wave1d", {"case": case, "cfl": 0.8}))
            self.trace.append({"tool": "run_wave1d", "args": {"cfl": 0.8}, "status": "auto (validation gate)"})
            self._log_monitor(res)
            self.state["validation"] = validate(case, self.state["geom"], self.state["rom"],
                                                self.state.get("wave"), self.cases_dir)
        s = self.state
        if len(final) < 80:
            final = self._summary(request)
        images = make_plots(s["out"], s["geom"], s["rom"], s.get("repair"), s.get("wave"))
        path = write_report(s["out"], request, s["case"].summary(), s["geom"], s["rom"], s.get("repair"),
                            s.get("wave"), s["validation"], images, s.get("interpretation", ""), final,
                            self.trace, getattr(self.llm, "name", "unknown"))
        self.emit(f"[done] report: {path}")
        return path

    def _summary(self, request: str) -> str:
        s = self.state
        facts = json.dumps(_public({"geometry": s["geom"], "baseline": s["rom"], "repair": s.get("repair"),
                                    "validation": s["validation"]}))[:6000]
        if not isinstance(self.llm, type) and getattr(self.llm, "name", "").startswith("mock"):
            r, v = s["rom"], s["validation"]
            return (f"Estimated peak/mean coarctation pressure drop {r['pressure_drop_peak_mmHg']}/"
                    f"{r['pressure_drop_mean_mmHg']} mmHg (modified Bernoulli {r['modified_bernoulli_peak_mmHg']} "
                    f"mmHg); throat {s['geom']['throat_diameter_mm']} mm "
                    f"({s['geom']['diameter_stenosis_pct']} % diameter stenosis). Throat WSS mean/peak "
                    f"{r['wss_throat_mean_Pa']}/{r['wss_throat_peak_Pa']} Pa. Virtual repair lowers the peak drop "
                    f"to {s['repair']['pressure_drop_peak_mmHg']} mmHg. Validation: {v['passed']} passed, "
                    f"{v['warnings']} warnings, {v['failed']} failed - confidence {v['confidence']}. "
                    f"{v['recommendation']} (offline mock summary, no LLM)")
        prompt = [{"role": "system", "content": load_prompt(
                   "summary_prompt", "Summarise these validated CFD results concisely; research use only.")},
                  {"role": "user", "content": f"Request: {request}\nResults: {facts}"}]
        try:
            return self.llm.chat(prompt, max_tokens=900)
        except Exception as e:
            return f"(summary generation failed: {e})"
