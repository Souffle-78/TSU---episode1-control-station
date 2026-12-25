from __future__ import annotations

from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(__file__).resolve().parent
OUT = BASE / "advisor_report_zh_interim.docx"
LATIN = "Times New Roman"
CJK = "宋体"
HEAD_CJK = "黑体"
MATH = "Cambria Math"


def set_run_font(run, size=None, bold=None, italic=None, color=None, math=False):
    name = MATH if math else LATIN
    run.font.name = name
    rPr = run._element.get_or_add_rPr()
    rPr.rFonts.set(qn("w:ascii"), name)
    rPr.rFonts.set(qn("w:hAnsi"), name)
    rPr.rFonts.set(qn("w:eastAsia"), CJK)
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


def cell_margins(cell, top=70, bottom=70, left=90, right=90):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for tag, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        el = OxmlElement(f"w:{tag}")
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tcPr.append(mar)


def page_field(p):
    r = p.add_run("第 ")
    set_run_font(r, size=9, color=(90, 90, 90))
    begin = OxmlElement("w:fldChar"); begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = " PAGE "
    sep = OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"), "separate")
    end = OxmlElement("w:fldChar"); end.set(qn("w:fldCharType"), "end")
    r._r.append(begin); r._r.append(instr); r._r.append(sep); r._r.append(end)
    r2 = p.add_run(" 页")
    set_run_font(r2, size=9, color=(90, 90, 90))


def P(text="", align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True, before=0, after=5,
      line=1.5, bold=False, italic=False, size=12, color=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.first_line_indent = Cm(1.0) if indent else Cm(0)
    if text:
        r = p.add_run(text)
        set_run_font(r, size=size, bold=bold, italic=italic, color=color)
    return p


def H1(text):
    p = doc.add_paragraph(style="Heading 1")
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.space_before = Pt(12)
    pf.space_after = Pt(5)
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size=14, bold=True, color=(0, 0, 0))
    r._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), HEAD_CJK)
    return p


def H2(text):
    p = doc.add_paragraph(style="Heading 2")
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.space_before = Pt(8)
    pf.space_after = Pt(3)
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size=12, bold=True, color=(0, 0, 0))
    r._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), HEAD_CJK)
    return p


def F(text, after=6):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.first_line_indent = Cm(0)
    pf.space_before = Pt(4)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.0
    pf.keep_together = True
    lines = text.split("\n")
    for i, line in enumerate(lines):
        r = p.add_run(line)
        set_run_font(r, size=10.5, math=True)
        if i < len(lines) - 1:
            r.add_break()
    return p


def T(headers, rows, widths, caption=None, font_size=8.8):
    if caption:
        cp = doc.add_paragraph()
        cp.paragraph_format.first_line_indent = Cm(0)
        cp.paragraph_format.space_before = Pt(4)
        cp.paragraph_format.space_after = Pt(2)
        cp.paragraph_format.keep_with_next = True
        r = cp.add_run(caption)
        set_run_font(r, size=9.2, bold=True)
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
        shade(c, "1F4E79")
        cell_margins(c)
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
            cell_margins(c)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            set_run_font(r, size=font_size)
    for idx, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
        if idx < len(table.rows) - 1:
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


def FIG(path, width_cm, caption):
    doc.add_picture(str(path), width=Cm(width_cm))
    p = doc.paragraphs[-1]
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(2)
    cp = doc.add_paragraph()
    cp.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.first_line_indent = Cm(0)
    cp.paragraph_format.space_after = Pt(6)
    r = cp.add_run(caption)
    set_run_font(r, size=9.2, italic=True)


doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.0)
sec.bottom_margin = Cm(2.0)
sec.left_margin = Cm(3.0)
sec.right_margin = Cm(1.5)
sec.different_first_page_header_footer = True

normal = doc.styles["Normal"]
normal.font.name = LATIN
normal.font.size = Pt(12)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), CJK)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(5)
normal.paragraph_format.first_line_indent = Cm(1.0)
for name, size in (("Heading 1", 14), ("Heading 2", 12)):
    st = doc.styles[name]
    st.font.name = LATIN
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0, 0, 0)
    st._element.rPr.rFonts.set(qn("w:eastAsia"), HEAD_CJK)
    st.paragraph_format.first_line_indent = Cm(0)

footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
page_field(footer)

