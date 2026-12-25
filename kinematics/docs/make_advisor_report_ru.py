from __future__ import annotations

from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(__file__).resolve().parent
OUT = BASE / "advisor_report_ru_interim.docx"
FONT = "Times New Roman"
MATH = "Cambria Math"


def set_run_font(run, name=FONT, size=None, bold=None, italic=None, color=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = RGBColor(*color)


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for tag, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        el = OxmlElement(f"w:{tag}")
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tcPr.append(mar)


def add_page_field(paragraph):
    run = paragraph.add_run("Стр. ")
    set_run_font(run, size=9, color=(90, 90, 90))
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(fld_end)


def P(text="", style=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True,
      before=0, after=6, line=1.4, bold=False, italic=False, size=12,
      color=None, keep=False):
    p = doc.add_paragraph(style=style)
    pf = p.paragraph_format
    pf.alignment = align
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.first_line_indent = Cm(1.25) if indent else Cm(0)
    pf.keep_with_next = keep
    if text:
        r = p.add_run(text)
        set_run_font(r, size=size, bold=bold, italic=italic, color=color)
    return p


def H1(text):
    p = doc.add_paragraph(style="Heading 1")
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size=14, bold=True, color=(0, 0, 0))
    return p


def H2(text):
    p = doc.add_paragraph(style="Heading 2")
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size=12, bold=True, color=(0, 0, 0))
    return p


def FORMULA(text, after=8):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.first_line_indent = Cm(0)
    pf.space_before = Pt(5)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.0
    pf.keep_together = True
    for i, line in enumerate(text.split("\n")):
        r = p.add_run(line)
        set_run_font(r, name=MATH, size=10.5)
        if i < len(text.split("\n")) - 1:
            r.add_break()
    return p


def TABLE(headers, rows, widths, caption=None, font_size=9.2, header_fill="1F4E79"):
    if caption:
        cp = doc.add_paragraph()
        cp.paragraph_format.first_line_indent = Cm(0)
        cp.paragraph_format.space_before = Pt(6)
        cp.paragraph_format.space_after = Pt(3)
        cp.paragraph_format.keep_with_next = True
        r = cp.add_run(caption)
        set_run_font(r, size=9.5, bold=True)
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.allow_autofit = False
    hdr = table.rows[0]
    for i, (h, w) in enumerate(zip(headers, widths)):
        c = hdr.cells[i]
        c.width = Cm(w)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        shade(c, header_fill)
        set_cell_margins(c)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(str(h))
        set_run_font(r, size=font_size, bold=True, color=(255, 255, 255))
    for row in rows:
        cells = table.add_row().cells
        for i, (val, w) in enumerate(zip(row, widths)):
            c = cells[i]
            c.width = Cm(w)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(c)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            set_run_font(r, size=font_size)
    # force widths and keep rows together
    for row_idx, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
        if row_idx < len(table.rows) - 1:
            for cell in row.cells:
                for para in cell.paragraphs:
                    para.paragraph_format.keep_with_next = True
    return table


def FORMULA_IMG(path, width_cm=14.0):
    doc.add_picture(str(path), width=Cm(width_cm))
    p = doc.paragraphs[-1]
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_together = True


def FIGURE(path, width_cm, caption):
    doc.add_picture(str(path), width=Cm(width_cm))
    p = doc.paragraphs[-1]
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    cp = doc.add_paragraph()
    cp.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.first_line_indent = Cm(0)
    cp.paragraph_format.space_after = Pt(8)
    r = cp.add_run(caption)
    set_run_font(r, size=9.5, italic=True)


doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.0)
sec.bottom_margin = Cm(2.0)
sec.left_margin = Cm(3.0)
sec.right_margin = Cm(1.5)
sec.different_first_page_header_footer = True

styles = doc.styles
normal = styles["Normal"]
normal.font.name = FONT
normal.font.size = Pt(12)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
normal.paragraph_format.line_spacing = 1.4
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.first_line_indent = Cm(1.25)

for name, size in (("Heading 1", 14), ("Heading 2", 12)):
    st = styles[name]
    st.font.name = FONT
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0, 0, 0)
    st._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    st.paragraph_format.first_line_indent = Cm(0)
    st.paragraph_format.keep_with_next = True

# footer page numbers
footer_p = sec.footer.paragraphs[0]
footer_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
add_page_field(footer_p)

