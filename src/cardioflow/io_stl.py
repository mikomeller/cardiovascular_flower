"""
Author:   Miko Meller
Version:  0.1.0
Purpose:  Minimal STL reader (ASCII + binary) and cap metrics (area, centroid, normal, diameter).
          Pure numpy, no mesh library needed, so the demo runs on any laptop.
Filename: io_stl.py
Pathname: cardiovascular_flower/src/cardioflow/io_stl.py
"""
from __future__ import annotations

import struct
from pathlib import Path

import numpy as np

_BIN = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("a", "<u2")])


def read_stl(path: str | Path) -> np.ndarray:
    """Return triangles as float array of shape (n, 3, 3) in file units."""
    data = Path(path).read_bytes()
    if len(data) >= 84:
        n = struct.unpack("<I", data[80:84])[0]
        if 84 + n * 50 == len(data):
            rec = np.frombuffer(data, dtype=_BIN, count=n, offset=84)
            return rec["v"].astype(float)
    verts = [
        [float(x) for x in line.split()[1:4]]
        for line in data.decode("ascii", "ignore").splitlines()
        if line.strip().startswith("vertex")
    ]
    return np.asarray(verts, dtype=float).reshape(-1, 3, 3)


def cap_metrics(tris: np.ndarray) -> dict:
    """Area, area-weighted centroid, unit normal and equivalent diameter of a (flat) cap."""
    a = tris[:, 1] - tris[:, 0]
    b = tris[:, 2] - tris[:, 0]
    cr = np.cross(a, b)
    areas = 0.5 * np.linalg.norm(cr, axis=1)
    area = float(areas.sum())
    centroid = (tris.mean(axis=1) * areas[:, None]).sum(0) / area
    normal = cr.sum(0)
    normal = normal / np.linalg.norm(normal)
    return {
        "area": area,
        "centroid": centroid,
        "normal": normal,
        "diameter": float(2.0 * np.sqrt(area / np.pi)),
    }