# -------- cover --------
for _ in range(3):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("托木斯克国立大学")
set_run_font(r, size=16, bold=True)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("机器人工程方向")
set_run_font(r, size=12)
for _ in range(5):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("中 期 报 告")
set_run_font(r, size=22, bold=True)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("六轴机械臂 EPISODE1 运动学建模与求解")
set_run_font(r, size=15, bold=True)
for _ in range(6):
    doc.add_paragraph()
for line in ("完成人：张涵杰", "班级：102301a", "指导教师：Фролов"):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.right_indent = Cm(1.0)
    r = p.add_run(line)
    set_run_font(r, size=12)
for _ in range(2):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("2026 年 11 月")
set_run_font(r, size=12)
p.add_run().add_break(WD_BREAK.PAGE)

# -------- abstract --------
H1("摘要")
P("本报告给出 EPISODE1 六轴机械臂的运动学建模、正运动学（FK）、逆运动学（IK）、"
  "程序实现和初步实测结果。模型采用厂家提供的 DH 参数和电机角—DH 角换算关系；"
  "正运动学用齐次变换矩阵连乘，逆运动学用带阻尼的最小二乘迭代（DLS/Levenberg–Marquardt）。"
  "程序已通过 9 项自动测试，并在 home、P2、P3 三个有效姿态下完成 TCP 实测："
  "P0 实测 (301, 0, 418) mm，与 FK 的 z 偏置为 −4 mm；P2 误差约 8.5 mm；"
  "P3 绝对误差 4.0 mm，与 P0 同偏置，相对 P0 的位移误差约 1 mm。"
  "P1 因 J2 方向映射修正前的数据不再用于结论。")

# -------- 1 --------
H1("1 任务与目标")
P("本阶段的目标是建立一套可用于实际控制的六轴运动学模型：既能由六个关节角算出末端位姿，"
  "也能由目标位姿反算出关节角，并能在程序中重复运行、便于检查。")
P("具体任务如下：")
P("（1）画出机构简图，标明连杆、关节、转轴方向和主要尺寸；")
P("（2）建立 DH 参数表，推导正运动学公式，并给出数值算例；")
P("（3）实现逆运动学，考虑关节限位和多解问题；")
P("（4）在真实机械臂上测量末端位置，与计算结果对比；")
P("（5）整理中期报告，说明已完成内容、计算方法和验证结果。")


# -------- 2 --------
H1("2 原始数据与来源")
P("本模型采用 enpeicv 官方资料和 Episode1 服务器源码中的参数，主要指标见表 1。")
T(["项目", "数值"], [
    ["轴数", "6"],
    ["额定负载", "500 g"],
    ["最大工作半径", "510 mm"],
    ["供电", "12 V DC，最大 10 A"],
    ["本体质量（不含夹爪）", "8.3 kg"],
    ["重复定位精度", "±0.03 mm（厂家数据，非标准测试条件）"],
    ["减速比 J1…J6", "25、20、25、10、4、1"],
    ["机械范围", "J1 0…340°，J2 0…180°，J3 0…163°，J4 0…335°，J5 0…220°，J6 0…335°"],
], [5.3, 10.2], "表 1  机械臂主要参数")
P("资料出处：厂家页面 [1]、服务器源码 episodeServer.py [2]、官方 URDF 包 student_ros.zip [3] "
  "和 STEP 模型 [4]。URDF 包已于 2026-11-26 取得（22 226 484 字节），其中 "
  "episode1_urdf_1113.urdf 含 6 个转动关节，用于核对关节轴线和原点；"
  "DH 参数取自官方源码，几何形状再用 STEP 模型核对。")
P("必须区分“机械限位”和“DH 角度范围”。例如厂家代码给 J1 的 q 范围是 −180°…+140°，"
  "但实际机械范围是 0°…340°。运动学计算使用 q 的范围，实际控制使用经过标定的软限位，"
  "两者不能混用。")

# -------- 3 --------
H1("3 坐标系、零位与角度换算")
H2("3.1 基坐标系")
P("基坐标系 {0} 的原点取在 J1 轴线与底面的交点；+x 向前，+y 向左，+z 向上。"
  "采用标准 DH 变换：")
F("Aᵢ = Rot_z(θᵢ) · Trans_z(dᵢ) · Trans_x(aᵢ) · Rot_x(αᵢ)")
P("其中 θᵢ 是第 i 个关节的 DH 角，dᵢ、aᵢ、αᵢ 是第 i 根连杆的 DH 参数。"
  "Aᵢ 描述从坐标系 i−1 到 i 的变换。")
