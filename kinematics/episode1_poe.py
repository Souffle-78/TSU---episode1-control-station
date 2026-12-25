#!/usr/bin/env python3
"""EPISODE1 forward kinematics using the Product of Exponentials (PoE).

Units: millimetres and radians.  The home configuration is the official
vertical pose q = [0, 90, 0, 0, 0, 0] deg, TCP at the J6 flange centre.

Space screw axes are defined at the same home configuration:
    S_i = [omega_i; v_i],  v_i = -omega_i x p_i
and the forward map is
    T(q) = exp([S_1] d_1) ... exp([S_6] d_6) M,
    d_i = q_i - q_home,i  (radians).

The axes below are fixed by the official EPISODE1 geometry and are an
independent formulation of the same DH model used by episode1_model.py.
"""
from __future__ import annotations

import argparse
import json
import math
from typing import Sequence

import numpy as np

HOME_Q_DEG = np.array([0.0, 90.0, 0.0, 0.0, 0.0, 0.0], dtype=float)

# Home pose of the J6 flange centre (mm) and its orientation.
HOME_M = np.array([
    [0.0, 0.0, 1.0, 302.0],
    [0.0, -1.0, 0.0, 0.0],
    [1.0, 0.0, 0.0, 422.0],
    [0.0, 0.0, 0.0, 1.0],
], dtype=float)

# Point on each joint axis and unit axis direction, expressed in the base
# frame at the home configuration.
HOME_JOINT_POINTS_MM = np.array([
    [0.0, 0.0, 0.0],      # J1
    [55.0, 0.0, 166.0],   # J2
    [55.0, 0.0, 366.0],   # J3
    [55.0, 0.0, 422.0],   # J4
    [247.0, 0.0, 422.0],  # J5
    [247.0, 0.0, 422.0],  # J6
], dtype=float)

HOME_JOINT_AXES = np.array([
    [0.0, 0.0, 1.0],      # J1: +z
    [0.0, -1.0, 0.0],     # J2: -y
    [0.0, -1.0, 0.0],     # J3: -y
    [1.0, 0.0, 0.0],      # J4: +x
    [0.0, -1.0, 0.0],     # J5: -y
    [1.0, 0.0, 0.0],      # J6: +x
], dtype=float)


def skew(omega: Sequence[float]) -> np.ndarray:
    """Return the 3x3 skew-symmetric matrix [omega]_x."""
    w = np.asarray(omega, dtype=float)
    if w.shape != (3,):
        raise ValueError("omega must have 3 elements")
    return np.array([
        [0.0, -w[2], w[1]],
        [w[2], 0.0, -w[0]],
        [-w[1], w[0], 0.0],
    ], dtype=float)


def screw_axes(points_mm: Sequence[Sequence[float]],
               axes: Sequence[Sequence[float]]) -> np.ndarray:
    """Build space screw axes S=[omega; v], v=-omega x p, from axis data."""
    p = np.asarray(points_mm, dtype=float)
    w = np.asarray(axes, dtype=float)
    if p.shape != (6, 3) or w.shape != (6, 3):
        raise ValueError("need six 3D points and six 3D axes")
    norms = np.linalg.norm(w, axis=1)
    if not np.allclose(norms, 1.0, atol=1e-12):
        raise ValueError("joint axes must be unit vectors")
    v = -np.cross(w, p)
    return np.hstack([w, v])


def exp_screw(S: Sequence[float], theta: float) -> np.ndarray:
    """Exponential map exp([S] theta) for a unit revolute screw axis."""
    S = np.asarray(S, dtype=float)
    if S.shape != (6,):
        raise ValueError("S must be a 6-vector [omega; v]")
    w = S[:3]
    v = S[3:]
    if not np.isclose(np.linalg.norm(w), 1.0, atol=1e-10):
        raise ValueError("omega must be a unit vector")
    K = skew(w)
    th = float(theta)
    R = (np.eye(3)
         + math.sin(th) * K
         + (1.0 - math.cos(th)) * (K @ K))
    p = (np.eye(3) * th
         + (1.0 - math.cos(th)) * K
         + (th - math.sin(th)) * (K @ K)) @ v
    T = np.eye(4, dtype=float)
    T[:3, :3] = R
    T[:3, 3] = p
    return T


SCREWS = screw_axes(HOME_JOINT_POINTS_MM, HOME_JOINT_AXES)


def fk_poe_delta(delta_rad: Sequence[float],
                   M: np.ndarray = HOME_M,
                   screws: np.ndarray = SCREWS) -> np.ndarray:
    """PoE FK for joint displacements from the home configuration (radians)."""
    d = np.asarray(delta_rad, dtype=float)
    if d.shape != (6,):
        raise ValueError("need 6 joint displacements")
    T = np.eye(4, dtype=float)
    for S, di in zip(screws, d):
        T = T @ exp_screw(S, float(di))
    return T @ np.asarray(M, dtype=float)


def fk_poe(q_deg: Sequence[float],
           M: np.ndarray = HOME_M,
           screws: np.ndarray = SCREWS,
           home_q_deg: Sequence[float] = HOME_Q_DEG) -> np.ndarray:
    """PoE FK for absolute DH joint angles q (degrees).

    The returned transform is the flange-centre pose in the base frame (mm).
    """
    q = np.asarray(q_deg, dtype=float)
    h = np.asarray(home_q_deg, dtype=float)
    if q.shape != (6,) or h.shape != (6,):
        raise ValueError("need 6 joint angles")
    delta = np.deg2rad(q - h)
    return fk_poe_delta(delta, M, screws)


def main() -> None:
    parser = argparse.ArgumentParser(description="EPISODE1 PoE forward kinematics")
    parser.add_argument("--q-deg", default="0 90 0 0 0 0",
                        help="absolute DH joint angles in degrees")
    parser.add_argument("--compare", action="store_true",
                        help="also compute DH FK and report max difference")
    args = parser.parse_args()
    q = [float(x) for x in args.q_deg.replace(",", " ").split()]
    T = fk_poe(q)
    out = {
        "method": "Product of Exponentials (PoE)",
        "home_q_deg": HOME_Q_DEG.tolist(),
        "q_deg": q,
        "delta_deg": (np.asarray(q) - HOME_Q_DEG).tolist(),
        "xyz_mm": T[:3, 3].round(4).tolist(),
        "T": T.round(6).tolist(),
    }
    if args.compare:
        from episode1_model import fk as fk_dh
        T_dh = fk_dh(np.deg2rad(q))
        out["dh_xyz_mm"] = T_dh[:3, 3].round(4).tolist()
        out["max_abs_diff"] = float(np.max(np.abs(T - T_dh)))
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