# ---------------- title page ----------------
for _ in range(3):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("ТОМСКИЙ ГОСУДАРСТВЕННЫЙ УНИВЕРСИТЕТ")
set_run_font(r, size=14, bold=True)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Направление «Робототехника»")
set_run_font(r, size=12)
for _ in range(5):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("ПРОМЕЖУТОЧНЫЙ ОТЧЁТ")
set_run_font(r, size=18, bold=True)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("по кинематике шестиосевого манипулятора EPISODE1")
set_run_font(r, size=14, bold=True)
for _ in range(7):
    doc.add_paragraph()
for line in (
    "Выполнил: Чжан Ханьцзе",
    "группа 102301a",
    "Научный руководитель: Фролов",
):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.right_indent = Cm(1.0)
    r = p.add_run(line)
    set_run_font(r, size=12)
for _ in range(3):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Томск — 2026")
set_run_font(r, size=12)
doc.add_page_break()

# ---------------- annotation ----------------
H1("Аннотация")
P("В отчёте описана кинематическая модель шестиосевого манипулятора EPISODE1, "
  "построенная по официальной таблице Денавита–Хартенберга производителя. "
  "Приведены система координат, нулевое положение, формулы прямой кинематики, "
  "геометрический якобиан и численный метод обратной кинематики. "
  "Описана программная реализация на Python, результаты автотестов и измерения "
  "положения TCP в позах home, P2 и P3. P0 имеет z-смещение −4 мм от FK; ошибка P2 "
  "около 8.5 мм; абсолютная ошибка P3 4.0 мм при том же смещении P0, а ошибка "
  "относительного смещения около 1 мм. P1 исключена: её эталон FK был получен до "
  "исправления знака J2. Приведены границы проверки полученных результатов.")

# ---------------- 1 ----------------
H1("1 Постановка задачи")
P("Цель промежуточного этапа — разработать и программно реализовать кинематическую "
  "модель манипулятора EPISODE1, пригодную для расчёта положения схвата по углам "
  "сочленений и для решения обратной задачи по заданному положению и ориентации.")
P("В рамках этапа необходимо было:")
P("1) построить кинематическую схему с указанием звеньев, осей и направлений вращения;", indent=True)
P("2) получить таблицу DH и формулы прямой кинематики (FK);", indent=True)
P("3) реализовать обратную кинематику (IK) с учётом ограничений сочленений;", indent=True)
P("4) проверить FK на реальном манипуляторе по измеренному положению TCP;", indent=True)
P("5) подготовить промежуточное описание хода решения с формулами и пояснениями.", indent=True)


# ---------------- 2 ----------------
H1("2 Исходные данные")
P("В качестве основы использованы официальные материалы производителя enpeicv и "
  "исходный код серверной части Episode1. Основные характеристики приведены в таблице 1.")
doc.add_page_break()
TABLE(
    ["Параметр", "Значение"],
    [
        ["Число осей", "6"],
        ["Грузоподъёмность", "500 г"],
        ["Максимальный радиус", "510 мм"],
        ["Питание", "12 В постоянного тока, до 10 А"],
        ["Масса без схвата", "8,3 кг"],
        ["Повторяемость", "±0,03 мм (по данным производителя, нестандартный тест)"],
        ["Передаточные числа", "J1…J6 = 25, 20, 25, 10, 4, 1"],
        ["Реальные механические диапазоны", "J1 0…340°, J2 0…180°, J3 0…163°, J4 0…335°, J5 0…220°, J6 0…335°"],
    ],
    widths=[5.5, 10.0],
    caption="Таблица 1 — Основные характеристики EPISODE1",
)
P("Источники: страница производителя [1], файл episodeServer.py в репозитории [2], "
  "официальный URDF-пакет student_ros.zip [3] и STEP-модель episode_urdf_0523.step [4]. "
  "URDF-пакет получен 26.11.2026 (22 226 484 байта); файл episode1_urdf_1113.urdf "
  "содержит шесть вращательных сочленений и использован для сверки осей и начал шарниров. "
  "Расчёт кинематики выполнен по официальной DH-таблице, геометрия дополнительно "
  "сверена со STEP-моделью.")
