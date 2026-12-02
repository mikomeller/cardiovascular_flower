"""
Author:   Miko Meller
Version:  0.1.2
Purpose:  Render the CardioFlow Agent hackathon demo video (1920x1080, 30 fps, H.264) from the REAL live
          Nebius run (Nemotron 3 Super + Nemotron 3.5 Super VL) artefacts and the offline recovery replay.
          One encoded file per scene (fades inside), then concat with -c copy.
          The recovery scene is produced by an offline mock run of cardioflow (no LLM, no API key).
          Fonts: DejaVu bundled with matplotlib. Working files go to a temp folder, not into the repo.
Filename: make_video.py
Pathname: cardiovascular_flower/hackatons/1_20261202_hack_accel/make_video.py
Usage:    uv run python hackatons/1_20261202_hack_accel/make_video.py [--preview] [--out PATH.mp4]
          (needs ffmpeg on PATH; --preview writes key frames as JPEG only; default --out is in the temp folder)
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
REPO = Path(__file__).resolve().parents[2]  # hackatons/1_20261202_hack_accel/ -> repo root
LIVE = REPO / "runs/20261202-150508_0014_H_AO_COA"
WORK = Path(tempfile.gettempdir()) / "cardioflow_video"
WORK.mkdir(parents=True, exist_ok=True)

BG, FG, DIM = (13, 19, 33), (235, 238, 245), (150, 160, 180)
RED, TEAL, AMBER, GREEN = (232, 72, 90), (64, 196, 200), (240, 180, 60), (90, 200, 120)
F = str(Path(matplotlib.get_data_path()) / "fonts" / "ttf") + "/"


def font(size, bold=False, mono=False):
    name = "DejaVuSansMono.ttf" if mono else ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    if mono and bold:
        name = "DejaVuSansMono-Bold.ttf"
    return ImageFont.truetype(F + name, size)


def canvas():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 8], fill=RED)
    d.text((60, H - 50), "CardioFlow Agent · research use only · github.com/mikomeller/cardiovascular_flower",
           font=font(22), fill=DIM)
    return im, d


def header(d, title, sub=None):
    d.text((80, 60), title, font=font(54, bold=True), fill=FG)
    if sub:
        d.text((82, 130), sub, font=font(28), fill=TEAL)


def wrap_px(text, fnt, width, d):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------- scene builders: each returns a function frame(t) -> Image ----------------
def s_title():
    im, d = canvas()
    d.text((W // 2, 360), "CardioFlow Agent", font=font(110, bold=True), fill=FG, anchor="mm")
    d.text((W // 2, 470), "Agentic, physics-validated aortic hemodynamics", font=font(44), fill=TEAL, anchor="mm")
    d.text((W // 2, 590), "NVIDIA Nemotron 3 Super (planning, tools, summary)  +  Nemotron 3.5 Super VL (vision)",
           font=font(32), fill=FG, anchor="mm")
    d.text((W // 2, 640), "live inference on Nebius Token Factory  ·  packaged as a Flower AgentApp",
           font=font(32), fill=FG, anchor="mm")
    d.text((W // 2, 760), "Flower Hackathon · 2 Dec 2026 · Research use only, not a medical device",
           font=font(26), fill=DIM, anchor="mm")
    return lambda t: im


def s_problem():
    im, d = canvas()
    header(d, "The problem", "Patient-specific CFD works, but every case needs an expert at every step")
    items = [
        ("Coarctation & aneurysm decisions still rest on a ruler and a catheter",
         "intervention threshold for coarctation: > 20 mmHg pressure gradient (catheter)"),
        ("CFD can give pressure gradients and wall shear stress non-invasively",
         "but segmentation, meshing, boundary conditions and solver tuning take hours to days per case"),
        ("Results vary between teams", "wall shear stress spread up to 56 % across 26 teams on the same images"),
    ]
    y = 260
    for a, b in items:
        d.ellipse([90, y + 14, 110, y + 34], fill=RED)
        d.text((140, y), a, font=font(40, bold=True), fill=FG)
        d.text((140, y + 58), b, font=font(30), fill=DIM)
        y += 210
    return lambda t: im


def s_arch():
    im, d = canvas()
    header(d, "How it works", "The LLM plans and explains — physics solvers stay the source of truth")

    def box(x, y, w, h, title, sub, col):
        d.rounded_rectangle([x, y, x + w, y + h], radius=18, outline=col, width=4, fill=(22, 30, 50))
        d.text((x + w / 2, y + 38), title, font=font(30, bold=True), fill=FG, anchor="mm")
        for i, ln in enumerate(sub):
            d.text((x + w / 2, y + 82 + i * 34), ln, font=font(24), fill=DIM, anchor="mm")

    box(70, 420, 300, 200, "Request", ["natural language", "+ patient case"], TEAL)
    box(470, 380, 380, 280, "Nemotron 3 Super", ["JSON tool loop", "plans · calls tools", "diagnoses failures",
                                                 "writes summary"], RED)
    tools = [("geometry_metrics", "STL slicing → throat, stenosis %"),
             ("run_wave1d + monitor", "1D pulse-wave solver, auto log check"),
             ("run_rom", "ΔP, velocity, WSS, virtual repair"),
             ("validate", "mass, ranges, consistency, 3D benchmark"),
             ("interpret_image", "Nemotron 3.5 Super VL reads CFD figure")]
    y = 230
    for name, desc in tools:
        d.rounded_rectangle([960, y, 1560, y + 112], radius=14, outline=AMBER, width=3, fill=(22, 30, 50))
        d.text((985, y + 18), name, font=font(28, bold=True, mono=True), fill=AMBER)
        d.text((985, y + 62), desc, font=font(24), fill=FG)
        d.line([850, 520, 960, y + 56], fill=DIM, width=3)
        y += 132
    box(1620, 420, 250, 200, "Report", ["metrics · plots", "confidence"], GREEN)
    d.line([370, 520, 470, 520], fill=DIM, width=4)
    d.line([1560, 520, 1620, 520], fill=DIM, width=4)
    return lambda t: im


def s_terminal(title, sub, lines, note, per_line=1.15, hold=2.5):
    """Typewriter replay of a terminal transcript (lines appear one by one)."""
    fm = font(25, mono=True)
    wrapped = []  # (text, color)
    for ln in lines:
        col = FG
        if "<- diverged" in ln or "[monitor] diverged" in ln:
            col = RED
        elif "<- converged" in ln or "[monitor] ok" in ln or "<- ok" in ln:
            col = GREEN
        elif ln.startswith("CardioFlow Agent") or ln.startswith("[done]"):
            col = TEAL
        for i, part in enumerate(textwrap.wrap(ln, 118, subsequent_indent="      ") or [""]):
            wrapped.append((part, col))
    cache = {}

    def frame(t):
        n = min(len(wrapped), int(t / per_line) + 1)
        if n in cache:
            return cache[n]
        im, d = canvas()
        header(d, title, sub)
        d.rounded_rectangle([60, 190, W - 60, H - 90], radius=16, fill=(6, 9, 16), outline=(60, 70, 90), width=2)
        for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            d.ellipse([90 + i * 34, 210, 110 + i * 34, 230], fill=c)
        shown = wrapped[:n][-24:]
        for i, (txt, col) in enumerate(shown):
            d.text((90, 250 + i * 31), txt, font=fm, fill=col)
        if note:
            d.text((W - 80, 150), note, font=font(24), fill=AMBER, anchor="ra")
        cache[n] = im
        return im

    return frame, len(wrapped) * per_line + hold


def s_results():
    im, d = canvas()
    header(d, "Results — live run, case 0014_H_AO_COA", "Pediatric coarctation (SimVascular VMR via AortaCFD)")
    rows = [("Quantity", "Baseline", "Virtual repair"),
            ("Peak pressure drop (ROM)", "4.08 mmHg", "2.34 mmHg"),
            ("Mean pressure drop (ROM)", "0.62 mmHg", "0.04 mmHg"),
            ("Modified Bernoulli peak", "7.64 mmHg", "–"),
            ("Peak velocity at throat", "1.73 m/s", "–"),
            ("WSS at throat (mean / peak)", "1.74 / 6.41 Pa", "–"),
            ("Throat vs reference diameter", "8.6 vs 11.1 mm", "22.6 % stenosis")]
    x = [120, 900, 1380]
    y = 240
    for i, r in enumerate(rows):
        fill = (30, 40, 64) if i == 0 else ((20, 27, 44) if i % 2 else BG)
        d.rectangle([100, y - 12, W - 100, y + 62], fill=fill)
        for j, c in enumerate(r):
            d.text((x[j], y), c, font=font(36, bold=(i == 0 or j == 1)), fill=TEAL if i == 0 else FG)
        y += 90
    d.text((120, y + 30), "Below the > 20 mmHg catheter threshold → mild-to-moderate coarctation (research triage only)",
           font=font(30), fill=AMBER)
    return lambda t: im


def s_plots():
    im, d = canvas()
    header(d, "Plots generated by the run", "area profile from the STL · pressure drop over the cardiac cycle")
    for i, f in enumerate(["area_profile.png", "pressure_drop.png"]):
        p = Image.open(LIVE / f).convert("RGB")
        p = p.resize((870, int(870 * p.height / p.width)), Image.LANCZOS)
        im.paste(p, (70 + i * 910, 260))
    return lambda t: im


def s_validation():
    im, d = canvas()
    header(d, "Physics validation gate", "every result is checked before it is reported — confidence: HIGH")
    rows = [("1D solver stability", "PASS", "converged at CFL 0.5 (≤ 1.0)"),
            ("Mass conservation", "PASS", "error 0.006 % (23.262 mL in, 23.242 mL out)"),
            ("Pressure drop range", "PASS", "peak 4.08 mmHg (0–150)"),
            ("Velocity range", "PASS", "throat peak 1.73 m/s (≤ 7)"),
            ("WSS range", "PASS", "throat peak 6.41 Pa (0–60)"),
            ("Flow regime", "WARN", "Re ≈ 3900: transitional jet, WSS less reliable"),
            ("Young-Tsai vs modified Bernoulli", "PASS", "4.08 vs 7.64 mmHg (ratio 1.9 ≤ 2)"),
            ("Geometry extraction", "PASS", "140 slices from the STL")]
    y = 215
    for name, st, det in rows:
        col = GREEN if st == "PASS" else AMBER
        d.rounded_rectangle([110, y, 260, y + 56], radius=10, fill=col)
        d.text((185, y + 28), st, font=font(28, bold=True), fill=BG, anchor="mm")
        d.text((290, y + 8), name, font=font(32, bold=True), fill=FG)
        d.text((930, y + 10), det, font=font(28), fill=DIM)
        y += 90
    return lambda t: im


def s_vision():
    im, d = canvas()
    header(d, "Vision: Nemotron 3.5 Super VL reads a CFD figure", "live Nebius inference on a reference pressure map")
    p = Image.open(REPO / "cases/reference_figures/pipeline_pressure.png").convert("RGB")
    s = min(820 / p.width, 700 / p.height)
    p = p.resize((int(p.width * s), int(p.height * s)), Image.LANCZOS)
    im.paste(p, (80, 210))
    d.text((80, 220 + p.height), "Figure: AortaCFD-app (MIT, J. Wang, Univ. Manchester)", font=font(20), fill=DIM)
    quote = ("“The figure displays the static pressure field, labeled as p (mmHg) on the color bar. The scale "
             "ranges from 0 mmHg (dark purple) to 40 mmHg (yellow). The aortic arch and the branching vessels "
             "at the top are colored bright yellow, indicating high pressure values near the maximum of the "
             "scale (~40 mmHg).”")
    y = 260
    for ln in wrap_px(quote, font(34), 900, d):
        d.text((960, y), ln, font=font(34), fill=FG)
        y += 50
    d.text((960, y + 30), "— Nemotron 3.5 Super VL (excerpt; headings and bold removed)", font=font(28), fill=TEAL)
    return lambda t: im


def s_summary():
    im, d = canvas()
    header(d, "Scientific summary written by Nemotron 3 Super", "from validated tool results only (excerpt)")
    txt = ("The aortic geometry shows a focal narrowing (throat diameter ≈ 8.6 mm) within a 18 mm long segment, "
           "representing a diameter stenosis of ~23 % … Reduced-order modeling predicts a peak systolic pressure "
           "gradient across the coarctation of only 4.08 mmHg (mean 0.62 mmHg) … After virtual repair the "
           "gradient falls to 2.34 mmHg peak … The Reynolds number at the throat peaks at ~3900, placing the "
           "flow in a transitional regime where the ROM-based WSS estimates may be less reliable … These "
           "results are intended for research triage only and not for clinical decision-making.")
    y = 240
    for ln in wrap_px(txt, font(36), 1700, d):
        d.text((110, y), ln, font=font(36), fill=FG)
        y += 56
    return lambda t: im


def s_close():
    im, d = canvas()
    header(d, "What's next — OpenCardioFlow Stage 1", "agent + geometry-aware surrogates + federated learning")
    items = ["Explicit verdict: ACCEPTED · NEEDS 3D CFD · REFUSED (refuse untrustworthy cases)",
             "AortaCFD / OpenFOAM 12 backend — agent chooses fast model vs. full 3D CFD",
             "NVIDIA PhysicsNeMo surrogates with out-of-distribution rejection and uncertainty",
             "Flower federated training across hospitals — patient data never leaves the site",
             "First buyers: aortic device makers and pharma/CROs (in-silico evidence, digital endpoints)"]
    y = 250
    for it in items:
        d.ellipse([100, y + 12, 118, y + 30], fill=TEAL)
        d.text((145, y), it, font=font(34), fill=FG)
        y += 95
    d.text((W // 2, 850), "github.com/mikomeller/cardiovascular_flower", font=font(44, bold=True), fill=TEAL,
           anchor="mm")
    d.text((W // 2, 920), "Cases & reference figures: AortaCFD-app (MIT) · SimVascular Vascular Model Repository",
           font=font(24), fill=DIM, anchor="mm")
    return lambda t: im


LIVE_LOG = """CardioFlow Agent | backend=nebius:nvidia/nemotron-3-super-120b-a12b + vision:nvidia/Nemotron-3.5-Super-VL | case=0014_H_AO_COA
[01] First, verify the case exists and inspect its inputs (flow waveform, outlets, flow split, blood properties) before proceeding with geometry and simulation. -> inspect_case {"case": "0014_H_AO_COA"}
     <- ok