H2("3.2 零位")
P("厂家给出的“竖直”零位用电机角 m 和 DH 角 q 表示如下：")
F("m_home = [180, 90, 83, 30, 110, 30]°\nq_home = [0, 90, 0, 0, 0, 0]°")
P("该姿态下法兰中心计算值为 (302, 0, 422) mm。完全折叠的 q = [0, 0, 0, 0, 0, 0]° "
  "对应 (311, 0, −81) mm，只是测试姿态，不是工作零位。")
P("软件零位与运动学零位不是同一个概念。当前 App 以 CAD 中的竖直姿态作为软件零位，"
  "但 J1 的零点后来被重新调整过；因此在最终验证前，必须重新对齐“App 角度—电机角 m—DH 角 q”。")
H2("3.3 电机角与 DH 角的换算")
P("官方换算关系为：")
F("q₁ = m₁ − 180      m₁ = q₁ + 180\n"
  "q₂ = 180 − m₂      m₂ = 180 − q₂\n"
  "q₃ = 83 − m₃       m₃ = 83 − q₃\n"
  "q₄ = m₄ − 30       m₄ = q₄ + 30\n"
  "q₅ = 110 − m₅      m₅ = 110 − q₅\n"
  "q₆ = m₆ − 30       m₆ = q₆ + 30")
P("这些 180°、90°、83°、30°、110°、30° 是电机零位与 DH 零位之间的偏置，不是连杆长度。"
  "因此不能直接把 armctl 显示的角度代入 DH 公式，必须先做零位标定。")

T(["i", "关节", "dᵢ/mm", "aᵢ/mm", "αᵢ/(°)", "q 范围/(°)", "home 轴", "home 原点/mm"], [
    ["1", "J1", "166", "55", "+90", "−180…+140", "+z", "(0, 0, 0)"],
    ["2", "J2", "0", "200", "0", "0…180", "−y", "(55, 0, 166)"],
    ["3", "J3", "0", "56", "+90", "−80…+83", "−y", "(55, 0, 366)"],
    ["4", "J4", "192", "0", "−90", "−30…+270", "+x", "(55, 0, 422)"],
    ["5", "J5", "0", "0", "+90", "−110…+110", "−y", "(247, 0, 422)"],
    ["6", "J6", "55", "0", "0", "−30…+290", "+x", "(247, 0, 422)"],
], [0.8, 1.0, 1.2, 1.2, 1.1, 2.6, 2.3, 3.0], "表 2  DH 参数与 home 姿态下的关节轴", font_size=8.4)

# -------- 4 --------
H1("4 正运动学")
P("本阶段正运动学的主要计算算法采用指数积（Product of Exponentials，PoE）；"
  "DH 参数表作为几何参数来源，并保留 DH 矩阵连乘作为独立对照。两者使用同一组几何参数，"
  "计算结果应在数值误差范围内一致。")
H2("4.1 主算法：指数积（PoE）")
P("PoE 直接利用 home 姿态的末端位姿 M 和六个关节轴在基坐标系中的螺旋轴 Ŝᵢ：")
F("T(q) = exp(Ŝ₁ d₁) · exp(Ŝ₂ d₂) · ... · exp(Ŝ₆ d₆) · M,   dᵢ = qᵢ − q_home,ᵢ")
P("其中 q_home = [0, 90, 0, 0, 0, 0]°。PoE 不需要为每个连杆单独建立坐标系，"
  "每个关节轴在基坐标系中给出一个螺旋运动；正运动学就是对六个螺旋运动依次作矩阵指数并作用于 M。")
T(["姿态/测试角", "PoE TCP / mm", "DH 对照 TCP / mm", "max |ΔT|"], [
    ["home, q=[0,90,0,0,0,0]°", "(302.000, 0, 422.000)", "(302.000, 0, 422.000)", "5.6×10⁻¹⁶"],
    ["测试角, q=[0,80.57,0,0,0,0]°", "(340.606, 0, 378.071)", "(340.606, 0, 378.071)", "1.1×10⁻¹³"],
    ["P2, q=[0,90,−10,0,0,0]°", "(307.972, 0, 378.258)", "(307.972, 0, 378.258)", "2.1×10⁻¹⁵"],
], [4.8, 4.0, 4.0, 2.5], "表 3  PoE 正运动学结果与 DH 对照", font_size=8.2)
P("PoE 与 DH 的 TCP 和姿态矩阵在数值误差范围内完全一致。PoE 的实现位于 episode1_poe.py；"
  "与 DH 相关的测试合计 14 项全部通过。PoE 是正运动学的主算法，DH 用于参数来源、对照和当前 IK 数值迭代；"
  "PoE 本身不提高真实机械臂的绝对测量精度。表中第二个测试角只用于数值交叉验证，不作为新的实测姿态。")