P("Важно различать механические пределы и диапазоны, заданные в DH-модели. "
  "В коде производителя для J1 указан диапазон −180…+140°, тогда как реальный "
  "механический диапазон составляет 0…340°. Для кинематики используются диапазоны q, "
  "для управления — программные ограничения, которые должны быть откалиброваны "
  "по реальным упорам.")

# ---------------- 3 ----------------
H1("3 Системы координат и нулевое положение")
H2("3.1 Базовая система координат")
P("Базовая система {0} расположена на оси J1 в плоскости основания. Ось +x направлена "
  "вперёд, +y — влево, +z — вверх. Используется стандартная схема Денавита–Хартенберга:")
FORMULA("Aᵢ = Rot_z(θᵢ) · Trans_z(dᵢ) · Trans_x(aᵢ) · Rot_x(αᵢ)")
P("где θᵢ — угол поворота i-го сочленения; dᵢ, aᵢ, αᵢ — геометрические параметры i-го звена. "
  "Матрица Aᵢ описывает переход из системы i−1 в систему i.")
H2("3.2 Нулевое положение")
P("Официальное «вертикальное» положение задаётся углами двигателей m и соответствующими "
  "углами DH q:")
FORMULA("m_home = [180, 90, 83, 30, 110, 30]°\nq_home = [0, 90, 0, 0, 0, 0]°")
P("В этом положении расчётное положение центра фланца J6 равно (302, 0, 422) мм. "
  "Полностью сложенное положение q = [0, 0, 0, 0, 0, 0]° даёт (311, 0, −81) мм; "
  "оно не является рабочим нулём и используется только как тестовая поза.")
P("Отдельно подчеркнём: программный ноль armctl и кинематический ноль q — не одно и то же. "
  "В приложении за ноль было принято положение, совпадающее с CAD-моделью, после чего "
  "нуль J1 был изменён. Поэтому перед окончательной проверкой необходимо заново "
  "сопоставить программные углы приложения, углы двигателей m и углы DH q.")
H2("3.3 Связь углов двигателей и углов DH")
P("Официальные соотношения между углами двигателей m и углами DH q имеют вид:")
FORMULA("q₁ = m₁ − 180     m₁ = q₁ + 180\n"
        "q₂ = 180 − m₂     m₂ = 180 − q₂\n"
        "q₃ = 83 − m₃      m₃ = 83 − q₃\n"
        "q₄ = m₄ − 30      m₄ = q₄ + 30\n"
        "q₅ = 110 − m₅     m₅ = 110 − q₅\n"
        "q₆ = m₆ − 30      m₆ = q₆ + 30")
P("Смещения 180°, 90°, 83°, 30°, 110° и 30° — это не длины звеньев, а разница между "
  "нулями двигателей и нулями DH. Именно поэтому нельзя подставлять в DH углы, "
  "показанные в armctl, без предварительной калибровки соответствия нулей.")

# DH table
TABLE(
    ["i", "Ось", "dᵢ, мм", "aᵢ, мм", "αᵢ, °", "qᵢ min…max, °", "Ось в home", "Начало в home, мм"],
    [
        ["1", "J1", "166", "55", "+90", "−180…+140", "+z", "(0, 0, 0)"],
        ["2", "J2", "0", "200", "0", "0…180", "−y", "(55, 0, 166)"],
        ["3", "J3", "0", "56", "+90", "−80…+83", "−y", "(55, 0, 366)"],
        ["4", "J4", "192", "0", "−90", "−30…+270", "+x", "(55, 0, 422)"],
        ["5", "J5", "0", "0", "+90", "−110…+110", "−y", "(247, 0, 422)"],
        ["6", "J6", "55", "0", "0", "−30…+290", "+x", "(247, 0, 422)"],
    ],
    widths=[0.8, 1.0, 1.25, 1.25, 1.15, 2.75, 2.35, 3.0],
    caption="Таблица 2 — Параметры DH и положение осей в домашней позе",
    font_size=8.5,
)

# ---------------- 4 ----------------
H1("4 Прямая кинематика")
P("В качестве основного алгоритма прямой кинематики в работе используется произведение "
  "экспонент (Product of Exponentials, PoE); таблица DH служит источником геометрических "
  "параметров и независимым контролем. Оба подхода используют одни и те же параметры, "
  "поэтому результаты должны совпадать в пределах численной погрешности.")
H2("4.1 Основной алгоритм: произведение экспонент (PoE)")
P("PoE непосредственно использует позу схвата в домашнем положении M и винтовые оси шести "
  "сочленений Ŝᵢ в базовой системе:")
