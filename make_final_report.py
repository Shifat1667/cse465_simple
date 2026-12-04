"""
Builds the final CSE465 project report as a Word document.

Run:  python make_final_report.py
Out:  CSE465_Final_Report.docx

The editable Word source is CSE465_Final_Report.docx. The matching PDF is built
independently by make_final_report_pdf.py with ReportLab, so no copy of Microsoft
Word is required to produce either deliverable.

All numbers are taken from results/ and data/; nothing is estimated.
"""
import os
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(ROOT, "results")
OUT_DOCX = os.path.join(ROOT, "CSE465_Final_Report.docx")
DIAGRAM = os.path.join(RESULTS, "final_system_diagram.png")

TITLE = "Model-Based Reinforcement Learning for Atari Using SimPLe"
SUBTITLE = "A CPU-Scale Replication and Empirical Study"
COURSE = "CSE465  ·  Machine Learning Project"
AUTHOR = "Foysal Hasan Shifat"
AUTHOR_ID = "2222347042"
COAUTHOR = "Marzia Hossain"
COAUTHOR_ID = "2222465642"
DATE = "December 2026"

NAVY = RGBColor(0x12, 0x31, 0x4F)
NAVY_HEX = "12314F"
ACCENT_HEX = "2E6DA4"
MUTED_HEX = "61717F"
RULE_HEX = "CBD5DD"
LIGHT_HEX = "F3F6F9"
INK = RGBColor(0x1B, 0x1F, 0x24)
MUTED = RGBColor(0x61, 0x71, 0x7F)

CONTENT_CM = 16.0

FIG = [0]
TAB = [0]


