# Кинематика EPISODE1

Краткое руководство. Подробности — в `docs/KINEMATICS.md` и
`docs/advisor_report_ru.md`.

## Что внутри

- `episode1_model.py` — DH, прямая кинематика, якобиан, численная обратная
  кинематика (DLS), CLI;
- `tests/test_model.py` — 9 автотестов;
- `make_kinematic_diagram.py` — схема с осями и длинами звеньев;
- `make_three_views.py` — три проекции из STEP (нужен FreeCAD);
- `docs/advisor_report_ru.md` — отчёт для научного руководителя.

## Быстрый запуск

```bash
cd ~/robot-2026/kinematics
./run.sh episode1_model.py fk --q-deg "0 90 0 0 0 0"
./run.sh episode1_model.py ik --xyz "302 0 422" --rpy-deg "135 -90 45" \
  --q0-deg "0 90 0 0 0 0"
```

Проверка:

```bash
./run.sh -m unittest discover -s tests -v
```

Если в системном Python нет numpy:

```bash
/Applications/FreeCAD.app/Contents/Resources/bin/python -m unittest discover -s tests -v
```

## Важно

`q = [0, 90, 0, 0, 0, 0]°` — официальное вертикальное положение,
`m = [180, 90, 83, 30, 110, 30]°`; TCP `[302, 0, 422]` мм.
Углы `armctl.py` — это **не** `q` и **не** `m`: перед подстановкой в формулы
нужно измерить смещение нуля и направление каждой оси (раздел 7 в
`docs/KINEMATICS.md`).

Натурная проверка TCP ещё не выполнена; все числа в отчёте — расчётные.