H2("4.2 DH 参数与矩阵连乘（对照）")
P("单节变换矩阵的展开形式为：")
FORMULA_IMG(BASE / "dh_matrix.png", 14.0)
P("六个矩阵依次相乘，得到法兰坐标系相对基坐标系的位姿：")
F("T₀⁶(q) = A₁(q₁)·A₂(q₂)·A₃(q₃)·A₄(q₄)·A₅(q₅)·A₆(q₆)")
F("p(q) = [T₁₄, T₂₄, T₃₄]ᵀ,     R(q) = T₀⁶[1:3, 1:3]")
P("若工具中心点相对法兰有偏移 t，则再右乘一个平移矩阵：")
F("T_tool = T₀⁶ · T_offset(t)")
P("T_tool 的第四列前三项就是 TCP 坐标，左上 3×3 是姿态矩阵，可进一步换算为 RPY。")
P("几何雅可比 J 用于把关节速度映射到 TCP 速度，也用于逆运动学：")
F("J = [ J_v ; J_ω ],   J_v,i = z_{i−1} × (p − p_{i−1}),   J_ω,i = z_{i−1}")
P("其中 z_{i−1} 是第 i 个关节轴在基坐标系中的方向，p_{i−1} 是该轴上的原点。")
H2("4.3 DH 数值算例")
P("取 home 姿态 q = [0, 90, 0, 0, 0, 0]°，程序输出见表 4。")
T(["项目", "结果"], [
    ["TCP 位置", "(302, 0, 422) mm"],
    ["旋转矩阵 R", "[[0, 0, 1], [0, −1, 0], [1, 0, 0]]"],
    ["RPY 角", "(135, −90, 45)°"],
    ["q = 0 时的 TCP", "(311, 0, −81) mm"],
], [4.8, 10.0], "表 4  home 姿态的正运动学结果（DH 对照）")
P("从几何上看，J1 绕竖直轴旋转底座；J2、J3 构成肩—肘机构，在竖直平面内运动；"
  "J4 控制腕部俯仰，J5 控制腕部旋转，J6 控制法兰自转。"
  "J4、J5、J6 三根轴线在空间中交于一点，因此理论上可以做解析分解；"
  "但为了统一处理限位、多解和奇异位形，本阶段先采用数值方法。")

FIG(BASE / "kinematic_diagram_zh.png", 16.0,
    "图 1  机械臂运动学简图（home 姿态，尺寸单位 mm）")

# -------- 5 --------
H1("5 逆运动学")
H2("5.1 方法")
P("逆运动学的输入是目标位置 p* 和目标姿态 R*，输出是满足关节限位的 q。"
  "六轴臂通常有多组解，例如“肘上/肘下”“腕翻转”等，程序只返回其中一组满足容差的解。")
P("本阶段采用阻尼最小二乘（DLS），即 Levenberg–Marquardt 方法。误差向量由位置误差和姿态误差组成：")
F("e = [ p* − p(q) ;  Log(R*·R(q)ᵀ) ]")
P("Log 把旋转矩阵误差转成“轴—角”向量，避免欧拉角在奇异点附近的不连续。"
  "姿态误差权重取 30，位置权重取 1：")
F("W = diag(1, 1, 1, 30, 30, 30)")
P("迭代步长为：")
F("Δq = (JᵀWᵀWJ + λ²I)⁻¹ JᵀWᵀWe")
F("q_{k+1} = clip(q_k + α·Δq, q_min, q_max)")
P("实现中取 λ = 8，单步限制 0.5 rad，最多 300 次迭代，8 次确定性重启动，"
  "位置容差 1 mm、姿态容差 1°。若所有尝试都不收敛，程序返回 success = false，"
  "不会把任意角度当作解输出。")
H2("5.2 算法步骤")
P("（1）检查目标是否在关节限位内；")
P("（2）选取初始 q₀（当前姿态或预设的多个初值）；")
P("（3）计算 p(q)、R(q)、误差 e 和雅可比 J；")
P("（4）按上式更新 q，并投影到 [q_min, q_max]；")
P("（5）重复直到满足容差或达到最大迭代次数；")
P("（6）失败时换初值重试，全部失败则返回失败标志；")
P("（7）对结果再做一次 FK 校验，必要时选择离当前姿态最近的一组解。")
P("当前 IK 不考虑碰撞、线缆张力和奇异位形规避；这些属于后续完善内容。")
P("自动测试覆盖 home 姿态、折叠姿态、雅可比有限差分、IK 往返、关节限位和不可达目标，"
  "共 9 项，全部通过。")

