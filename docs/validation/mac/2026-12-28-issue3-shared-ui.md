# Mac Issue #3 validation — shared UI fixes

Date: 2026-12-28
Branch: `mac/3-shared-ui-fixes`
Scope: shared `app/episode1_app/**` (macOS + Windows共同运行时)

## Changes
- `kinematics_page.py`: q/xyz/rpy spin boxes now 3 decimals; FK/PoE result 3 decimals; IK preserves target fields and shows achieved pose separately.
- `dialogs.py`: offline `ConfigDialog` clears table, shows `PORT: —`, disables limit editing; no DEMO telemetry.
- `i18n.py` + `backend.py` + `window.py`: translated log messages retain key/args; language switch replays full log history through current language.
- `window.py`: first-run/default stays `DEMO`; saved missing port falls back to `DEMO`; Bluetooth ports filtered by description and hardware ID (also shared part of Issue #2; Windows must verify).

## Tests
- `py_compile` of `app/main.py` + `app/episode1_app/*.py`: PASS.
- Kinematics tests: `python -m unittest discover -s tests -v` → **14/14 PASS** (run with runtime Python+numpy).
- Ad-hoc UI test (`/tmp/test_issue3.py`): offline config empty/PORT —; q=85.113 preserved; FK result 324.987/0.000/377.999; IK target unchanged; EN log history `Connected`/`move`; PASS.
- Russian switch test: log history becomes Russian (`Подключено`, `движение`), switch to EN keeps English, connected config 6 rows; PASS.
- Port filter test with fake Windows ports: Bluetooth `COM3` filtered, USB CH340 `COM4` kept; stale saved `COM3` falls back to `DEMO`; PASS.
- macOS packaged app: built with hardware dependencies (`can`, `x42s_stepper`, `serial` listed in PyInstaller TOC); screenshots EN/RU/zh passed.
- Hardware `--connect-test`: **not verified** — no `/dev/cu.usbmodem*` adapter present during this run.

## Evidence
- `issue3-fk.png` — 85.113 / -5.007 input and 3-decimal result.
- `issue3-ik.png` — target unchanged; achieved pose shown separately.
- `issue3-config-offline.png` — offline config empty table and `PORT: —`.
- `issue3-en.png`, `issue3-ru.png` — localized logs after packaged smoke.

## Known limits / next
- Windows CI and Windows offline regression must be run by Windows agent (Issue #2 verification + shared #3 regression).
- Build requires PySide6/numpy from FreeCAD Python plus `can`, `x42s_stepper`, `serial` from `arm/.venv` site-packages; current build was run with combined `PYTHONPATH`.
- J1 physical issue remains unchanged; no motion/homing was attempted in this test.
