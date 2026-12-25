# EPISODE1 — Product of Exponentials (PoE) forward kinematics

## What is implemented

`episode1_poe.py` implements the **Product of Exponentials (PoE)** FK for the
EPISODE1 flange centre. Units are mm and radians. It is independent of the
DH FK implementation in `episode1_model.py`; only validation tests import DH.

For a revolute joint with unit axis `omega` and a point `p` on the axis:

```text
S = [omega; v],   v = -omega x p
```

At the home pose `q_home = [0, 90, 0, 0, 0, 0] deg`:

```text
M = [0  0  1  302]
    [0 -1  0    0]
    [1  0  0  422]
    [0  0  0    1]
```

Forward kinematics:

```text
T(q) = exp([S1] d1) ... exp([S6] d6) M
d_i = q_i - q_home_i  (radians)
```

`exp([S] theta)` is the homogeneous exponential map (Rodrigues formula for
rotation plus the corresponding translation). All six joints here are
revolute joints.

## Commands

```bash
cd kinematics
./run.sh -m unittest discover -s tests -v
./run.sh episode1_poe.py --q-deg "0 90 0 0 0 0" --compare
./run.sh episode1_poe.py --q-deg "0 80.57 0 0 0 0" --compare
./run.sh episode1_poe.py --q-deg "0 90 -10 0 0 0" --compare
```

The last three entries are P0, a numerical test angle corresponding to the old P1 angle (not a valid physical validation point), and P2 (J3 +10 deg).
`--compare` prints both PoE and DH TCP positions and the maximum matrix
difference.

## Validation result

| Pose | q (DH, deg) | PoE TCP (mm) | DH TCP (mm) | max abs diff |
|---|---|---:|---:|---:|
| P0 home | [0, 90, 0, 0, 0, 0] | (302.000, 0, 422.000) | (302.000, 0, 422.000) | 5.6e-16 |
| test angle (old P1, invalid) | [0, 80.57, 0, 0, 0, 0] | (340.606, 0, 378.071) | (340.606, 0, 378.071) | 1.1e-13 |
| P2 (J3 +10°) | [0, 90, -10, 0, 0, 0] | (307.972, 0, 378.258) | (307.972, 0, 378.258) | 2.1e-15 |

PoE and DH agree to better than 1e-9. This is a mathematical consistency
check of the FK implementation. It does **not** by itself improve physical
accuracy; the measured TCP residuals remain the P0/P1/P2 residuals from the
report (P0 ~0; P1/P2 have z bias about 8–13 mm).

## Cautions

- `q_deg` in the CLI is the absolute DH angle, not the app angle and not the
  motor angle. The code converts `q - q_home` internally.
- `M` and all `S_i` must be defined at the same home configuration.
- The current model is the flange centre, without gripper/tool offset.
- Do not mix space screw axes (used here) with body screw axes; the product
  order is different (`M * B1 * ... * B6` for body axes).
- PoE is now the primary FK used by the app (`kinematics_page.py` calls
  `fk_poe`); DH remains the source of geometry, a numerical cross-check, and
  the basis of the current IK (geometric Jacobian + DLS).
  A full PoE-based IK/Jacobian is a later extension.