# -------- 6 --------
H1("6 程序实现与初步实测")
P("计算核心位于 episode1_model.py，主要接口：")
P("• fk(q, tool_offset_mm)：正运动学，返回 T 和 TCP；")
P("• jacobian(q, tool_offset_mm)：几何雅可比；")
P("• motor_to_q(m)、q_to_motor(q)：电机角与 DH 角互换；")
P("• ik(target, q0, q_limits_deg, ...)：带限位和重启动的数值 IK；")
P("• 命令行：fk、ik、map。")
P("运动学简图（图 1）由 DH 参数绘制；三视图（图 2）由 STEP 模型投影得到。"
  "三视图仅作参考，未标公差和粗糙度；可见轮廓高度 454.5 mm，CAD 包围盒 486.5 mm，"
  "差值来自 J6 端盖。")
FIG(BASE / "three_views.png", 12.0,
    "图 2  由 STEP 模型生成的三视图（第一角投影，尺寸单位 mm）")

H2("6.1 TCP 实测（P0/P2/P3）")
P("测量对象为 J6 法兰中心，不含夹爪。用铅垂线把法兰中心投影到桌面，再用直尺测量；"
  "原点取 J1 轴线与桌面交点，+x 向前，+y 向左，+z 向上。P0 为 home；P2 只让 J3 到 +10°；"
  "P3 为 J2 −4.887°、J3 +5.007°（对应 q2=85.113°、q3=−5.007°），J1 全程固定 0°。"
  "P1（J2 +10°）是在 J2 运动学符号修正前测的，旧 FK 参考方向不可用，因此不作为有效验证点。")
T(["姿态", "坐标", "FK/mm", "实测/mm", "误差/mm"], [
    ["P0", "x", "302.00", "301", "−1.00"],
    ["P0", "y", "0.00", "0", "0.00"],
    ["P0", "z", "422.00", "418", "−4.00"],
    ["P2", "x", "307.97", "310", "+2.03"],
    ["P2", "y", "0.00", "0", "0.00"],
    ["P2", "z", "378.26", "370", "−8.26"],
    ["P3", "x", "324.99", "325", "+0.01"],
    ["P3", "y", "0.00", "0", "0.00"],
    ["P3", "z", "378.00", "374", "−4.00"],
], [2.2, 2.2, 3.2, 3.2, 3.2], "表 5  home、P2、P3 姿态 TCP 实测")
P("表中 y 的正方向取左侧（+y 向左）；若测量点位于 +x 轴的右侧，则 y 应取负号。"
  "P0 误差 (−1, 0, −4) mm，模长约 4.1 mm；P2 误差 (+2.03, 0, −8.26) mm，模长约 8.5 mm；"
  "P3 误差 (+0.01, 0, −4.00) mm，模长约 4.0 mm。P3 的 −4 mm 与 P0 的 z 偏置相同，"
  "属于同一测量基准偏置。")
P("相对 P0 的位移：P2 实测 (+9, 0, −48) mm，FK (+5.97, 0, −43.74) mm；"
  "P3 实测 (+24, 0, −44) mm，FK (+22.99, 0, −44.00) mm，相对位移误差约 (+1, 0, 0) mm。"
  "P3 验证了修正后的 J2、J3 方向映射：J2+ 为逆时针/向上，J3+ 为顺时针/向下；"
  "J2+ 对应 q2=90+J2，J3 对应 q3=−J3。DH 参数不修改。")

H2("6.1.1 J1 实测范围与正方向间歇卡阻")
P("在 CAD 零位下测得 J1 机械范围约为 −180°…+160°。现场进一步观察表明，卡阻并不固定在某个角度："
  "J1 向正方向运动时，大约每 1–2 次动作就有一次出现转矩不足/电机卡住；任意位置均可能发生。"
  "卡住时伴随哒哒声、位置误差约 2.4° 输出轴、3 s 保护；反向连续运动正常，手助可越过。")
P("该现象更像与方向相关的间歇性丢步/单相接触或驱动电流问题，而不是某个固定机械限位；"
  "底座线束和减速器/轴承仍需检查，尚未拆机确认，问题暂未解决。")
