"""
Author:   Miko Meller
Version:  0.1.0
Purpose:  Geometry tool: march a centerline from the descending-aorta outlet towards the arch, slice the
          wall STL with planes, and build a cross-sectional area profile. The minimum area locates the
          coarctation (stenosis ratio, throat diameter, stenosis length).
Filename: geometry.py
Pathname: cardiovascular_flower/src/cardioflow/tools/geometry.py
"""
from __future__ import annotations

import numpy as np

from ..case import Case
from ..io_stl import read_stl


def _perp_basis(d: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    a = np.array([1.0, 0, 0]) if abs(d[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = np.cross(d, a)
    e1 /= np.linalg.norm(e1)
    return e1, np.cross(d, e1)


def _slice(tris: np.ndarray, p: np.ndarray, n: np.ndarray) -> np.ndarray:
    """Intersection points of triangle edges with plane (p, n)."""
    dist = (tris - p) @ n
    m = (dist.min(1) < 0) & (dist.max(1) > 0)
    T, D = tris[m], dist[m]
    pts = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        s = (D[:, i] * D[:, j]) < 0
        if s.any():
            t = D[s, i] / (D[s, i] - D[s, j])
            pts.append(T[s, i] + t[:, None] * (T[s, j] - T[s, i]))
    return np.vstack(pts) if pts else np.empty((0, 3))


def _polygon_area(q: np.ndarray, c: np.ndarray, d: np.ndarray) -> float:
    """Convex-hull area of the section points projected onto the slicing plane (robust to noise)."""
    e1, e2 = _perp_basis(d)
    pts = sorted(set(map(tuple, np.round(np.c_[(q - c) @ e1, (q - c) @ e2], 9))))
    if len(pts) < 3:
        return 0.0

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for pt in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], pt) <= 0:
            lower.pop()
        lower.append(pt)
    for pt in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], pt) <= 0:
            upper.pop()
        upper.append(pt)
    h = np.asarray(lower[:-1] + upper[:-1])
    x, y = h[:, 0], h[:, 1]
    return float(0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))


def area_profile(case: Case, step: float = 1e-3, max_len: float = 0.30) -> dict:
    """March from the descending outlet into the vessel; return arc length and area arrays (SI)."""
    wall = read_stl(case.path / f"{case.wall}.stl") * case.scale
    cap = case.caps[case.desc_outlet]
    c0, d = cap["centroid"].copy(), cap["normal"].copy()
    if np.dot(wall.reshape(-1, 3).mean(0) - c0, d) < 0:
        d = -d
    a_out = cap["area"]
    r_search = 1.6 * np.sqrt(a_out / np.pi)
    s_list, a_list, centers = [], [], []
    center, s = c0, 0.0
    for k in range(int(max_len / step)):
        p = center + (0.5 if k == 0 else 1.0) * step * d
        pts = _slice(wall, p, d)
        if len(pts) < 8:
            break
        rad = pts - p - np.outer((pts - p) @ d, d)
        q = pts[np.linalg.norm(rad, axis=1) < r_search]
        if len(q) < 8:
            break
        newc = q.mean(0)
        area = _polygon_area(q, newc, d)
        if a_list and (area < 0.35 * a_list[-1] or np.linalg.norm(newc - center) > 3 * step + r_search):
            break  # lost the lumen (plane tangential to the arch) - stop marching
        s += step
        s_list.append(s)
        a_list.append(area)
        centers.append(newc)
        if area > 4.0 * a_out:  # reached the arch / branch region
            break
        if len(centers) >= 4:
            nd = centers[-1] - centers[-4]
            if np.linalg.norm(nd) > 0:
                d = 0.5 * d + 0.5 * nd / np.linalg.norm(nd)
                d /= np.linalg.norm(d)
        center = newc
        r_search = max(1.6 * np.sqrt(area / np.pi), 0.8 * r_search)
    return {"s": np.asarray(s_list), "area": np.asarray(a_list), "centers": np.asarray(centers)}


def geometry_metrics(case: Case, override_min_diameter_mm: float | None = None) -> dict:
    """Coarctation metrics from the area profile (or from a user override)."""
    prof = area_profile(case)
    s, a = prof["s"], prof["area"]
    a_out = case.caps[case.desc_outlet]["area"]
    ok = len(a) >= 10
    if ok:
        # ignore the last few slices (arch entry) and the first 3 mm (cap artefacts)
        core = slice(3, max(4, len(a) - 5))
        i_min = int(np.argmin(a[core]) + core.start)
        a_min = float(a[i_min])
        a_ref = float(np.median(a[: i_min])) if i_min > 3 else a_out
        thr = 0.75 * a_ref
        below = np.where(a < thr)[0]
        length = float((below.max() - below.min() + 1) * (s[1] - s[0])) if below.size else 0.002
        source = "STL area profile (marching slices from descending outlet)"
    else:
        i_min, a_min, a_ref, length = -1, a_out, a_out, 0.002
        source = "fallback: descending outlet area (profile failed)"
    if override_min_diameter_mm:
        a_min = np.pi * (override_min_diameter_mm * 1e-3) ** 2 / 4
        source = "user override of throat diameter"
    ratio = a_min / a_ref
    return {
        "source": source,
        "profile_points": int(len(a)),
        "profile_length_mm": round(float(s[-1]) * 1e3, 1) if len(s) else 0.0,
        "throat_position_mm_from_desc_outlet": round(float(s[i_min]) * 1e3, 1) if i_min >= 0 else None,
        "throat_area_mm2": round(a_min * 1e6, 2),
        "throat_diameter_mm": round(2 * np.sqrt(a_min / np.pi) * 1e3, 2),
        "reference_area_mm2": round(a_ref * 1e6, 2),
        "reference_diameter_mm": round(2 * np.sqrt(a_ref / np.pi) * 1e3, 2),
        "area_ratio_throat_to_ref": round(ratio, 3),
        "diameter_stenosis_pct": round((1 - np.sqrt(ratio)) * 100, 1),
        "stenosis_length_mm": round(max(length, 0.002) * 1e3, 1),
        "_s": s,
        "_area": a,
        "_a_min": a_min,
        "_a_ref": a_ref,
        "_length": max(length, 0.002),
    }


def public(d: dict) -> dict:
    """Strip private numpy arrays for JSON/LLM output."""
    return {k: v for k, v in d.items() if not k.startswith("_")}