[02] Now that we have case details, compute geometry metrics from the STL to characterize coarctation. -> geometry_metrics {"case": "0014_H_AO_COA"}
     <- ok
[03] Run 1D pulse-wave solver with a stable CFL (0.5). -> run_wave1d {"case": "0014_H_AO_COA", "cfl": 0.5}
     <- converged
[04] Wave1D solver converged with small mass error. Proceed to run reduced-order model for baseline scenario to get pressure drop, velocity, WSS. -> run_rom {"case": "0014_H_AO_COA", "scenario": "baseline"}
     <- ok
[05] Run ROM for virtual repair scenario to compare post-intervention hemodynamics. -> run_rom {"case": "0014_H_AO_COA", "scenario": "virtual_repair"}
     <- ok
[06] Run validation gate to ensure mass conservation, physiological ranges, and consistency. -> validate {"case": "0014_H_AO_COA"}
     <- ok
[07] No specific CFD image provided; invoke interpret_image with no arguments to satisfy workflow. -> interpret_image {}
     <- ok
[done] report: runs/20261202-150508_0014_H_AO_COA/report.md""".splitlines()


def mock_recovery_lines():
    """Run cardioflow offline (mock backend: scripted plan, real solvers) and cut out the recovery part."""
    with tempfile.TemporaryDirectory() as runs:
        cmd = [sys.executable, "-m", "cardioflow", "--backend", "mock", "--case", "0014_H_AO_COA",
               "--runs-dir", runs]
        out = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, check=True).stdout
    lines = [ln for ln in out.splitlines() if ln.strip()]
    try:
        i0 = next(i for i, ln in enumerate(lines) if ln.startswith("[03]"))
        i1 = next(i for i, ln in enumerate(lines) if "[monitor] ok" in ln)
    except StopIteration:
        raise SystemExit("mock run did not show the divergence/recovery sequence:\n" + out)
    return lines[i0:i1 + 1]


def scenes():
    live, d_live = s_terminal("Live run — Nemotron 3 Super on Nebius",
                              "every [step] thought below was written by the model in real time",
                              LIVE_LOG, "LIVE · Nebius Token Factory", per_line=1.1)
    mock_lines = mock_recovery_lines()
    rec, d_rec = s_terminal("Solver monitoring & recovery",
                            "offline replay of the same tools: real CFL 1.6 divergence → monitor → re-run at 0.8",
                            mock_lines, "REPLAY · scripted plan, no LLM", per_line=1.3, hold=3.5)
    return [("01_title", s_title(), 6), ("02_problem", s_problem(), 9), ("03_arch", s_arch(), 10),
            ("04_live", live, d_live), ("05_recovery", rec, d_rec), ("06_results", s_results(), 10),
            ("07_plots", s_plots(), 9), ("08_validation", s_validation(), 10), ("09_vision", s_vision(), 11),
            ("10_summary", s_summary(), 11), ("11_close", s_close(), 9)]


def encode(name, frame, dur):
    n = int(round(dur * FPS))
    fade = 0.5
    tmp, final = WORK / f"{name}.tmp.mp4", WORK / f"{name}.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-vf", f"fade=t=in:st=0:d={fade},fade=t=out:st={dur - fade:.2f}:d={fade}",
           "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(tmp)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last_id, last_bytes = None, None
    for i in range(n):
        im = frame(i / FPS)
        if id(im) != last_id:
            last_id, last_bytes = id(im), im.tobytes()
        p.stdin.write(last_bytes)
    p.stdin.close()
    if p.wait() == 0:
        tmp.rename(final)
    else:
        raise SystemExit(f"ffmpeg failed for {name}")
    return final


def main():
    ap = argparse.ArgumentParser(description="Render the CardioFlow Agent demo video")
    ap.add_argument("--preview", action="store_true", help="write one JPEG key frame per scene and stop")
    ap.add_argument("--out", default=str(WORK / "cardioflow_demo.mp4"), help="path of the final .mp4")
    args = ap.parse_args()
    sc = scenes()
    if args.preview:
        for name, frame, dur in sc:
            frame(dur - 1.0).save(WORK / f"preview_{name}.jpg", quality=92)
        print("previews written to", WORK)
        return
    files = [encode(n, f, d) for n, f, d in sc]
    (WORK / "list.txt").write_text("".join(f"file '{f.name}'\n" for f in files))
    final = Path(args.out).resolve()
    final.parent.mkdir(parents=True, exist_ok=True)
    tmp = final.with_name(final.stem + ".tmp.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(WORK / "list.txt"),
                    "-c", "copy", "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(final)
    print("video:", final, f"{sum(d for _, _, d in sc):.1f} s")


if __name__ == "__main__":
    main()
