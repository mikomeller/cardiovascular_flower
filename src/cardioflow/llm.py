"""
Author:   Miko Meller
Version:  0.1.2
Purpose:  LLM backends behind one interface (chat + vision):
          - nebius: NVIDIA Nemotron 3 Super 120B-A12B (default) via Nebius Token Factory (OpenAI-compatible,
            stdlib HTTP); optional separate VL model (e.g. Nemotron 3.5 Super VL) for figure reading
          - flower: Flower Agent runtime endpoint (FLWR_RUNTIME_BASE_URL / _API_KEY, OpenAI Responses API)
          - mock:   deterministic offline backend for tests and demos without tokens
Filename: llm.py
Pathname: cardiovascular_flower/src/cardioflow/llm.py
"""
from __future__ import annotations

import base64
import json
import os
import re
import urllib.request
from pathlib import Path

DEFAULT_NEBIUS_URL = "https://api.tokenfactory.nebius.com/v1"
DEFAULT_MODEL = "nvidia/nemotron-3-super-120b-a12b"  # planning / tool use / summary


def _strip_think(text: str) -> str:
    return re.sub(r"<think>.*?</think>", "", text or "", flags=re.S).strip()


def _data_url(path: str | Path) -> str:
    return "data:image/png;base64," + base64.b64encode(Path(path).read_bytes()).decode()


class NebiusBackend:
    name = "nebius"

    def __init__(self, model: str | None = None):
        self.key = os.environ.get("NEBIUS_API_KEY")
        if not self.key:
            raise RuntimeError("NEBIUS_API_KEY is not set. Run: export NEBIUS_API_KEY=... (never commit it)")
        self.base = (os.environ.get("NEBIUS_BASE_URL") or DEFAULT_NEBIUS_URL).rstrip("/")
        self.model = model or os.environ.get("NEMOTRON_MODEL") or DEFAULT_MODEL
        self.vl_model = os.environ.get("NEMOTRON_VL_MODEL")  # optional; auto-detected on first image
        self.name = f"nebius:{self.model}"

    def _req(self, path: str, payload: dict | None = None) -> dict:
        req = urllib.request.Request(
            f"{self.base}/{path}", data=json.dumps(payload).encode() if payload else None,
            headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"},
            method="POST" if payload else "GET")
        with urllib.request.urlopen(req, timeout=240) as r:
            return json.loads(r.read())

    def list_models(self) -> list[str]:
        return [m["id"] for m in self._req("models").get("data", [])]

    def autodetect_vl(self) -> str | None:
        """First vision-language Nemotron visible to the key (None if there is none)."""
        try:
            ids = self.list_models()
        except Exception:
            return None
        hits = sorted(i for i in ids if "nemotron" in i.lower() and "vl" in i.lower())
        return hits[-1] if hits else None

    def autodetect(self) -> str:
        ids = self.list_models()
        for pred in (lambda i: "nemotron" in i.lower() and "vl" in i.lower(),
                     lambda i: "nemotron" in i.lower() and "super" in i.lower(),
                     lambda i: "nemotron" in i.lower()):
            hits = [i for i in ids if pred(i)]
            if hits:
                return sorted(hits)[-1]
        raise RuntimeError(f"No Nemotron model visible for this key. Available: {ids[:20]}")

    def chat(self, messages: list[dict], max_tokens: int = 4096, model: str | None = None) -> str:
        out = self._req("chat/completions", {"model": model or self.model, "messages": messages,
                                             "max_tokens": max_tokens, "temperature": 0.2})
        msg = out["choices"][0]["message"]
        # reasoning models may return an empty content when the budget went into reasoning
        return _strip_think(msg.get("content") or msg.get("reasoning_content") or "")

    def vision(self, prompt: str, image_path: str | Path) -> str:
        vl = self.vl_model if self.vl_model is not None else self.autodetect_vl()  # "" = user skipped vision
        if not vl:
            return f"[skipped: no vision model selected or available; {self.model} is text-only]"
        msg = [{"role": "user", "content": [{"type": "text", "text": prompt},
                                            {"type": "image_url", "image_url": {"url": _data_url(image_path)}}]}]
        try:
            return f"_(vision model: {vl})_\n\n" + self.chat(msg, max_tokens=900, model=vl)
        except Exception as e:  # keep the run going; the report states that vision was not available
            return f"[vision call to {vl} failed: {e}]"