FORMULA("T(q) = exp(Ŝ₁ d₁) · exp(Ŝ₂ d₂) · ... · exp(Ŝ₆ d₆) · M,   dᵢ = qᵢ − q_home,ᵢ")
P("Здесь q_home = [0, 90, 0, 0, 0, 0]°. Для каждого сочленения задаётся винтовое движение; "
  "прямая кинематика получается последовательным произведением шести матричных экспонент и "
  "позой M, без отдельного присвоения систем координат каждому звену.")
TABLE(
    ["Поза / тестовый угол", "PoE TCP, мм", "DH контроль, мм", "max |ΔT|"],
    [
        ["home, q=[0,90,0,0,0,0]°", "(302.000, 0, 422.000)", "(302.000, 0, 422.000)", "5.6×10⁻¹⁶"],
        ["тест, q=[0,80.57,0,0,0,0]°", "(340.606, 0, 378.071)", "(340.606, 0, 378.071)", "1.1×10⁻¹³"],
        ["P2, q=[0,90,−10,0,0,0]°", "(307.972, 0, 378.258)", "(307.972, 0, 378.258)", "2.1×10⁻¹⁵"],
    ],
    widths=[4.8, 4.0, 4.0, 2.5],
    caption="Таблица 3 — Результаты PoE и сравнение с DH",
    font_size=8.4,
)
P("Положение TCP и матрица ориентации PoE и DH совпадают в пределах численной погрешности. "
  "Реализация PoE находится в episode1_poe.py; вместе с тестами DH проходят 14 тестов. "
  "PoE является основным алгоритмом FK; DH используется как источник параметров, контроль "
  "и основа текущей численной IK. PoE не повышает реальную точность манипулятора. "
  "Второй тестовый угол приведён только для численного сравнения и не является новой измеренной позой.")
H2("4.2 Параметры DH и произведение матриц (источник геометрии и контроль)")
P("Матрица Aᵢ в развёрнутом виде:")
FORMULA_IMG(BASE / "dh_matrix.png", 14.0)
P("Здесь cθᵢ = cos θᵢ, sθᵢ = sin θᵢ и т. д. Произведение матриц даёт положение и "
  "ориентацию системы схвата:")
FORMULA("T₀⁶(q) = A₁(q₁) · A₂(q₂) · A₃(q₃) · A₄(q₄) · A₅(q₅) · A₆(q₆)")
FORMULA("p(q) = [T₁₄, T₂₄, T₃₄]ᵀ,     R(q) = T₀⁶[1:3, 1:3]")
P("Геометрический якобиан связывает скорости сочленений и скорость TCP:")
FORMULA("J = [ J_v ; J_ω ],   J_v,i = z_{i−1} × (p − p_{i−1}),   J_ω,i = z_{i−1}")
P("где z_{i−1} — ось i-го сочленения в базовой системе, p_{i−1} — начало этой оси. "
  "Матрица J используется и для анализа особых положений, и в численной IK.")
P("Если задано смещение инструмента t в системе фланца, то")
FORMULA("T_tool = T₀⁶ · T_offset(t)")
P("Первые три элемента четвёртого столбца T_tool — координаты TCP; блок 3×3 — "
  "матрица поворота, из которой вычисляются углы RPY.")
H2("4.3 Числовой пример DH")
P("Для домашней позы q = [0, 90, 0, 0, 0, 0]° программа даёт (таблица 4):")
TABLE(
    ["Величина", "Значение"],
    [
        ["Положение TCP", "(302, 0, 422) мм"],
        ["Матрица поворота R", "[[0, 0, 1], [0, −1, 0], [1, 0, 0]]"],
        ["Углы RPY", "(135, −90, 45)°"],
        ["Положение q = 0", "(311, 0, −81) мм"],
    ],
    widths=[5.0, 10.0],
    caption="Таблица 4 — Результаты FK (DH-контроль)",
)
P("Геометрический смысл сочленений: J1 вращает основание вокруг вертикальной оси; "
  "J2 и J3 образуют плечо и локоть в вертикальной плоскости; J4 — наклон кисти; "
  "J5 — вращение кисти; J6 — поворот фланца. Оси J4–J6 пересекаются в одной точке, "
  "поэтому аналитическое решение в принципе возможно, но требует аккуратного учёта "
  "смещений и особых положений. На промежуточном этапе выбран численный метод, "
  "который сразу учитывает ограничения и не зависит от конкретной геометрии запястья.")

