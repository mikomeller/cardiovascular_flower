"""
Author:   Miko Meller
Version:  0.1.1
Purpose:  Smoke tests: geometry extraction, ROM, divergence detection + recovery, full mock agent run.
Filename: test_smoke.py
Pathname: cardiovascular_flower/tests/test_smoke.py
"""
from pathlib import Path

from cardioflow.agent import CardioFlowAgent
from cardioflow.case import load_case
from cardioflow.llm import MockBackend
from cardioflow.solvers.rom import run_rom
from cardioflow.solvers.wave1d import run_wave1d
from cardioflow.tools.geometry import geometry_metrics
from cardioflow.tools.monitor import check_log

CASES = Path(__file__).resolve().parents[1] / "cases"


def test_geometry_and_rom():
    c = load_case(CASES, "0014_H_AO_COA")
    g = geometry_metrics(c)
    assert g["profile_points"] > 50 and 0 < g["area_ratio_throat_to_ref"] < 1
    r = run_rom(c, g)
    assert 0 < r["pressure_drop_peak_mmHg"] < 150


def test_divergence_detected_and_recovered(tmp_path):
    c = load_case(CASES, "0014_H_AO_COA")
    g = geometry_metrics(c)
    bad = run_wave1d(c, g, tmp_path / "bad.log", cfl=1.6)
    assert bad["status"] == "diverged" and check_log(bad["log_path"])["status"] == "diverged"
    ok = run_wave1d(c, g, tmp_path / "ok.log", cfl=0.8)
    assert ok["status"] == "converged" and ok["mass_conservation_error_pct"] < 1


def test_mock_agent_end_to_end(tmp_path):
    rep = CardioFlowAgent(MockBackend(), CASES, tmp_path, emit=lambda *_: None).run("test", "0014_H_AO_COA")
    text = rep.read_text()
    assert "Validation" in text and "FAIL" not in text and (rep.parent / "pressure_drop.png").exists()


def test_monitor_is_automatic(tmp_path):
    agent = CardioFlowAgent(MockBackend(), CASES, tmp_path, emit=lambda *_: None)
    res = agent.tool("run_wave1d", {"case": "0014_H_AO_COA", "cfl": 1.6})
    assert res["monitor"]["status"] == "diverged" and "time step" in res["monitor"]["advice"]
    rep = agent.run("test", "0014_H_AO_COA")
    assert "(auto monitor)" in rep.read_text()
