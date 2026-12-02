"""
Author:   Miko Meller
Version:  0.1.2
Purpose:  Flower AgentApp wrapper for CardioFlow Agent. Runs the same tool loop inside the Flower Agent
          runtime: model access through FLWR_RUNTIME_BASE_URL (or Nebius if NEBIUS_API_KEY is set),
          final report streamed back to Flower Chat via agent.events.emit().
Filename: agent_app.py
Pathname: cardiovascular_flower/flower_agent/agent_app.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from flwr.agentapp import AgentApp, AgentSession  # noqa: E402
from flwr.app import Context  # noqa: E402

from cardioflow.agent import CardioFlowAgent  # noqa: E402
from cardioflow.llm import FlowerBackend, NebiusBackend  # noqa: E402

app = AgentApp()

AORTACFD_RAW = "https://raw.githubusercontent.com/JieWangnk/AortaCFD-app/main/cases_input"
CASE_FILES = {"0014_H_AO_COA": ["inflow.csv", "inlet.stl", "outlet1.stl", "outlet2.stl", "outlet3.stl",
                                "outlet4.stl", "outlet5.stl", "wall_aorta.stl"]}


def ensure_case_files(cases_dir: Path, case: str) -> None:
    """FAB bundles only text/code files; fetch missing STL/CSV from the public AortaCFD repo (MIT)."""
    import urllib.request

    for name in CASE_FILES.get(case, []):
        dest = cases_dir / case / name
        if not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(f"{AORTACFD_RAW}/{case}/{name}", dest)


@app.main()
def main(agent: AgentSession, context: Context) -> None:
    cfg = dict(context.run_config or {})
    case = str(cfg.get("agent.case", "0014_H_AO_COA"))
    request = agent.prompt or str(cfg.get("agent.input", "Calculate pressure gradient and WSS for this aorta."))
    llm = NebiusBackend() if os.environ.get("NEBIUS_API_KEY") else FlowerBackend(cfg.get("agent.model"))
    ensure_case_files(ROOT / "cases", case)
    lines: list[str] = []
    report = CardioFlowAgent(llm, ROOT / "cases", ROOT / "runs", emit=lines.append).run(request, case)
    text = "\n".join(lines) + "\n\n" + report.read_text()
    print(text)
    # publish the reply to Flower Chat through the runtime model stream (documented AgentApp pattern)
    from openai import OpenAI

    client = OpenAI(base_url=os.environ["FLWR_RUNTIME_BASE_URL"],
                    api_key=os.environ["FLWR_RUNTIME_API_KEY"], max_retries=0)
    stream = client.responses.create(
        model=str(cfg.get("agent.model", "nvidia/nemotron-3-super-120b-a12b")),
        input="Present this validated CardioFlow report to the user in Markdown, keep all numbers unchanged:\n\n"
              + text[:15000],
        stream=True,
    )
    for event in stream:
        agent.events.emit(event.to_dict())
        if event.type in {"error", "response.failed"}:
            raise RuntimeError(f"Model response failed: {event}")