class FlowerBackend:
    """Uses the model endpoint the Flower Agent runtime injects into an AgentApp process."""

    def __init__(self, model: str | None = None):
        from openai import OpenAI  # only needed inside Flower

        self.client = OpenAI(base_url=os.environ["FLWR_RUNTIME_BASE_URL"],
                             api_key=os.environ["FLWR_RUNTIME_API_KEY"], max_retries=0)
        self.model = model or os.environ.get("CARDIOFLOW_MODEL", DEFAULT_MODEL)
        self.name = f"flower:{self.model}"

    def chat(self, messages: list[dict], max_tokens: int = 2000) -> str:
        inp = [{"role": m["role"], "content": m["content"]} for m in messages]
        r = self.client.responses.create(model=self.model, input=inp, max_output_tokens=max_tokens)
        return _strip_think(r.output_text)

    def vision(self, prompt: str, image_path: str | Path) -> str:
        inp = [{"role": "user", "content": [{"type": "input_text", "text": prompt},
                                            {"type": "input_image", "image_url": _data_url(image_path)}]}]
        try:
            r = self.client.responses.create(model=self.model, input=inp, max_output_tokens=900)
            return _strip_think(r.output_text)
        except Exception as e:  # model without vision on this runtime
            return f"[vision not available on Flower runtime model {self.model}: {e}]"


class MockBackend:
    """Deterministic plan that exercises every tool, including a diverged run and its recovery."""

    name = "mock (offline, no LLM)"

    def __init__(self, case_id: str = "0014_H_AO_COA"):
        self.plan = [
            {"thought": "Discover available cases.", "tool": "list_cases", "args": {}},
            {"thought": "Inspect inputs.", "tool": "inspect_case", "args": {"case": case_id}},
            {"thought": "Extract coarctation geometry.", "tool": "geometry_metrics", "args": {"case": case_id}},
            {"thought": "Run 1D pulse-wave model (aggressive time step).", "tool": "run_wave1d",
             "args": {"case": case_id, "cfl": 1.6}},
            {"thought": "Monitor the solver log.", "tool": "check_log", "args": {}},
            {"thought": "Diverged - halve the time step and re-run.", "tool": "run_wave1d",
             "args": {"case": case_id, "cfl": 0.8}},
            {"thought": "Confirm convergence.", "tool": "check_log", "args": {}},
            {"thought": "Pressure gradient and WSS.", "tool": "run_rom", "args": {"case": case_id}},
            {"thought": "What-if: virtual repair.", "tool": "run_rom",
             "args": {"case": case_id, "scenario": "virtual_repair"}},
            {"thought": "Physics validation gate.", "tool": "validate", "args": {"case": case_id}},
            {"thought": "Read reference CFD figure.", "tool": "interpret_image", "args": {}},
            {"thought": "Write report.", "tool": "write_report", "args": {"case": case_id}},
            {"final": ""},
        ]

    def chat(self, messages: list[dict], max_tokens: int = 2000) -> str:
        n_assist = sum(m["role"] == "assistant" for m in messages)
        return json.dumps(self.plan[min(n_assist, len(self.plan) - 1)])

    def vision(self, prompt: str, image_path: str | Path) -> str:
        return f"[mock backend: image {Path(image_path).name} was not sent to a vision model]"


def make_backend(kind: str, case_id: str = "0014_H_AO_COA", model: str | None = None):
    if kind == "nebius":
        return NebiusBackend(model)
    if kind == "flower":
        return FlowerBackend(model)
    return MockBackend(case_id)