# figure
FIGURA_W = 15.0
FIGURE(BASE / "kinematic_diagram.png", 16.2,
       "Рисунок 1 — Кинематическая схема EPISODE1 в домашней позе. "
       "Построена по официальной DH-таблице; размеры в мм.")

# ---------------- 5 ----------------
H1("5 Обратная кинематика")
H2("5.1 Постановка и метод")
P("Задача обратной кинематики: по заданному положению p* и ориентации R* найти вектор "
  "углов q, удовлетворяющий ограничениям сочленений. В общем случае решение "
  "многозначно: возможны варианты «локоть вверх/вниз» и «кисть перевёрнута».")
P("Используется демпфированный метод наименьших квадратов (DLS), он же метод "
  "Левенберга–Марквардта. Вектор ошибки включает линейную и угловую части:")
FORMULA("e = [ p* − p(q) ;  Log(R* · R(q)ᵀ) ]")
P("Функция Log переводит матрицу ошибки поворота в вектор оси-угла; это позволяет "
  "избежать вырождения, связанного с углами Эйлера. Матрица весов усиливает "
  "угловую ошибку:")
FORMULA("W = diag(1, 1, 1, 30, 30, 30)")
P("Шаг итерации вычисляется по формуле")
FORMULA("Δq = (Jᵀ Wᵀ W J + λ²I)⁻¹ Jᵀ Wᵀ W e")
FORMULA("q_{k+1} = clip(q_k + α·Δq, q_min, q_max)")
P("где J — геометрический якобиан 6×6, λ — коэффициент демпфирования, α — коэффициент "
  "шага. В реализации приняты λ = 8, ограничение шага 0,5 рад, до 300 итераций, "
  "8 детерминированных перезапусков, допуск 1 мм и 1°. Если решение не найдено, "
  "программа возвращает success = false, а не подставляет произвольные углы.")
H2("5.2 Алгоритм")
P("1. Проверить, что целевая поза достижима по ограничениям q.", indent=True)
P("2. Выбрать начальное приближение q₀ (текущая поза или детерминированный набор).", indent=True)
P("3. Вычислить p(q), R(q), ошибку e и якобиан J.", indent=True)
P("4. Сделать демпфированный шаг и ограничить q пределами.", indent=True)
P("5. Повторять до допуска или исчерпания итераций.", indent=True)
P("6. При неудаче выполнить перезапуск из другого q₀; вернуть success = false, если все попытки неудачны.", indent=True)
P("7. Проверить найденное решение повторным FK и, при необходимости, выбрать решение, ближайшее к текущей позе.", indent=True)
P("Метод не учитывает столкновения, натяжение кабелей и особые положения; это "
  "ограничение явно указано в программной документации.")
P("В автотестах проверены: домашняя поза, сложенная поза, конечные разности якобиана, "
  "обратимость IK, ограничения и недостижимая цель. Все 9 тестов проходят.")

# ---------------- 6 ----------------
H1("6 Программная реализация и результаты")
P("Расчётное ядро находится в файле episode1_model.py. Основные функции:")
P("• fk(q, tool_offset_mm) — прямая кинематика, возвращает матрицу T и TCP;", indent=True)
P("• jacobian(q, tool_offset_mm) — геометрический якобиан;", indent=True)
P("• motor_to_q(m) и q_to_motor(q) — пересчёт углов двигателей и DH;", indent=True)
P("• ik(target, q0, q_limits_deg, ...) — численная IK с ограничениями и перезапусками;", indent=True)
P("• CLI: fk, ik, map.", indent=True)
P("Кинематическая схема (рисунок 1) и трёхпроекционный чертёж (рисунок 2) построены "
  "программно: схема — по DH-параметрам, чертёж — по STEP-модели. Трёхпроекционный "
  "чертёж является справочным, без допусков и шероховатости; его видимая высота "
  "454,5 мм, CAD-габарит 486,5 мм, разница объясняется колпачком J6.")
FIGURE(BASE / "three_views.png", 12.0,
       "Рисунок 2 — Трёхпроекционный чертёж EPISODE1 по STEP-модели "
       "(первый угол, видимые линии; размеры в мм).")
