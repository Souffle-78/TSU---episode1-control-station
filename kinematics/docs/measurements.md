# TCP measurement log / Журнал измерений TCP

## 2026-11-17 — first ruler measurement (provisional)

Operator: Zhang Hanjie  
Robot: EPISODE1, X42S_V1.0, 12 V, all six joints software-zeroed  
Zero pose: manually aligned to the CAD upright/home pose (visual, not metrology)

### Pose status — important

Last confirmed state before the photos:

```text
2026-11-17T16:13:37  J1 = +2.000°  J2..J6 = 0.000°  valid=True
```

The ruler photos were taken later, but no `state` output after returning J1 to 0
was recorded. **The photos may therefore be at J1 = +2°, not at home.**
Do not treat the values below as a confirmed home measurement until J1 is
returned to 0 and re-measured.

### Tape/ruler values

| item | value | note |
|---|---:|---|
| base footprint | 150 × 150 mm | manual |
| base to J6 flange, vertical | 430.5 mm | ruler; may be to flange top edge, not center |
| horizontal J3–J6 chain | ~305 mm | includes the 56 mm J3–J4 vertical segment |
| J1 axis to flange, horizontal | ~304 mm | derived: 305 − 56 + 55 |
| lateral offset y | assumed 0 | **not actually measured with a plumb line** |

Provisional TCP estimate:

```text
[304, 0, 430.5] mm
```

Official CAD/FK at `q = [0,90,0,0,0,0]°`:

```text
[302, 0, 422] mm
```

Difference: `[+2, 0, +8.5] mm`. The z difference is consistent with measuring to
the flange cap/top rather than the flange center.

### Next measurement

1. `armctl.py state`; if J1 ≠ 0, move it back to 0.
2. Mark the home plumb point P0 on the table.
3. Move J1 +2°; mark P1.
4. Measure P0→P1:
   - expected Δx ≈ −1.7 mm
   - expected Δy ≈ +10.6 mm if J1+ is left / DH-positive
   - expected Δz ≈ 0
5. Return J1 to 0.
6. Record the sign of Δy; it decides whether the FK joint sign must be flipped.

Do not run IK on hardware until this sign and the home point are confirmed.

## 2026-11-24 — P0 home measurement (operator)

Reference: **J6 flange center** (not the cap).

```text
q (assumed home) = [0, 0, 0, 0, 0, 0]
FK               = (302, 0, 422) mm
measured x       = 304 mm
y                = +1 mm  (magnitude ~1 mm; left-positive convention)
z                = 423 mm  (to flange center)

Δ = (+2, +1, +1) mm
```

Result: home TCP position matches within ±2 mm; no DH adjustment applied.

**Important caveat (2026-11-24):** the J1 zero position was subsequently changed and J1
limits must be re-measured with the App limit-calibration dialog. This P0 is valid only
for the J1 zero used during the measurement; repeat P0 after the new zero and after
saving new limits before using it in the final report. Do not mix this P0 with the old
provisional cap value 430.5 mm.

Next: with the new J1 zero, re-zero J1 in the App, re-measure P0, then P1/P2
(J2 +10°, J3 +10°) for a full FK check.

## 2026-12-01 — J1 range and positive-direction limitation

- J1 mechanical range measured in the current CAD-zero pose: **−180° … +160°**.
- Positive motion is **intermittent**: about every 1–2 positive moves the motor loses torque / stalls, at arbitrary positions (no fixed +30° stop):
  - audible “da-da-da” step loss;
  - position error ~2.4° output shaft;
  - 3 s no-motion protection.
- Negative motion is continuous and normal. Hand assistance lets it pass.
- Preliminary cause: direction-dependent intermittent step loss / one-phase contact or driver current issue, not a fixed mechanical stop; base harness, coupling and reducer/bearing still need inspection. Not confirmed by disassembly.
- **Software limit set to −180° … +160°** in `arm/config/joints.json` per user request; however positive automatic motion remains unsafe at any position until the intermittent stall is repaired; do not use J1 positive auto motion.
- This limitation does not change the DH model; it only blocks unsafe J1 positive travel.