P("软件限位按实测范围设为 −180°…+160°；但正方向任意位置都可能间歇卡阻，修复前不要用 J1 正方向自动运动。"
  "该限制不改 DH 模型；J1 固定 0° 时 P0/P2/P3 仍可测。")

H2("6.2 上位机程序与控制原理")
P("为了不依赖 ROS2 直接控制机械臂，开发了 PySide6 桌面上位机。程序支持中文、英文、俄文，浅色/深色主题，串口自动识别，六轴状态显示，单关节控制，六轴同步，软限位标定，FK/IK 计算和事件日志。")
P("控制链为：PC → UTC-T01 USB-CAN（SLCAN，500 kbit/s）→ X42S_V1.0 驱动器（ID 1–6）→ 42 步进电机。每个驱动器按 CAN ID =（地址 << 8）| 命令包 寻址。")
P("控制原理：目标输出角 θ_out 先按减速比 R=[25,20,25,10,4,1] 换算成电机轴角 θ_m=θ_out×R，再按 1.8° 步距和细分换算成脉冲数；程序通过 x42s-stepper 发送位置命令，并读取多圈位置、母线电压、相电流和温度。运动前检查软限位和电压，异常时停止或触发保护。")
P("软件分为四层：window/dialogs 负责界面；backend 提供 Demo/SLCAN 两种后端并处理轮询和命令队列；armctl 负责 CAN 帧与驱动器协议；episode1_model 负责 FK/IK。真实硬件上已连接 6 个驱动器（12 V），并验证了 J2/J3 小角度点位控制。")
P("当前实现是点到点位置控制，不是连续轨迹规划；六轴同步使用绝对目标角同时下发。")
FIG(BASE.parents[1] / "app/docs/ui_preview.png", 13.0, "图 3  上位机程序界面（中文浅色主题）")

# -------- 7 --------
H1("7 已取得内容与验证")
P("已取得厂家资料、Episode1 服务器源码和官方 URDF 包 student_ros.zip（2026-11-26，"
  "22 226 484 字节）；URDF 文件 episode1_urdf_1113.urdf 含 6 个转动关节。")
P("在 kinematics/episode1_model.py 中已实现 fk(q)、几何雅可比 jacobian(q)、"
  "motor_to_q/q_to_motor 和数值逆解 ik(target, q0, q_limits_deg)。自动测试覆盖 "
  "home、折叠姿态、雅可比有限差分、IK 往返、关节限位和不可达目标，9 项全部通过。")
P("P0：计算值（302, 0, 422）mm，实测值（301, 0, 418）mm，误差（−1, 0, −4）mm。P2（J3 +10°）：FK（307.97, 0, 378.26）mm，实测（310, 0, 370）mm，误差（+2.03, 0, −8.26）mm。P3（J2 −4.887°、J3 +5.007°）：FK（324.99, 0, 378.00）mm，实测（325, 0, 374）mm，误差（+0.01, 0, −4.00）mm；相对 P0 的位移误差约 1 mm，验证了修正后的 J2/J3 映射。P1 因 J2 符号修正前的旧参考失效，未列入有效验证。")
P("URDF 核对结果：joint1 轴线 +z、原点 (0, 0, 0)；joint2 原点 (0.055, −0.02, 0.166) m、"
  "轴线 −z；joint4 原点 (0, −0.056, −0.02) m。上述小偏移用于核对，"
  "计算模型仍采用官方 DH 参数表。")

# -------- refs --------
H1("参考资料")
for txt in [
    "[1] Enpeicv. EPISODE1 产品资料. https://enpeicv.com/forum.php?mod=viewthread&action=printable&tid=1217（访问日期：2026-11-24）。",
    "[2] Enpeizhao. episode_robot / episodeServer.py. https://github.com/enpeizhao/episode_robot/blob/master/episodeServer.py（访问日期：2026-11-24）。",
    "[3] Enpeicv. student_ros.zip（URDF/ROS2）。https://enpeicv.com/files/ros2/student_ros.zip（访问日期：2026-11-26）；文件 episode1_urdf_1113.urdf。",
    "[4] STEP 模型 episode_urdf_0523.step，SolidWorks 2024，AP203，由导师提供。",
    "[5] 本项目文件：kinematics/episode1_model.py、tests/test_model.py、docs/KINEMATICS.md。",
]:
    P(txt, indent=False, size=10.5, line=1.15)

doc.save(OUT)
print(f"wrote {OUT}")