H2("6.1 Измерение TCP (P0/P2/P3)")
P("Измерялся центр фланца J6 без захвата. Отвес из центра фланца на стол, затем линейка; "
  "начало координат — ось J1 на столе, +x вперёд, +y влево, +z вверх. P0 — home; P2 — только J3 +10°; "
  "P3 — J2 −4.887°, J3 +5.007° (чему соответствуют q2=85.113°, q3=−5.007°), J1 всё время 0°. "
  "P1 (J2 +10°) измерена до исправления знака J2 в кинематике; её старый эталон FK неверен, "
  "поэтому она не включена в проверку.")
TABLE(
    ["Поза", "Координата", "FK, мм", "Измерено, мм", "Ошибка, мм"],
    [
        ["P0", "x", "302.00", "301", "−1.00"],
        ["P0", "y", "0.00", "0", "0.00"],
        ["P0", "z", "422.00", "418", "−4.00"],
        ["P2", "x", "307.97", "310", "+2.03"],
        ["P2", "y", "0.00", "0", "0.00"],
        ["P2", "z", "378.26", "370", "−8.26"],
        ["P3", "x", "324.99", "325", "+0.01"],
        ["P3", "y", "0.00", "0", "0.00"],
        ["P3", "z", "378.00", "374", "−4.00"],
    ],
    widths=[2.2, 2.2, 3.2, 3.2, 3.2],
    caption="Таблица 5 — TCP в позах home, P2 и P3",
)
P("Положительное направление y — влево; если точка справа от +x, y отрицателен. "
  "Ошибка P0 равна (−1, 0, −4) мм, норма ≈4.1 мм; P2 — (+2.03, 0, −8.26) мм, норма ≈8.5 мм; "
  "P3 — (+0.01, 0, −4.00) мм, норма ≈4.0 мм. Смещение P3 по z равно смещению P0 и относится "
  "к той же измерительной базе.")
P("Относительно P0: P2 измерено (+9, 0, −48) мм, FK (+5.97, 0, −43.74) мм; "
  "P3 измерено (+24, 0, −44) мм, FK (+22.99, 0, −44.00) мм, ошибка относительного смещения "
  "около (+1, 0, 0) мм. P3 подтверждает исправленные направления: J2+ — против часовой стрелки/вверх, "
  "J3+ — по часовой стрелке/вниз; J2+ соответствует q2=90+J2, J3 соответствует q3=−J3. "
  "DH-параметры не изменяются.")

H2("6.1.1 Диапазон J1 и перемежающееся заклинивание в плюс")
P("В нулевом положении CAD измеренный механический диапазон J1 составляет примерно −180°…+160°. "
  "Дальнейшие наблюдения показали, что заклинивание не привязано к одному углу: при движении J1 в плюс "
  "примерно каждое 1–2-е движение сопровождается недостатком момента/остановкой; это может произойти "
  "в любом положении. При остановке слышен треск двигателя, ошибка положения около 2,4° на выходном валу, "
  "через 3 с срабатывает защита. В минус движение непрерывное и нормальное; при ручной помощи точку удаётся пройти.")
P("Это больше похоже на перемежающийся пропуск шагов/плохой контакт одной фазы или проблему тока драйвера, "
  "чем на фиксированный механический упор. Жгут в основании и редуктор/подшипники ещё нужно проверить; "
  "разборкой не подтверждено, проблема не устранена.")
P("Программный предел по измеренному диапазону — −180°…+160°; но в плюс возможен пропуск шагов в любом месте, "
  "поэтому до ремонта автоматическое движение J1 в плюс использовать нельзя. Ограничение не меняет DH; "
  "при J1=0 измерения P0/P2/P3 выполнимы.")

H2("6.2 Программа верхнего уровня и принцип управления")
P("Для управления манипулятором без ROS2 разработана настольная программа на PySide6. "
  "Она поддерживает русский, китайский и английский языки, светлую и тёмную тему, "
  "автоматический выбор последовательного порта, телеметрию шести осей, управление "
  "отдельным сочленением, синхронное движение шести осей, калибровку программных "
  "пределов, расчёт FK/IK и журнал событий.")
P("Цепочка управления: ПК → UTC-T01 USB-CAN (SLCAN, 500 кбит/с) → драйверы X42S_V1.0 "
  "(ID 1–6) → шаговые двигатели 42. Каждый драйвер адресуется по CAN ID = (адрес << 8) | пакет.")