# --------------------------------------------------------------------------- helpers
def set_run_font(run, name="Times New Roman", size=None, bold=None, italic=None,
                 color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run._element.rPr.rFonts.set(qn("w:cs"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def rich(p, text, size=None, color=None, bold=False, italic=False):
    """Add text to paragraph p, honouring **bold** and *italic* markers."""
    parts = re.split(r"(\*\*.+?\*\*|\*[^*]+?\*)", text)
    for part in parts:
        if not part:
            continue
        b, i = bold, italic
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            part, b = part[2:-2], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, i = part[1:-1], True
        run = p.add_run(part)
        set_run_font(run, size=size, bold=b, italic=i, color=color)
    return p


def body(text, space_after=6, first_indent=None, keep_next=False,
         align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.34
    if first_indent is not None:
        pf.first_line_indent = Cm(first_indent)
    if keep_next:
        pf.keep_with_next = True
    rich(p, text)
    return p


def h1(text, page_break=False):
    if page_break:
        doc.add_page_break()
    p = doc.add_heading(text, level=1)
    return p


def h2(text):
    return doc.add_heading(text, level=2)


def display_heading(text):
    """Heading that does not appear in the TOC (Abstract, Contents)."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size=16, bold=True, color=NAVY)
    return p


def bullets(items):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        pf = p.paragraph_format
        pf.space_after = Pt(3)
        pf.line_spacing = 1.3
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        rich(p, it)


def add_rule(color=ACCENT_HEX, size=12, space_before=4, space_after=10):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    pbdr.append(bottom)
    pPr.append(pbdr)


def add_field(paragraph, instr, placeholder="1"):
    run = paragraph.add_run()
    fld = OxmlElement("w:fldChar"); fld.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr
    sep = OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = placeholder
    end = OxmlElement("w:fldChar"); end.set(qn("w:fldCharType"), "end")
    for el in (fld, it, sep, t, end):
        run._r.append(el)


def add_toc():
    p = doc.add_paragraph()
    run = p.add_run()
    fld = OxmlElement("w:fldChar"); fld.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve")
    it.text = r'TOC \o "1-2" \h \z \u'
    sep = OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = "Right-click and choose Update Field to build the contents."
    end = OxmlElement("w:fldChar"); end.set(qn("w:fldCharType"), "end")
    for el in (fld, it, sep, t, end):
        run._r.append(el)


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def table_borders(table, color=RULE_HEX, inside=True, thick_left=None):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    edges = ["top", "left", "bottom", "right"] + (["insideH", "insideV"] if inside else [])
    for edge in edges:
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    if thick_left:
        for edge in ("left",):
            pass
    tblPr.append(borders)


def no_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tblPr.append(borders)


def cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    trPr.append(el)


def cell_text(cell, text, size=9, bold=False, color=None,
              align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.05
    p.alignment = align
    rich(p, str(text), size=size, bold=bold, color=color)


def caption(text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(4)
    pf.space_after = Pt(10)
    pf.line_spacing = 1.1
    rich(p, text, size=8.8, color=MUTED)
    return p


def add_table(rows, widths, header=True, font=9, first_col_bold=False,
              align_right_from=None, repeat_header=True):
    TAB[0] += 1
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    table_borders(t)
    for r_i, row in enumerate(rows):
        tr = t.rows[r_i]
        cant_split(tr)
        if r_i == 0 and repeat_header and header:
            trPr = tr._tr.get_or_add_trPr()
            th = OxmlElement("w:tblHeader")
            trPr.append(th)
        for c_i, value in enumerate(row):
            cell = tr.cells[c_i]
            cell.width = Cm(widths[c_i])
            if header and r_i == 0:
                shade_cell(cell, NAVY_HEX)
                cell_text(cell, value, size=font, bold=True,
                          color=RGBColor(0xFF, 0xFF, 0xFF))
            else:
                if r_i % 2 == 0:
                    shade_cell(cell, LIGHT_HEX)
                al = WD_ALIGN_PARAGRAPH.LEFT
                if align_right_from is not None and c_i >= align_right_from:
                    al = WD_ALIGN_PARAGRAPH.RIGHT
                cell_text(cell, value, size=font,
                          bold=(first_col_bold and c_i == 0), align=al)
    # enforce widths on the grid too
    tblGrid = t._tbl.tblGrid
    for i, gc in enumerate(tblGrid.findall(qn("w:gridCol"))):
        gc.set(qn("w:w"), str(int(widths[i] * 567)))
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def add_callout(text, fill="EEF4FA", bar=ACCENT_HEX):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    cell = t.rows[0].cells[0]
    cell.width = Cm(CONTENT_CM)
    shade_cell(cell, fill)
    tblPr = t._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        el = OxmlElement("w:" + edge)
        if edge == "left":
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "24")
            el.set(qn("w:color"), bar)
        else:
            el.set(qn("w:val"), "nil")
        borders.append(el)
    tblPr.append(borders)
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.3
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    rich(p, text, size=10)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def add_code(text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.4)
    pf.space_before = Pt(4)
    pf.space_after = Pt(8)
    pf.line_spacing = 1.0
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:fill"), LIGHT_HEX)
    pPr.append(shd)
    run = p.add_run(text)
    set_run_font(run, name="Consolas", size=8.6, color=INK)
    return p


def add_figure(path, width_cm, text):
    FIG[0] += 1
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width_cm))
    c = caption(f"**Figure {FIG[0]}.** {text}")
    c.paragraph_format.space_before = Pt(3)
    c.paragraph_format.space_after = Pt(9)


def add_toc_line(text):
    p = doc.add_paragraph(style="Heading 1")
    p.add_run(text)
    return p


# --------------------------------------------------------------------------- diagram
def make_diagram(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

    plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
    fig, ax = plt.subplots(figsize=(11.0, 4.4), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 44)
    ax.axis("off")

    navy = "#12314F"
    ink = "#1B1F24"
    acc = "#2E6DA4"
    fill = "#F3F6F9"
    edge = "#2B4C6F"

    boxes = {
        "game": (3, 4, 24, 10, "Real game\n(ALE / Pong)"),
        "data": (37, 4, 26, 10, "Replay dataset\n10,000 transitions"),
        "wm": (73, 4, 24, 10, "World model\n0.71 M parameters"),
        "ppo": (3, 28, 24, 10, "PPO agent\nshared by both arms"),
        "env": (73, 28, 24, 10, "Imagined env\n64 parallel, H = 16"),
    }
    for (x, y, w, h, label) in boxes.values():
        ax.add_patch(FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.4",
            linewidth=1.1, edgecolor=edge, facecolor=fill))
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
                fontsize=9.0, color=navy)

    def arrow(p1, p2, color=acc, ls="-", lw=1.4):
        ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=14,
                                     linewidth=lw, color=color, linestyle=ls,
                                     shrinkA=3, shrinkB=3))

    def label(x, y, text, color=ink, size=7.8, ha="center"):
        ax.text(x, y, text, ha=ha, va="center", fontsize=size, color=color,
                bbox=dict(boxstyle="round,pad=0.25", facecolor="white",
                          edgecolor="none", alpha=0.95))

    arrow((27.4, 9), (36.4, 9))
    label(31.9, 11.4, "collect\n(counted)")
    arrow((63.4, 9), (72.4, 9))
    label(67.9, 11.4, "train")
    arrow((85, 14.4), (85, 27.4))
    label(89.2, 20.9, "predict frame\n+ reward")
    arrow((72.4, 33), (27.6, 33))
    label(50, 35.6, "imagined transitions (no real interaction)")

    # PPO -> real game, routed down the left side
    ax.plot([15, 15], [27.6, 20.5], color=acc, lw=1.4)
    arrow((15, 20.5), (15, 14.4))
    label(15, 22.9, "act in real game\n(counted)")

    ax.text(50, 3.0, "The baseline replaces the world model with the real game: identical PPO, "
                     "identical budget, no imagined transitions.",
            ha="center", va="center", fontsize=7.8, color="#61717F", style="italic")

    fig.tight_layout(pad=0.2)
    fig.savefig(path, dpi=300, facecolor="white")
    plt.close(fig)


# --------------------------------------------------------------------------- document
doc = Document()


def setup_styles():
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.4)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.5)
    sec.header_distance = Cm(1.2)
    sec.footer_distance = Cm(1.2)
    sec.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(11.5)
    normal.font.color.rgb = INK
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.34

    for name, size, before, after in (("Heading 1", 15.5, 16, 7),
                                      ("Heading 2", 12.5, 12, 5),
                                      ("Heading 3", 11.5, 9, 3)):
        st = doc.styles[name]
        st.font.name = "Times New Roman"
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = NAVY
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.line_spacing = 1.15

    for name in ("List Bullet", "List Number"):
        st = doc.styles[name]
        st.font.name = "Times New Roman"
        st.font.size = Pt(11.5)


def setup_header_footer():
    sec = doc.sections[0]

    # running header (pages 2+)
    hp = sec.header.paragraphs[0]
    hp.paragraph_format.space_after = Pt(2)
    hp.paragraph_format.tab_stops.clear_all()
    hp.paragraph_format.tab_stops.add_tab_stop(Cm(CONTENT_CM), 2)  # right tab
    r = hp.add_run("SimPLe-lite  ·  Model-Based RL for Atari")
    set_run_font(r, size=8, color=MUTED)
    r2 = hp.add_run("\tCSE465  ·  Final Report")
    set_run_font(r2, size=8, color=MUTED)
    pPr = hp._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single"); bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "4"); bottom.set(qn("w:color"), RULE_HEX)
    pbdr.append(bottom); pPr.append(pbdr)

    # footer (pages 2+)
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run("Page ")
    set_run_font(r, size=8.5, color=MUTED)
    add_field(fp, "PAGE", "2")
    r = fp.add_run(" of ")
    set_run_font(r, size=8.5, color=MUTED)
    add_field(fp, "NUMPAGES", "20")

    # first-page header/footer empty
    sec.first_page_header.paragraphs[0].text = ""
    sec.first_page_footer.paragraphs[0].text = ""


def title_page():
    for _ in range(2):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(COURSE.upper())
    set_run_font(r, size=10, bold=True, color=RGBColor(0x2E, 0x6D, 0xA4))

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(26)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(TITLE)
    set_run_font(r, size=25, bold=True, color=NAVY)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(SUBTITLE)
    set_run_font(r, size=13.5, italic=True, color=RGBColor(0x2B, 0x4C, 0x6F))

    add_rule(size=16, space_before=12, space_after=10)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run("FINAL PROJECT REPORT")
    set_run_font(r, size=9.5, bold=True, color=RGBColor(0x61, 0x71, 0x7F))

    # team table, borderless, centred
    t = doc.add_table(rows=2, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    no_borders(t)
    for i, (name, sid) in enumerate(((AUTHOR, AUTHOR_ID), (COAUTHOR, COAUTHOR_ID))):
        c0, c1 = t.rows[i].cells
        c0.width = Cm(8.5); c1.width = Cm(4.0)
        cell_text(c0, name, size=12, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT)
        cell_text(c1, sid, size=11, align=WD_ALIGN_PARAGRAPH.LEFT)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(22)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("Department of Computer Science and Engineering")
    set_run_font(r, size=11, color=MUTED)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(DATE)
    set_run_font(r, size=11, color=MUTED)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(18)
    r = p.add_run("Reference: Kaiser et al., Model-Based Reinforcement Learning for Atari, ICLR 2020")
    set_run_font(r, size=8.8, italic=True, color=MUTED)

    doc.add_page_break()


def abstract():
    display_heading("Abstract")
    body(
        "Model-free reinforcement learning reaches strong performance on Atari, but it "
        "consumes millions of real environment interactions to do so. Model-based "
        "reinforcement learning attempts to reduce that cost by learning a predictive "
        "model of the environment and training the agent inside the model. This report "
        "presents SimPLe-lite, a CPU-scale reimplementation of Simulated Policy Learning "
        "(SimPLe). A 0.71-million-parameter convolutional world model predicts the next "
        "frame and reward from four stacked grayscale frames and an action; a "
        "Gymnasium-compatible imagined environment runs 64 games in parallel; and a PPO "
        "agent implemented from scratch is used unchanged by both experimental arms, so "
        "that the only variable is the source of transitions. Under an equal budget of "
        "30,000 real interactions on Pong, the world model predicts moving pixels 7.2× "
        "better than a copy-last-frame baseline (changed-pixel MSE 0.0033 versus 0.0236) "
        "and reaches 39.9 dB PSNR. Neither arm rises above the random-policy floor, "
        "however: PPO finishes at −20.4, SimPLe-lite at −20.6, and the random policy at "
        "−20.64, while the model-based arm costs 44× more wall-clock time. Open-loop "
        "diagnostics show reward recall decaying to 28.6 % over a 50-step rollout. We "
        "conclude that at this scale the binding constraint is reward fidelity and "
        "imagination horizon rather than pixel fidelity, and we specify the experiments "
        "needed to test that claim."
    )
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.line_spacing = 1.3
    rich(p, "**Keywords:** model-based reinforcement learning, world models, SimPLe, PPO, "
            "Atari, sample efficiency", size=10)


def contents():
    display_heading("Contents")
    add_toc()
    doc.add_page_break()


def introduction():
    h1("1  Introduction")

    h2("1.1  Motivation")
    body(
        "Reinforcement learning has produced agents that play Atari games at superhuman "
        "level, but the sample cost is extreme. PPO needs on the order of tens of millions "
        "of frames to reach strong play on a single game, and each frame is a real "
        "interaction with an emulator that must be executed and stored. This is the central "
        "practical weakness of model-free RL: it is sample-inefficient precisely where "
        "data are expensive, as in robotics, medicine, or any system where a mistake has a "
        "cost. Atari is a useful test bed for the problem because the environment is cheap "
        "enough to run many experiments yet rich enough that competent play requires real "
        "temporal reasoning."
    )
    body(
        "Model-based reinforcement learning attacks the bottleneck by learning a predictive "
        "model of the environment from a modest amount of real interaction and then "
        "training the policy inside that model, where additional experience is effectively "
        "free. SimPLe (Kaiser et al., 2020) is the canonical demonstration at Atari scale. "
        "It trains a video-prediction network on game frames, rolls the agent out inside "
        "the network, and alternates between imagined training and short bursts of real "
        "data. The approach is attractive but fragile: a learned model is wrong in ways "
        "that a policy can exploit, and long imagined rollouts accumulate error until the "
        "imagined game no longer resembles the real one."
    )

    h2("1.2  Problem Statement and Research Question")
    body(
        "This project asks a narrow, falsifiable question. Rather than attempting to "
        "reproduce SimPLe at paper scale, it builds the smallest complete version of the "
        "loop that can answer whether the idea survives a two-orders-of-magnitude "
        "reduction in compute."
    )
    add_callout(
        "**Research question.** Holding the agent architecture, the PPO hyper-parameters, "
        "and the number of real game interactions fixed, does training inside a learned "
        "world model yield a better policy than training directly in the game?"
    )
    body(
        "The comparison is deliberately interpretive. If the world model helps, the gain "
        "must be attributable to the world model and not to a larger network, a better "
        "optimiser, or more gradient steps given to one arm. Both arms therefore instantiate "
        "the same actor-critic network and the same PPO object from the same module, and "
        "the real-interaction budget is enforced by the code rather than by convention."
    )

    h2("1.3  Contributions")
    bullets([
        "**A complete, reproducible CPU-scale implementation of the SimPLe loop.** It "
        "includes data collection, a convolutional world model, a Gymnasium-compatible "
        "imagined environment, PPO written from scratch, evaluation, and figure generation.",
        "**A controlled comparison in which the only experimental variable is the source "
        "of transitions.** Both arms share the policy network, the PPO implementation, and "
        "an equal real-step budget, which is charged by the training scripts themselves.",
        "**A quantitative evaluation of world-model fidelity that separates static "
        "background from moving objects**, including changed-pixel error and open-loop "
        "reward recall, neither of which is captured by overall pixel MSE.",
        "**An empirical negative result together with a mechanistic analysis.** At 30,000 "
        "real interactions the world model does not improve the policy, and the evidence "
        "points to reward fidelity and imagination horizon, rather than pixel fidelity, as "
        "the binding constraint.",
    ])

    h2("1.4  Report Organisation")
    body(
        "Section 2 summarises the background and the SimPLe method. Section 3 relates the "
        "work to nearby literature. Section 4 describes the implemented system in detail. "
        "Section 5 defines the experimental protocol and metrics. Section 6 reports the "
        "results, Section 7 interprets them, and Section 8 states the limitations and "
        "threats to validity. Section 9 concludes and lists the experiments that would "
        "strengthen the claim. Appendices give reproduction commands, a repository map, "
        "and a mapping from the project proposal to the delivered artefacts."
    )


def background():
    h1("2  Background", page_break=True)

    h2("2.1  Model-Free Reinforcement Learning and PPO")
    body(
        "A reinforcement-learning agent interacts with an environment that returns an "
        "observation and a reward at each step. The goal is a policy that maximises "
        "discounted return. Model-free methods learn the policy or a value function "
        "directly from experienced transitions and never build an explicit model of the "
        "environment's dynamics. Proximal Policy Optimization (PPO; Schulman et al., 2017) "
        "is a widely used policy-gradient method that constrains the size of each policy "
        "update with a clipped surrogate objective, which makes training comparatively "
        "stable. Its sample cost, however, is high: every gradient step requires fresh "
        "transitions from the real environment."
    )

    h2("2.2  SimPLe")
    body(
        "SimPLe (Simulated Policy Learning) learns a video-prediction model of the game and "
        "trains the agent inside it. The model receives a short stack of consecutive frames "
        "and an action and predicts the next frame and the reward. In the original paper the "
        "model is stochastic: discrete latent variables are inferred by a posterior that "
        "sees the real next frame and predicted by a prior that sees only the past, and an "
        "LSTM carries the latent state across time. The policy is trained with PPO on "
        "rollouts generated entirely by the model, interleaved with periodic collection of "
        "new real data and retraining of the model. SimPLe uses short imagined rollouts "
        "because prediction error compounds with depth. At a budget of about 100,000 real "
        "interactions it outperforms model-free baselines such as Rainbow and PPO on several "
        "Atari games, although its final score is usually below the best model-free agents "
        "trained on far more data."
    )

    h2("2.3  Why a Learned Model Can Help, and Why It Can Fail")
    body(
        "A model converts compute into data: once trained, it can generate unlimited "
        "imagined experience, so the policy can be improved without touching the real "
        "environment. The difficulty is that the model is an approximation. Errors in the "
        "predicted next state feed back into subsequent predictions, so fidelity decays "
        "with rollout length. A policy optimised inside an imperfect model will find and "
        "exploit its errors, a phenomenon related to objective mismatch (Lambert et al., "
        "2020). The practical question is therefore not whether a world model is accurate "
        "in general, but whether it is accurate over the horizon and in the reward channel "
        "that the policy actually needs."
    )


def related():
    h1("3  Related Work")
    body(
        "Ha and Schmidhuber (2018) demonstrated that a compact latent world model could "
        "support policy learning in vision-based control, establishing the modern "
        "world-model agenda. SimPLe (Kaiser et al., 2020) scaled the idea to Atari with an "
        "explicit video-prediction objective. DreamerV3 (Hafner et al., 2023) replaced "
        "pixel prediction with a latent dynamics model trained by reconstruction and "
        "reward prediction, and achieved strong results across diverse domains with fixed "
        "hyper-parameters. MBPO (Janner et al., 2019) analysed when short model-based "
        "rollouts are trustworthy and introduced branching rollouts to control compounding "
        "error. Lambert et al. (2020) formalised objective mismatch: a model trained to "
        "predict observations well is not necessarily the model that maximises policy "
        "return. On the evaluation side, Agarwal et al. (2021) showed that single-seed, "
        "few-episode comparisons in deep RL are often statistically meaningless. This "
        "project sits at the intersection of these concerns: it builds a small SimPLe-style "
        "system, measures fidelity and return separately, and reports the comparison with "
        "explicit attention to its statistical power."
    )


def method():
    h1("4  Method", page_break=True)
    body(
        "SimPLe-lite is organised as seven modules and eight numbered driver scripts. The "
        "three modules that matter experimentally are the world model, the imagined "
        "environment, and the shared agent. Figure 1 shows the training loop."
    )
    add_figure(DIAGRAM, 15.6,
               "The SimPLe-lite training loop. Each iteration trains the world model on "
               "all real data collected so far, trains PPO inside the imagined environment, "
               "evaluates the policy in the real game, and then collects a small amount of "
               "new real data with the current policy. Only data collection consumes the "
               "real-interaction budget.")

    h2("4.1  Environment and Preprocessing")
    body(
        "The real environment is ALE/Pong-v5 through Gymnasium and ale-py. Each observation "
        "is a 64×64 grayscale frame; four consecutive frames are stacked to give the agent "
        "motion information. The action repeat is four, the Pong scoreboard is cropped out, "
        "and episodes start deterministically. These choices make the game somewhat easier "
        "than the setting used in the original paper, which is stated as a limitation in "
        "Section 8."
    )

    h2("4.2  World Model")
    body(
        "The world model is a convolutional encoder–decoder. A four-frame stack passes "
        "through three stride-2 convolutions (64 → 32 → 16 → 8), producing a 128×8×8 "
        "bottleneck. The chosen action is embedded into a 64-dimensional vector and "
        "broadcast over the bottleneck, after which two residual-style convolutions refine "
        "the representation. The decoder mirrors the encoder with skip connections from "
        "each encoder stage and ends in a single-channel tanh head. The network predicts "
        "the *change* between consecutive frames rather than the frame itself, so the static "
        "background is free: the predicted frame is the last frame plus the predicted "
        "delta. A three-way reward head reads the bottleneck through one hidden layer and "
        "classifies the reward as −1, 0, or +1. The model has 712,388 parameters."
    )
    add_table([
        ["Component", "Specification"],
        ["Input", "4 × 64 × 64 grayscale frames + one of 6 actions"],
        ["Encoder", "3 stride-2 convolutions, 64 → 32 → 16 → 8, 128 channels at 8 × 8"],
        ["Action conditioning", "64-dimensional embedding, broadcast over the bottleneck"],
        ["Refinement", "2 residual-style convolutions"],
        ["Decoder", "Mirrored upsampling with skip connections; tanh output"],
        ["Prediction target", "Frame delta (next frame = last frame + delta)"],
        ["Reward head", "3-way classifier over {−1, 0, +1}"],
        ["Parameters", "712,388"],
    ], widths=[4.4, 11.6], first_col_bold=True)
    caption("**Table 1.** World-model architecture and prediction target.")

    h2("4.3  World-Model Training")
    body(
        "Three training choices carry most of the weight. First, the pixel loss weights "
        "changed pixels ten times more than static ones. Without this weighting the model "
        "can score well by predicting an empty screen, because Pong is almost entirely "
        "background. Second, training is unrolled for four steps, feeding the model its own "
        "clamped predictions as input; this measurably delays the collapse into blur that "
        "unrolled training otherwise produces within about ten steps. Third, reward events "
        "are oversampled to 30 % of each batch because a random policy produces almost none. "
        "That third choice is also the most suspicious one, and Section 7.4 returns to it."
    )
    body(
        "An optional stochastic variant adds eight categorical latent variables with eight "
        "classes each. A posterior sees the real next frame and predicts the latent "
        "distribution; a prior sees only the past. The two are tied by a KL term and the "
        "latent is sampled with a straight-through one-hot estimator. This is a deliberate "
        "simplification of the paper's LSTM prior, and its absence is a plausible "
        "contributor to the fidelity decay documented in Section 6."
    )

    h2("4.4  Imagined Environment")
    body(
        "The batched imagined environment holds 64 games as one tensor. Each step calls the "
        "world model once, appends the predicted frame to the stack, and returns the "
        "predicted reward. Episodes are fixed-horizon and never signal termination; PPO "
        "handles the truncation by bootstrapping from the final value estimate. Starting "
        "states are sampled from real gameplay, so imagined games begin in plausible "
        "situations rather than from noise. A single-frame Gymnasium wrapper is also "
        "provided so that the imagined environment can be validated with Gymnasium's "
        "environment checker."
    )

    h2("4.5  Policy and PPO")
    body(
        "The policy is a three-layer CNN with 32, 64, and 64 channels and a 256-unit fully "
        "connected head, giving 650,535 parameters. Weights use orthogonal initialisation "
        "and the policy head is deliberately small. PPO uses generalised advantage "
        "estimation and the hyper-parameters in Table 2. These values are defined in one "
        "place and are identical for both arms."
    )
    add_table([
        ["Parameter", "Value"],
        ["Learning rate", "2.5 × 10⁻⁴"],
        ["Discount (γ)", "0.99"],
        ["GAE λ", "0.95"],
        ["Clip range", "0.1"],
        ["Epochs per update", "4"],
        ["Minibatches", "4"],
        ["Entropy coefficient", "0.01"],
        ["Value coefficient", "0.5"],
        ["Policy parameters", "650,535"],
    ], widths=[6.5, 9.5], first_col_bold=True)
    caption("**Table 2.** PPO hyper-parameters, shared by the model-based and model-free arms.")

    h2("4.6  Budget Accounting")
    body(
        "The fairness rule is the foundation of the comparison. SimPLe-lite is charged "
        "10,000 initial random steps plus 10,000 policy-collected steps per additional "
        "iteration, for 30,000 in total. The baseline is charged every environment step PPO "
        "takes, which is also 30,000. Evaluation episodes — five per checkpoint, capped at "
        "4,000 environment steps — are excluded from both arms and use identical seeding. "
        "The rule is enforced by the training scripts rather than asserted in prose."
    )


def protocol():
    h1("5  Experimental Protocol", page_break=True)

    h2("5.1  Configuration")
    body(
        "All reported results use the standard preset with the budget reduced to 30,000 and "
        "the iteration count to three. The smoke preset exists only to prove that the "
        "pipeline runs; its numbers are meaningless. Table 3 lists the presets as defined "
        "in `config.py`. The checked-in artefacts correspond to the third row of the table "
        "with the command-line overrides shown."
    )
    add_table([
        ["Preset", "Budget", "Iterations", "Wall clock", "Purpose"],
        ["smoke", "3,000", "2", "≈ 3 min", "Crash-test the pipeline"],
        ["standard", "50,000", "5", "≈ 50 min", "Main experiment (preset default)"],
        ["reported run", "30,000", "3", "≈ 58 min", "The artefacts in this report"],
    ], widths=[3.0, 3.0, 2.8, 3.2, 4.0], first_col_bold=True)
    caption("**Table 3.** Experiment presets from `config.py` and the configuration actually "
            "used for the reported results (`--preset standard --budget 30000 --iterations 3`).")

    h2("5.2  Data")
    body(
        "Phase 3 collects 10,000 transitions of random gameplay in 12 episodes. The rewards "
        "are highly sparse: 231 transitions carry −1, 9,765 carry 0, and only 4 carry +1. "
        "This distribution is the structural reason SimPLe collects data with an improving "
        "policy across many iterations, and it directly limits how much the reward head can "
        "learn in three iterations. Validation is split by episode so that frames from one "
        "game never appear in both training and validation."
    )

    h2("5.3  Software and Hardware")
    body(
        "All experiments ran on a 2-core laptop CPU with no GPU: Python 3.13.17, PyTorch "
        "2.15.0+cpu, Gymnasium 1.4.0, ale-py 0.12.1, and ALE/Pong-v5. World-model training "
        "costs about 0.3 seconds per gradient step; imagination runs at roughly 1,500 steps "
        "per second across 64 parallel games. A GPU would reduce world-model time by "
        "roughly ten times and change nothing else about the experiment."
    )

    h2("5.4  Evaluation and Metrics")
    body(
        "Five evaluation episodes are run per checkpoint in the real game with fixed "
        "seeding, and are excluded from the budget. Pong scores are integers from −21 to "
        "+21, which makes five episodes a coarse instrument: a standard deviation of 0.5 "
        "means four of the five games returned the same score. Table 4 defines the remaining "
        "metrics used in Section 6."
    )
    add_table([
        ["Metric", "Definition"],
        ["One-step MSE", "Mean squared error between the predicted and real next frame, pixels in [0, 1]."],
        ["Changed-pixel MSE", "The same error restricted to pixels that change by more than 0.02 between the last input frame and the real next frame."],
        ["PSNR", "10 log₁₀(1 / MSE), in decibels."],
        ["Object MSE", "Open-loop MSE restricted to pixels that change in the corresponding real transition."],
        ["Margin", "Copy-last-frame MSE divided by model MSE at the same step; 1.0 means no better than repeating the previous frame."],
        ["Reward precision / recall", "Computed with non-zero reward as the positive class on held-out episodes."],
        ["Imagined return", "Sum of predicted rewards over one 16-step imagined episode, averaged across the 64 parallel games."],
    ], widths=[4.4, 11.6], first_col_bold=True)
    caption("**Table 4.** Metric definitions. Every value in Section 6 is produced by the "
            "scripts in the repository from these definitions.")


def results():
    h1("6  Results", page_break=True)

    h2("6.1  World-Model Quality")
    body(
        "Table 5 reports one-step prediction quality on held-out Pong episodes. The "
        "distinction between the first and second row is the important one. Overall MSE "
        "improves by only 2.3× because most of the screen is background that any model can "
        "copy. On the ball and paddles the improvement is 7.2×, which is the difference "
        "between a model that has learned the dynamics and one that has learned to draw a "
        "still image."
    )
    add_table([
        ["Metric", "Model", "Copy last frame", "Ratio"],
        ["One-step MSE, all pixels", "0.000103", "0.000235", "2.3×"],
        ["One-step MSE, changed pixels", "0.0033", "0.0236", "7.2×"],
        ["PSNR", "39.9 dB", "—", "—"],
        ["Reward accuracy", "99.85 %", "—", "—"],
        ["Reward precision", "0.94", "—", "—"],
        ["Reward recall", "1.00", "—", "—"],
        ["Parameters", "0.71 M", "—", "—"],
    ], widths=[6.0, 3.8, 4.0, 2.2], align_right_from=1)
    caption("**Table 5.** One-step prediction quality on held-out Pong episodes "
            "(`results/Pong_wm_onestep.json`). The changed-pixel metric restricts the error "
            "to pixels that move by more than 0.02 between consecutive frames, i.e. the ball "
            "and paddles.")
    add_figure(os.path.join(RESULTS, "Pong_wm_quality.png"), 15.0,
               "World-model prediction quality. Left: prediction error against imagination "
               "depth, for the model and for the copy-last-frame baseline. Right: real and "
               "imagined frames side by side. Paddles and ball remain legible for roughly 10 "
               "to 15 steps and then blur, which is the direct evidence for choosing an "
               "imagination horizon of 16.")
    body(
        "Figure 2 also shows why the horizon is 16. The model is clearly better than the "
        "trivial baseline at one step, but the gap narrows with depth, and by about fifteen "
        "steps the imagined frames are visibly blurred. A longer horizon would give the "
        "policy more imagined reward signal at the cost of training it on frames that no "
        "longer correspond to the game."
    )

    h2("6.2  Agent Performance")
    body(
        "Table 6 reports policy quality in the real game at three checkpoints. The "
        "intervention did not move the score. All baseline checkpoints and all three "
        "model-based checkpoints lie in the interval [−21.0, −20.2], and no agent has "
        "learned to return the ball with any consistency. The model-based arm is 0.2 points "
        "worse at the end and 0.05 points worse on average across the 10,000–30,000 step "
        "window, both well inside the noise of a five-episode evaluation. Reporting this as "
        "a tie would be generous; reporting it as a win would be dishonest."
    )
    add_table([
        ["Method", "Real steps", "Score at 10k", "20k", "30k", "Wall clock"],
        ["Random policy", "0", "−20.64", "—", "—", "—"],
        ["Model-free PPO", "30,000", "−20.4", "−20.4", "−20.4", "1.3 min"],
        ["SimPLe-lite", "30,000", "−21.0", "−20.2", "−20.6", "57.7 min"],
    ], widths=[5.0, 2.9, 2.2, 2.0, 2.0, 2.9], align_right_from=1)
    caption("**Table 6.** Policy quality in the real game, seed 0, five evaluation episodes "
            "per checkpoint (`results/*_seed0.csv`). The random-policy reference is −20.64, "
            "the mean over eleven games.")
    add_figure(os.path.join(RESULTS, "Pong_learning_curves.png"), 13.4,
               "Evaluation score against real interactions for both methods. Neither curve "
               "leaves the random-policy band. The model-based arm briefly dips, which is "
               "consistent with a policy that has learned to exploit an artefact of the "
               "model rather than to return the ball.")
    add_figure(os.path.join(RESULTS, "Pong_wm_error_over_iterations.png"), 12.0,
               "World-model validation error across the three training iterations. The "
               "model continues to improve slightly while the real-game score does not, "
               "which is the central dissociation of this study.")
    body(
        "The cost column is the unambiguous finding. Training inside the world model took "
        "57.7 minutes against 1.3 minutes for the baseline, a factor of 44. Model-based RL "
        "is supposed to convert compute into sample efficiency; at this scale it spends the "
        "compute and returns no score. Figure 3 makes the same point visually: the "
        "model-based curve is not merely flat, it briefly falls, and it never separates from "
        "the random band."
    )

    h2("6.3  Open-Loop Fidelity and the Reward Channel")
    body(
        "A 50-step rollout is started from a real four-frame state and driven by the real "
        "action sequence, so the model sees only its own predictions after the first step. "
        "Table 7 reports object-pixel error at four depths. The model's advantage over "
        "copy-last-frame falls from 2.7× at one step to 1.3× at fifty, while the absolute "
        "error roughly quadruples."
    )
    add_table([
        ["Imagined step", "Object MSE", "Copy last frame", "Margin"],
        ["1", "0.0063", "0.0167", "2.7×"],
        ["10", "0.0149", "0.0315", "2.1×"],
        ["20", "0.0217", "0.0326", "1.5×"],
        ["50", "0.0241", "0.0321", "1.3×"],
    ], widths=[4.0, 4.3, 4.5, 3.2], align_right_from=1)
    caption("**Table 7.** Object-pixel error during open-loop imagination "
            "(`results/Pong_wm_multistep.json`). Reward behaviour over the same rollouts: "
            "accuracy stays at 98.2 % because the model mostly predicts zero reward, but "
            "recall of actual scoring events falls to 28.6 %, so the model misses roughly "
            "seven scoring events in ten.")
    body(
        "This table explains the agent result better than the agent result explains itself. "
        "Two of the three things PPO needs — a faithful next state and a timely reward — "
        "degrade with depth, and the reward signal degrades worst. An agent trained on that "
        "signal is optimising a reward predictor that has learned to say *nothing happened*, "
        "and is then punished for the occasions when it guesses otherwise. Sixteen steps is "
        "the right compromise for this model, but it is a narrow window in which to learn "
        "anything about Pong."
    )

    h2("6.4  Summary of Findings")
    bullets([
        "The world model is real and measurably better than trivial baselines: 7.2× lower "
        "changed-pixel error and 39.9 dB PSNR at one step.",
        "Fidelity decays quickly: the margin over copy-last-frame collapses from 2.7× to "
        "1.3× over fifty steps, and open-loop reward recall falls to 28.6 %.",
        "The agent does not learn: PPO −20.4, SimPLe-lite −20.6, random −20.64, a total "
        "observed range of 0.8 points that is smaller than the evaluation noise.",
        "The efficiency claim is inverted at this scale: 44× more wall-clock time for no "
        "measurable gain.",
    ])


def discussion():
    h1("7  Discussion", page_break=True)
    body(
        "Five mechanisms plausibly explain why the world model did not help. They are not "
        "mutually exclusive, and the experiments needed to separate them are cheap; "
        "Section 9 lists them."
    )

    h2("7.1  The Reward Channel Is Nearly Empty")
    body(
        "The dataset contains roughly four positive reward events in 10,000 random steps. "
        "Pong's reward is sparse by construction, and a random policy almost never scores. "
        "The reward head therefore sees a class (+1) with essentially no training signal, "
        "and the imagined games contain almost no scoring to learn from. This is not a bug "
        "in the implementation; it is the structural reason SimPLe collects data with an "
        "improving policy across many iterations. Three iterations is not enough for that "
        "feedback loop to bootstrap."
    )

    h2("7.2  Compounding Error Truncates Credit Assignment")
    body(
        "Object error triples between step 1 and step 50, and the margin over a trivial "
        "baseline falls to 1.3×. A horizon of 16 contains the damage but also caps the "
        "longest dependency the agent can learn. A Pong rally lasts far longer than sixteen "
        "agent steps, and the reward that ends it is usually outside the window. There is a "
        "genuine tension here between fidelity and credit assignment, and it is the most "
        "interesting thing the project has found."
    )

    h2("7.3  The Representational Ceiling Is Low")
    body(
        "The ball is one to two pixels wide at 64×64 grayscale. The paper's model sees "
        "210×160 RGB and outputs a 256-way softmax per pixel with tens of millions of "
        "parameters; this model has 0.71 million parameters and a regression head. "
        "Predicting a one-pixel object's exact next position is close to the resolution "
        "limit of the representation, and every one-pixel error feeds back into the next "
        "prediction. The comparison in Section 6 should therefore be read as measuring the "
        "ceiling of *this architecture*, not the ceiling of model-based RL."
    )

    h2("7.4  Reward Oversampling May Invite Exploitation")
    body(
        "Reward events are deliberately oversampled to 30 % of each batch during "
        "world-model training against a base rate near one percent. This is necessary to "
        "train the reward head at all, but it teaches the head a distribution in which "
        "rewards are common. At imagination time the head may therefore emit rewards that "
        "the real game would not, and PPO will find and exploit them. The prediction is "
        "testable in one line: compare the mean imagined reward rate per step against the "
        "real rate. If the imagined rate is materially higher, part of the policy's "
        "imagined return is reward hacking, and the transient dip in Figure 3 becomes "
        "explicable."
    )

    h2("7.5  The Budget Has No Headroom on Pong")
    body(
        "PPO needs on the order of millions of agent steps to play Pong well; 30,000 is "
        "about one percent of that. Meanwhile the random policy already sits at the floor of "
        "the score range, so a positive effect would have to appear as a jump from −20.6 to "
        "clearly positive within 30,000 steps. Freeway and Breakout, which the code already "
        "supports, both have far more headroom at the same budget, which is why the single "
        "highest-value change to the experiment is the choice of game, not the size of the "
        "network."
    )
    add_callout(
        "**The charitable reading.** A world model that predicts moving objects seven times "
        "better than a trivial baseline, inside an agent that nevertheless learns nothing, "
        "is not a failed project. It is a measurement of where the bottleneck sits: not in "
        "pixels, but in the reward channel and in the length of the imagination horizon. "
        "That distinction is worth reporting precisely because it is what a larger "
        "replication would need to test."
    )


def limitations():
    h1("8  Limitations and Threats to Validity", page_break=True)
    body(
        "The implementation is complete, but the experiment is underpowered. Table 8 lists "
        "the threats in descending order of severity and the fix for each."
    )
    add_table([
        ["Threat", "Effect on the claim", "Fix"],
        ["Five evaluation episodes", "Confidence interval of roughly ±0.6 points on a scale whose entire observed range is 0.8; cannot resolve small differences", "20–30 episodes per checkpoint"],
        ["One seed", "Cannot separate method effect from initialisation; RL variance between seeds routinely exceeds the effect being measured", "3–5 seeds, report median and interquartile mean"],
        ["Score alone", "Pong score is a coarse, integer, high-variance summary that saturates at the floor", "Add ball-return rate and episode length"],
        ["Reward precision/recall", "Computed over the non-zero class; the +1 class has about four examples, so +1 detection is untested", "Report a full 3×3 confusion matrix"],
        ["Terminal signal", "Imagined episodes never terminate, so value targets never see a true terminal state", "State the limitation; add a done head if horizons grow"],
        ["Environment settings", "Frame skip 4, deterministic starts, and no sticky actions make Pong easier than the paper's setting", "Note in the paper; sticky actions are a one-flag change"],
    ], widths=[3.6, 8.0, 4.4], first_col_bold=True)
    caption("**Table 8.** Threats to validity, in descending order of severity.")
    body(
        "The first two rows are decisive for the strength of the conclusion. Everything else "
        "is a caveat that can be written down; the first two mean the experiment as "
        "currently constituted cannot support any claim about a difference between methods, "
        "positive or negative. This is a property of the measurement design, not of the "
        "implementation, and it is fixable in a few hours of compute."
    )
    body(
        "A further limitation is specific to Pong. Because the random policy already sits at "
        "the floor, the experiment has no headroom. A null result on Pong therefore cannot "
        "distinguish *model-based RL does not help here* from *this game at this budget "
        "cannot show anything*. The code supports Freeway and Breakout, which were only "
        "smoke-tested; using one of them is the most direct remedy."
    )


def conclusion():
    h1("9  Conclusion and Future Work", page_break=True)

    h2("9.1  Conclusion")
    body(
        "SimPLe-lite is complete, instrumented, and honest. It trains a small world model "
        "that genuinely predicts Pong's moving objects far better than a trivial baseline, "
        "wraps it in a Gymnasium-compatible imagined environment, and trains an identical "
        "PPO agent inside and outside that model under a strictly equal interaction budget. "
        "At 30,000 real interactions the model-based agent does not beat the model-free one, "
        "and it costs 44× more compute to reach the same floor."
    )
    body(
        "That result is worth reporting as it stands. The measurements already in the "
        "repository point at reward fidelity and horizon length, not pixel fidelity, as the "
        "binding constraint. The world model is good at what it was trained to do; the "
        "policy is not learning because the signal it needs decays faster than the "
        "appearance it sees."
    )

    h2("9.2  Future Work")
    body(
        "The following steps are ordered by information gained per hour spent. P0 and P1 "
        "are prerequisites for any comparative claim; P2 is what makes the project "
        "scientifically interesting."
    )
    add_table([
        ["Priority", "Action", "Rationale", "Cost"],
        ["P0", "Repair the measurement", "Denser evaluation, a 3×3 reward confusion matrix, and imagined-versus-real reward rate", "≈ 2 h"],
        ["P1", "Make Freeway the primary game", "Dense rewards and genuine headroom; a random policy scores near zero", "≈ 6 h"],
        ["P2", "Horizon sweep, 3 seeds", "Horizons 4, 8, 16, 32, 50 with imagined return, real score, and open-loop error", "≈ 15 h"],
        ["P3", "Ablations", "Stochastic latent on/off, reward oversampling on/off, world-model steps 3k versus 8k", "≈ 9 h"],
        ["P4", "Write-up", "A workshop paper or thesis chapter built on the P2 result", "1–2 weeks"],
    ], widths=[2.0, 4.4, 7.4, 2.2], first_col_bold=True)
    caption("**Table 9.** Prioritised future work with realistic CPU estimates.")
    body(
        "The definition of done for the experimental side is narrow and concrete: three "
        "seeds per arm on a game with headroom, at least twenty evaluation episodes per "
        "checkpoint, and one figure that shows imagined return, real score, and open-loop "
        "error as a function of horizon on shared axes. That figure would be the core of a "
        "workshop submission. Everything else is supporting material."
    )


def references():
    h1("References", page_break=True)
    refs = [
        "Agarwal, R., Schwarzer, M., Castro, P. S., Courville, A., and Bellemare, M. G. "
        "Deep Reinforcement Learning at the Edge of the Statistical Precipice. *NeurIPS*, 2021.",
        "Ha, D. and Schmidhuber, J. Recurrent World Models Facilitate Policy Evolution. "
        "*NeurIPS*, 2018.",
        "Hafner, D., Pasukonis, J., Ba, J., and Lillicrap, T. Mastering Diverse Domains "
        "through World Models. arXiv:2301.04104, 2023.",
        "Janner, M., Fu, J., Zhang, M., and Levine, S. When to Trust Your Model: "
        "Model-Based Policy Optimization. *NeurIPS*, 2019.",
        "Kaiser, L., Babaeizadeh, M., Milos, P., Osinski, B., Campbell, R. H., Czechowski, "
        "K., Erhan, D., Finn, C., Kozakowski, P., Levine, S., Mohiuddin, A., Sepassi, R., "
        "Tucker, G., and Michalewski, H. Model-Based Reinforcement Learning for Atari. "
        "*ICLR*, 2020. arXiv:1903.00374.",
        "Lambert, N., Amos, B., Yadan, O., and Calandra, R. Objective Mismatch in "
        "Model-based Reinforcement Learning. *L4DC*, 2020.",
        "Schulman, J., Wolski, F., Dhariwal, P., Radford, A., and Klimov, O. Proximal "
        "Policy Optimization Algorithms. arXiv:1707.06347, 2017.",
    ]
    for i, r in enumerate(refs, 1):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Cm(0.9)
        pf.first_line_indent = Cm(-0.9)
        pf.space_after = Pt(6)
        pf.line_spacing = 1.2
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        rich(p, f"[{i}]  {r}", size=10)


def appendices():
    h1("Appendix A  Reproduction Commands", page_break=True)
    body(
        "The pipeline is designed to be run one phase at a time, reading the output before "
        "continuing. The commands below reproduce every artefact cited in this report except "
        "the reported training runs, which used `--budget 30000 --iterations 3`."
    )
    add_code(
        "python 01_check_setup.py --game Pong\n"
        "python 02_collect_data.py --game Pong --steps 10000\n"
        "python 03_train_world_model.py --game Pong --steps 3500 --unroll 4\n"
        "python 04_evaluate_world_model.py --game Pong      # -> Pong_wm_quality.png\n"
        "python 08_test_learned_env.py --game Pong          # gymnasium env checker\n"
        "\n"
        "# the comparison (repeat for seeds 1 and 2)\n"
        "python 05_train_simple.py --game Pong --preset standard --seed 0 \\\n"
        "       --budget 30000 --iterations 3\n"
        "python 06_train_baseline_ppo.py --game Pong --preset standard --seed 0 \\\n"
        "       --budget 30000\n"
        "python 07_compare_results.py --game Pong           # curves + comparison table"
    )
    body(
        "World-model training is the slow phase at roughly 0.3 seconds per gradient step on "
        "this CPU; imagination runs at about 1,500 steps per second across 64 parallel "
        "games. A GPU reduces world-model time by roughly ten times and changes nothing else "
        "about the experiment."
    )

    h1("Appendix B  Repository Map", page_break=True)
    add_table([
        ["Path", "Role"],
        ["config.py", "Games, image settings, and the three presets"],
        ["src/world_model.py", "Encoder–decoder world model, training loop, metrics"],
        ["src/learned_env.py", "Batched imagined environment and Gymnasium wrapper"],
        ["src/ppo.py", "Actor-critic network and PPO; shared by both arms"],
        ["src/data.py", "Episode buffer, oversampled sampling, start states"],
        ["src/atari_env.py", "ALE preprocessing: crop, greyscale, resize, frame stack"],
        ["01–04, 08", "Setup, collection, world-model training, and evaluation"],
        ["05_train_simple.py", "The SimPLe loop: world model, PPO in imagination, real data"],
        ["06_train_baseline_ppo.py", "Model-free baseline under the same budget"],
        ["07_compare_results.py", "Learning curves and the comparison table"],
        ["results/", "Logs, figures, and metric JSON — the source of every number here"],
    ], widths=[5.8, 10.2], first_col_bold=True)
    caption("**Table 10.** Repository layout.")

    h1("Appendix C  Deliverables Against the Proposal", page_break=True)
    add_table([
        ["Proposal deliverable", "Where it is delivered"],
        ["1. Working small-scale SimPLe implementation", "8 driver scripts and 6 modules in src/; the smoke preset runs end to end"],
        ["2. Trained model predicting frames and rewards", "models/Pong_worldmodel.pt; 712,388 parameters; metrics in Section 6.1"],
        ["3. PPO agent trained in the learned model", "05_train_simple.py → models/Pong_simple_policy_seed0.pt"],
        ["4. Comparison with model-free PPO", "06_train_baseline_ppo.py; both arms share src/ppo.py and its hyper-parameters"],
        ["5. Score and sample efficiency at equal interactions", "results/Pong_comparison_table.md; 30,000 steps per arm"],
        ["6. Graphs and analysis", "results/*.png and Sections 6–7 of this report"],
        ["7. Source code and final report", "This repository and this document"],
    ], widths=[7.0, 9.0], first_col_bold=True)
    caption("**Table 11.** The seven proposal deliverables and the artefacts that satisfy them.")


def main():
    setup_styles()
    setup_header_footer()

    cp = doc.core_properties
    cp.title = TITLE
    cp.subject = "CSE465 final project report"
    cp.author = f"{AUTHOR}; {COAUTHOR}"
    cp.comments = "Generated from the repository artefacts; every number is traceable to results/."

    title_page()
    abstract()
    contents()
    introduction()
    background()
    related()
    method()
    protocol()
    results()
    discussion()
    limitations()
    conclusion()
    references()
    appendices()

    if not os.path.exists(DIAGRAM):
        make_diagram(DIAGRAM)

    doc.save(OUT_DOCX)
    print("wrote", OUT_DOCX)


if __name__ == "__main__":
    if not os.path.exists(DIAGRAM):
        make_diagram(DIAGRAM)
    main()