P("Принцип управления: целевой угол на выходе θ_out пересчитывается в угол вала двигателя "
  "θ_m = θ_out × R, где R = [25, 20, 25, 10, 4, 1], затем в число импульсов по шагу 1,8° "
  "и дроблению шага. Программа отправляет команды позиции через x42s-stepper и читает "
  "многооборотную позицию, напряжение шины, фазный ток и температуру. Перед движением "
  "проверяются программные пределы и напряжение; при ошибке выдаётся остановка или защита.")
P("Программа разделена на четыре уровня: window/dialogs — интерфейс; backend — "
  "демонстрационный и SLCAN-режимы, опрос и очередь команд; armctl — кадры CAN и протокол "
  "драйвера; episode1_model — FK/IK. На реальном стенде подключены все шесть драйверов "
  "(12 В) и проверено управление J2/J3 малыми углами в режиме позиционирования.")
P("Сейчас реализовано позиционирование по точкам, а не непрерывное планирование "
  "траектории; синхронное движение шести осей передаёт абсолютные целевые углы.")
FIGURE(BASE.parents[1] / "app/docs/ui_preview_ru.png", 13.0,
        "Рисунок 3 — Интерфейс программы верхнего уровня (русская светлая тема)")

# ---------------- 7 ----------------
H1("7 Полученные результаты")
P("Официальные материалы производителя, исходный код Episode1 и URDF-пакет "
  "student_ros.zip получены 26.11.2026. URDF загружен с официального сайта "
  "(https://enpeicv.com/files/ros2/student_ros.zip, 22 226 484 байта) и распакован; "
  "файл episode1_urdf_1113.urdf содержит шесть вращательных сочленений.")
P("В kinematics/episode1_model.py реализованы прямая кинематика fk(q), геометрический "
  "якобиан jacobian(q), пересчёт motor_to_q/q_to_motor и численная обратная кинематика "
  "ik(target, q0, q_limits_deg). Автотесты покрывают home, сложенную позу, конечные "
  "разности якобиана, обратимость IK, ограничения и недостижимую цель; все 9 тестов "
  "проходят.")
P("P0: расчёт (302, 0, 422) мм, измерение (301, 0, 418) мм, ошибка (−1, 0, −4) мм. "
  "P2 (J3 +10°): FK (307.97, 0, 378.26) мм, измерение (310, 0, 370) мм, ошибка (+2.03, 0, −8.26) мм. "
  "P3 (J2 −4.887°, J3 +5.007°): FK (324.99, 0, 378.00) мм, измерение (325, 0, 374) мм, "
  "ошибка (+0.01, 0, −4.00) мм; ошибка относительного смещения около 1 мм, что подтверждает "
  "исправленные направления J2/J3. P1 исключена из-за старого эталона до исправления знака J2.")
P("По URDF проверены начала и оси шарниров: joint1 — ось +z, начало (0, 0, 0); "
  "joint2 — начало (0,055; −0,02; 0,166) м, ось −z; joint4 — начало (0; −0,056; −0,02) м. "
  "Эти малые смещения использованы для сверки; расчётной моделью остаётся официальная "
  "DH-таблица.")

# ---------------- sources ----------------
H1("Список источников")
for text in [
    "[1] Enpeicv. EPISODE1: характеристики и материалы. URL: https://enpeicv.com/forum.php?mod=viewthread&action=printable&tid=1217 (дата обращения: 24.11.2026).",
    "[2] Enpeizhao. episode_robot: episodeServer.py. URL: https://github.com/enpeizhao/episode_robot/blob/master/episodeServer.py (дата обращения: 24.11.2026).",
    "[3] Enpeicv. student_ros.zip (URDF/ROS2). URL: https://enpeicv.com/files/ros2/student_ros.zip (дата обращения: 26.11.2026); файл episode1_urdf_1113.urdf.",
    "[4] STEP-модель episode_urdf_0523.step. SolidWorks 2024, AP203, файл предоставлен руководителем.",
    "[5] Репозиторий проекта: kinematics/episode1_model.py, tests/test_model.py, docs/KINEMATICS.md.",
]:
    P(text, indent=False, size=10.5, line=1.0)

# save
doc.save(OUT)
print(f"wrote {OUT}")
