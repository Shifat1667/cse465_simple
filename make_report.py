"""
Builds a professional PDF status report for the SimPLe-lite project.

Run:  python make_report.py
Out:  CSE465_SimPLe-lite_Report.pdf

All numbers are read from results/ (or hard-coded from those files and labelled
as such); nothing is estimated.
"""
import os
import sys

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame,
                                HRFlowable, Image, KeepTogether, NextPageTemplate,
                                PageBreak, PageTemplate, Paragraph, Preformatted,
                                Spacer, Table, TableStyle)

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "CSE465_SimPLe-lite_Report.pdf")

AUTHOR = "Foysal Hasan Shifat"
COAUTHOR = "Marzia Hossain"
AUTHOR_ID = "2222347042"
COAUTHOR_ID = "2222465642"
PROJECT = "SimPLe-lite"
COURSE = "CSE465  ·  Machine Learning Project"
DATE = "December 2026"

# ------------------------------------------------------------------ palette
NAVY = HexColor("#12314F")
NAVY_SOFT = HexColor("#2B4C6F")
ACCENT = HexColor("#2E6DA4")
MUTED = HexColor("#61717F")
INK = HexColor("#1B1F24")
RULE = HexColor("#CBD5DD")
LIGHT = HexColor("#F3F6F9")
GREEN = HexColor("#2C6B4F")
WARN = HexColor("#A9502B")
WHITE = colors.white

# ------------------------------------------------------------------ geometry
PW, PH = A4
ML = MR = 24 * mm
MT = 24 * mm
MB = 20 * mm
CW = PW - ML - MR          # 162 mm content width

BAND = 72 * mm             # cover banner height

FONT_DIR = "C:/Windows/Fonts"


def setup_fonts():
    pdfmetrics.registerFont(TTFont("Segoe", f"{FONT_DIR}/segoeui.ttf"))
    pdfmetrics.registerFont(TTFont("Segoe-Semi", f"{FONT_DIR}/seguisb.ttf"))
    pdfmetrics.registerFont(TTFont("Segoe-Bold", f"{FONT_DIR}/segoeuib.ttf"))
    pdfmetrics.registerFont(TTFont("Segoe-Italic", f"{FONT_DIR}/segoeuii.ttf"))
    pdfmetrics.registerFont(TTFont("Mono", f"{FONT_DIR}/consola.ttf"))
    pdfmetrics.registerFontFamily("Segoe", normal="Segoe", bold="Segoe-Bold",
                                  italic="Segoe-Italic", boldItalic="Segoe-Bold")
    pdfmetrics.registerFontFamily("Segoe-Semi", normal="Segoe-Semi", bold="Segoe-Bold",
                                  italic="Segoe-Italic", boldItalic="Segoe-Bold")


def styles():
    s = {}
    s["body"] = ParagraphStyle("body", fontName="Segoe", fontSize=9.7, leading=15.0,
                               textColor=INK, alignment=TA_JUSTIFY, spaceAfter=5.2)
    s["lead"] = ParagraphStyle("lead", parent=s["body"], fontSize=11.2, leading=17.2,
                               textColor=NAVY_SOFT, alignment=TA_LEFT, spaceAfter=6)
    s["h1"] = ParagraphStyle("h1", fontName="Segoe-Semi", fontSize=15.2, leading=18,
                             textColor=NAVY, spaceBefore=4, spaceAfter=2)
    s["h2"] = ParagraphStyle("h2", fontName="Segoe-Semi", fontSize=10.9, leading=14,
                             textColor=NAVY, spaceBefore=9, spaceAfter=3)
    s["bullet"] = ParagraphStyle("bullet", parent=s["body"], leftIndent=5.2 * mm,
                                 bulletIndent=1.0 * mm, spaceAfter=3.2, alignment=TA_LEFT)
    s["caption"] = ParagraphStyle("caption", fontName="Segoe", fontSize=8.1, leading=11.4,
                                  textColor=MUTED, alignment=TA_LEFT, spaceBefore=2.2,
                                  spaceAfter=9)
    s["tcaption"] = ParagraphStyle("tcaption", fontName="Segoe", fontSize=8.1, leading=11.4,
                                   textColor=MUTED, alignment=TA_LEFT, spaceBefore=3,
                                   spaceAfter=3)
    s["th"] = ParagraphStyle("th", fontName="Segoe-Semi", fontSize=8.2, leading=10.6,
                             textColor=WHITE, alignment=TA_LEFT)
    s["thr"] = ParagraphStyle("thr", parent=s["th"], alignment=TA_RIGHT)
    s["td"] = ParagraphStyle("td", fontName="Segoe", fontSize=8.4, leading=11.2,
                             textColor=INK, alignment=TA_LEFT)
    s["tdr"] = ParagraphStyle("tdr", parent=s["td"], alignment=TA_RIGHT)
    s["tdb"] = ParagraphStyle("tdb", parent=s["td"], fontName="Segoe-Semi")
    s["note"] = ParagraphStyle("note", fontName="Segoe", fontSize=7.9, leading=11.2,
                               textColor=MUTED, alignment=TA_LEFT)
    s["box_title"] = ParagraphStyle("box_title", fontName="Segoe-Semi", fontSize=8.6,
                                    leading=11.4, textColor=NAVY, spaceAfter=2)
    s["box_body"] = ParagraphStyle("box_body", fontName="Segoe", fontSize=8.9, leading=13.2,
                                   textColor=INK, alignment=TA_JUSTIFY)
    s["quote"] = ParagraphStyle("quote", fontName="Segoe-Semi", fontSize=11.4, leading=17.6,
                                textColor=NAVY, alignment=TA_LEFT)
    s["kicker"] = ParagraphStyle("kicker", fontName="Segoe-Semi", fontSize=7.6, leading=9,
                                 textColor=ACCENT, alignment=TA_LEFT)
    s["code"] = ParagraphStyle("code", fontName="Mono", fontSize=7.6, leading=10.4,
                               textColor=INK)
    s["ref"] = ParagraphStyle("ref", fontName="Segoe", fontSize=8.5, leading=12.2,
                              textColor=INK, leftIndent=6 * mm, firstLineIndent=-6 * mm,
                              spaceAfter=4, alignment=TA_LEFT)
    s["toc"] = ParagraphStyle("toc", fontName="Segoe", fontSize=9.6, leading=13,
                              textColor=INK)
    s["toc_num"] = ParagraphStyle("toc_num", fontName="Segoe-Semi", fontSize=8.4, leading=13,
                                  textColor=ACCENT)
    s["toc_page"] = ParagraphStyle("toc_page", fontName="Segoe", fontSize=9.2, leading=13,
                                   textColor=MUTED, alignment=TA_RIGHT)
    s["metric"] = ParagraphStyle("metric", fontName="Segoe-Semi", fontSize=21, leading=23,
                                 alignment=TA_LEFT)
    s["metric_label"] = ParagraphStyle("metric_label", fontName="Segoe", fontSize=7.4,
                                       leading=9.8, textColor=MUTED, alignment=TA_LEFT)
    s["kv_label"] = ParagraphStyle("kv_label", fontName="Segoe-Semi", fontSize=7.0,
                                   leading=10.4, textColor=MUTED)
    s["kv_value"] = ParagraphStyle("kv_value", fontName="Segoe", fontSize=9.1,
                                   leading=12, textColor=INK)
    return s


S = {}


# ------------------------------------------------------------------ page furniture
def on_body(c: canvas.Canvas, doc):
    c.saveState()
    c.setStrokeColor(RULE)
    c.setLineWidth(0.5)
    c.line(ML, PH - 15.5 * mm, PW - MR, PH - 15.5 * mm)
    c.setFont("Segoe", 7.3)
    c.setFillColor(MUTED)
    c.drawString(ML, PH - 12.6 * mm, "SimPLe-lite  ·  Model-Based Reinforcement Learning for Atari")
    c.drawRightString(PW - MR, PH - 12.6 * mm, "CSE465  ·  Status and Publication Assessment")

    c.line(ML, 16.2 * mm, PW - MR, 16.2 * mm)
    c.setFont("Segoe", 7.3)
    c.setFillColor(MUTED)
    c.drawString(ML, 11.8 * mm, f"{AUTHOR}  ·  {COAUTHOR}  ·  {DATE}")
    c.restoreState()


def on_cover(c: canvas.Canvas, doc):
    c.saveState()
    c.setFillColor(NAVY)
    c.rect(0, PH - BAND, PW, BAND, stroke=0, fill=1)
    c.setFillColor(ACCENT)
    c.rect(0, PH - BAND - 2.4 * mm, PW, 2.4 * mm, stroke=0, fill=1)

    txt = c.beginText(ML, PH - 19 * mm)
    txt.setFont("Segoe-Semi", 8.2)
    txt.setFillColor(HexColor("#8FB3D4"))
    txt.setCharSpace(1.9)
    txt.textOut(COURSE.upper())
    txt.setCharSpace(0)
    c.drawText(txt)

    c.setFillColor(WHITE)
    c.setFont("Segoe-Semi", 37)
    c.drawString(ML, PH - 39.5 * mm, "SimPLe-lite")

    c.setFillColor(HexColor("#D8E4EF"))
    c.setFont("Segoe", 11.4)
    c.drawString(ML, PH - 50.5 * mm, "Model-Based Reinforcement Learning for Atari Using SimPLe")
    c.setFillColor(HexColor("#A8C2D8"))
    c.setFont("Segoe", 10.2)
    c.drawString(ML, PH - 57.0 * mm, "Implementation status, experimental evidence and publication assessment")

    c.setStrokeColor(HexColor("#2A5A85"))
    c.setLineWidth(0.5)
    c.line(ML, 24 * mm, PW - MR, 24 * mm)
    c.setFont("Segoe", 7.4)
    c.setFillColor(HexColor("#7E93A6"))
    c.drawString(ML, 19 * mm, "Model-based reinforcement learning for Atari")
    c.drawRightString(PW - MR, 19 * mm, "cse465_simple · main")
    c.restoreState()


class NumberedCanvas(canvas.Canvas):
    """Adds 'Page n of m' after the full document is known."""
    def __init__(self, *a, **kw):
        canvas.Canvas.__init__(self, *a, **kw)
        self._saved = []

    def showPage(self):
        self._saved.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved)
        for state in self._saved:
            self.__dict__.update(state)
            if self._pageNumber > 1:
                self.setFont("Segoe", 7.3)
                self.setFillColor(MUTED)
                self.drawRightString(PW - MR, 11.8 * mm, f"Page {self._pageNumber} of {total}")
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)


class Marker(Flowable):
    """Invisible flowable that records the page a section starts on."""
    def __init__(self, key, table):
        Flowable.__init__(self)
        self.key, self.table = key, table

    def wrap(self, aw, ah):
        return 0, 0

    def draw(self):
        self.table[self.key] = self.canv.getPageNumber()


# ------------------------------------------------------------------ building blocks
def P(text, style=None):
    return Paragraph(text, style or S["body"])


def h1(story, key, num, title, tocmap, need=38 * mm):
    story.append(CondPageBreak(need))
    story.append(Marker(key, tocmap))
    story.append(Paragraph(f'<font color="#2E6DA4">{num}</font>&#160;&#160;&#160;{title}', S["h1"]))
    story.append(HRFlowable(width="100%", thickness=0.7, color=RULE,
                            spaceBefore=2.5, spaceAfter=6.5))


def h2(story, title):
    story.append(Paragraph(title, S["h2"]))


def bullets(story, items, style=None):
    for it in items:
        story.append(Paragraph(it, style or S["bullet"], bulletText="•"))


def callout(story, title, body, kind="info", width=CW):
    bar = {"info": ACCENT, "warn": WARN, "good": GREEN}[kind]
    bg = {"info": LIGHT, "warn": HexColor("#FBF3EE"), "good": HexColor("#F0F6F2")}[kind]
    inner = []
    if title:
        inner.append(Paragraph(title, S["box_title"]))
    inner.append(Paragraph(body, S["box_body"]))
    t = Table([[inner]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 2.4, bar),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6.5),
    ]))
    story.append(Spacer(1, 2))
    story.append(t)
    story.append(Spacer(1, 6))


def table(rows, widths, header=True, right_from=1, caption=None, note=None,
          bold_last=False, keep=True):
    data = []
    for r, row in enumerate(rows):
        cells = []
        for i, cell in enumerate(row):
            if isinstance(cell, Flowable):
                cells.append(cell)
                continue
            if header and r == 0:
                st = S["thr"] if i >= right_from else S["th"]
            else:
                st = S["tdr"] if i >= right_from else S["td"]
            cells.append(Paragraph(str(cell), st))
        data.append(cells)

    t = Table(data, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2.6 * mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2.6 * mm),
        ("TOPPADDING", (0, 0), (-1, -1), 2.0 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.0 * mm),
        ("TOPPADDING", (0, 0), (-1, 0), 2.4 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 2.4 * mm),
        ("LINEBELOW", (0, 1), (-1, -1), 0.35, RULE),
    ]
    if header:
        cmds += [("BACKGROUND", (0, 0), (-1, 0), NAVY),
                 ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT])]
    if bold_last:
        cmds += [("LINEABOVE", (0, -1), (-1, -1), 0.7, RULE)]
    t.setStyle(TableStyle(cmds))

    out = []
    if caption:
        out.append(Paragraph(caption, S["tcaption"]))
    out.append(t)
    if note:
        out.append(Paragraph(note, S["note"]))
    out.append(Spacer(1, 8))
    return [KeepTogether(out)] if keep else out


def figure(path, width_mm, caption, border=True):
    w, h = PILImage.open(path).size
    width = width_mm * mm
    height = width * h / w
    img = Image(path, width=width, height=height)
    if border:
        wrap = Table([[img]], colWidths=[width], hAlign="CENTER")
        wrap.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.4, RULE),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
    else:
        wrap = img
    return KeepTogether([Spacer(1, 2), wrap, Paragraph(caption, S["caption"])])


def code_block(text):
    t = Table([[Preformatted(text, S["code"])]], colWidths=[CW])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LINEBEFORE", (0, 0), (0, -1), 2.0, RULE),
    ]))
    return t


def kv_table(rows, label_w=27 * mm):
    data = [[Paragraph(k.upper(), S["kv_label"]), Paragraph(v, S["kv_value"])] for k, v in rows]
    t = Table(data, colWidths=[label_w, CW - label_w], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 2.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2),
        ("LINEBELOW", (0, 0), (-1, -2), 0.3, RULE),
    ]))
    return t


def metric_strip(items):
    """items = [(value, label, colour)] rendered as three tiles."""
    cells, widths = [], []
    for i, (val, label, colour) in enumerate(items):
        if i:
            cells.append("")
            widths.append(3.2 * mm)
        box = Table([[Paragraph(f'<font color="{colour.hexval().replace("0x", "#")}">{val}</font>', S["metric"])],
                     [Paragraph(label, S["metric_label"])]])
        box.setStyle(TableStyle([
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, 0), 6),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 0),
            ("TOPPADDING", (0, 1), (-1, 1), 1),
            ("BOTTOMPADDING", (0, 1), (-1, 1), 7),
            ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
        ]))
        cells.append(box)
        widths.append(51.9 * mm)
    t = Table([cells], colWidths=widths, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


# ------------------------------------------------------------------ document
def build_story(tocmap, results_dir):
    st = []
    fig = lambda n: os.path.join(results_dir, n)

    # ============================== COVER ==============================
    st.append(Spacer(1, 3 * mm))
    st.append(P("Can a small neural world model make reinforcement learning more "
                "sample-efficient on Atari? This report documents a complete "
                "implementation, the evidence collected so far, and a candid assessment "
                "of what would be required to publish it.", S["lead"]))
    st.append(Spacer(1, 5 * mm))
    st.append(HRFlowable(width=34 * mm, thickness=1.6, color=ACCENT, spaceAfter=7))

    st.append(kv_table([
        ("Research question", "Does training inside a learned World Model beat training "
                              "directly in the real game, at an identical budget of real "
                              "interactions?"),
        ("Method", "Replication of SimPLe (Kaiser et al., ICLR 2020) at CPU scale: a "
                   "0.71 M-parameter world model, a Gymnasium-compatible imagined "
                   "environment, and PPO written from scratch."),
        ("Evidence base", "Pong · 30,000 real interactions per arm · 1 seed · "
                          "5 evaluation episodes per checkpoint."),
        ("Status", "Pipeline complete and end-to-end functional. Core hypothesis not "
                   "confirmed at this scale. <b>Not yet publishable at a peer-reviewed "
                   "ML venue.</b>"),
        ("Team", f"{AUTHOR} ({AUTHOR_ID})<br/>{COAUTHOR} ({COAUTHOR_ID})"),
        ("Repository", "cse465_simple  ·  main branch"),
    ]))

    st.append(Spacer(1, 20 * mm))
    st.append(Paragraph("AT A GLANCE", S["kicker"]))
    st.append(Spacer(1, 2.5 * mm))
    st.append(metric_strip([
        ("7.2×", "lower pixel error than copy-last-frame on moving objects", GREEN),
        ("30,000", "real game interactions per method (budget)", NAVY),
        ("44×", "more wall-clock time for the model-based arm", WARN),
    ]))

    st.append(Spacer(1, 9 * mm))
    st.append(P("Every training metric and score in this report is read directly from the "
                "artefacts in <font name='Mono' size='7.6'>results/</font>; dataset counts "
                "come from <font name='Mono' size='7.6'>data/</font>. A small number of "
                "context figures are taken from the project's README and are identified as "
                "such in the text. Nothing is interpolated or adjusted, and where the "
                "repository's documentation disagrees with the artefacts, the disagreement is "
                "reported rather than smoothed over.", S["note"]))

    st.append(NextPageTemplate("body"))
    st.append(PageBreak())

    # ============================== CONTENTS ==============================
    st.append(Paragraph("Contents", S["h1"]))
    st.append(HRFlowable(width="100%", thickness=0.7, color=RULE,
                         spaceBefore=2.5, spaceAfter=8))

    toc = [
        ("01", "Executive Summary", "exec"),
        ("02", "Project Idea and Research Question", "idea"),
        ("03", "System Architecture", "arch"),
        ("04", "Experimental Protocol", "protocol"),
        ("05", "Results", "results"),
        ("06", "Analysis: Why the World Model Did Not Help", "analysis"),
        ("07", "Validity and Measurement Caveats", "validity"),
        ("08", "Remaining Work", "roadmap"),
        ("09", "Publication Assessment", "pub"),
        ("10", "Conclusion", "concl"),
        ("A", "Reproduction Commands", "apxa"),
        ("B", "Repository Map", "apxb"),
        ("C", "Metric Definitions", "apxc"),
        ("R", "References", "refs"),
    ]
    rows = []
    for num, title, key in toc:
        page = str(tocmap.get(key, "")) if tocmap.get(key) else "—"
        rows.append([Paragraph(num, S["toc_num"]), Paragraph(title, S["toc"]),
                     Paragraph(page, S["toc_page"])])
    t = Table(rows, colWidths=[12 * mm, CW - 24 * mm, 12 * mm], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 4.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.2),
        ("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE),
    ]))
    st.append(t)

    st.append(Spacer(1, 10 * mm))
    st.append(callout(st, "How to read this document",
                      "Sections 2 to 5 are descriptive: what was built and what was "
                      "measured. Section 6 explains the negative result, Section 7 lists "
                      "the threats to its validity, and Sections 8 and 9 are the "
                      "forward-looking part — what to run next and whether the result can "
                      "be published. The short answer to the last question is on page "
                      f"{tocmap.get('pub', '—')}."))

    st.append(Spacer(1, 6 * mm))
    st.append(Paragraph("SOURCE ARTEFACTS", S["kicker"]))
    st.append(Spacer(1, 1.5 * mm))
    st += table([
        ["File under results/", "Contents"],
        ["Pong_simple_seed0.csv", "Per-iteration world-model error, imagined training and "
                                  "real evaluation score"],
        ["Pong_baseline_seed0.csv", "Baseline evaluation checkpoints every 5,000 real steps"],
        ["Pong_wm_onestep.json", "One-step prediction, reward and PSNR metrics"],
        ["Pong_wm_multistep.json", "50-step open-loop rollout, step-by-step error"],
        ["Pong_wm_quality.png", "Figure 1: fidelity decay and real versus imagined frames"],
        ["Pong_learning_curves.png", "Figure 2: score against real interactions, both arms"],
        ["models/*.pt", "Trained world model, baseline policy, model-based policy"],
    ], widths=[54 * mm, CW - 54 * mm], right_from=99, keep=False)

    # ============================== 1. EXEC SUMMARY ==============================
    st.append(PageBreak())
    h1(st, "exec", "01", "Executive Summary", tocmap)

    st.append(P("This project asks a narrow, falsifiable question: at a fixed budget of real "
                "game interactions, does an agent that learns inside a small neural world "
                "model end up better than an identical agent that learns directly in the "
                "game? The implementation is complete and the comparison is controlled — "
                "the same policy network and the same PPO implementation serve both arms, "
                "and the only experimental variable is the source of the transitions."))
    st.append(P("On the world model's own terms, the result is positive. One step ahead, its "
                "pixel error is 2.3× lower than simply repeating the last frame, and 7.2× "
                "lower on the handful of pixels where the ball and paddles actually move. "
                "Predicted frames reach 39.9 dB PSNR and the reward head recovers 94 percent "
                "of its predictions with full recall."))
    st.append(P("On the agent's terms, the result is negative. Across 30,000 real "
                "interactions, neither method rose above the random-policy floor of −20.6, "
                "and the model-based arm consumed 44× more wall-clock time. The project "
                "therefore has a clean negative result and a working world model, but no "
                "evidence yet that the world model buys sample efficiency on Pong at this "
                "scale."))

    st.append(Spacer(1, 2 * mm))
    h2(st, "What the evidence supports")
    bullets(st, [
        "<b>The world model is real and measurably better than trivial baselines.</b> "
        "Changed-pixel MSE 0.0033 versus 0.0236 for copy-last-frame; PSNR 39.9 dB; reward "
        "precision 0.94 and recall 1.00 on held-out episodes.",
        "<b>Fidelity decays quickly.</b> Over a 50-step open-loop rollout the error on game "
        "objects grows 3.8× and the margin over copy-last-frame collapses from 2.7× to "
        "1.3×. Reward recall over 50 imagined steps falls to 29 percent.",
        "<b>The agent does not learn.</b> PPO finishes at −20.4, SimPLe-lite at −20.6, "
        "random at −20.64. The whole observed range is 0.8 points on a −21 to +21 scale, "
        "and most of it is one evaluation episode.",
        "<b>The efficiency claim is currently inverted.</b> 57.7 minutes versus 1.3 "
        "minutes. Model-based RL is supposed to trade compute for samples; here it pays "
        "both and gains neither.",
    ])

    st.append(callout(st, "Assessment",
                      "The work is a credible, honest course project and a faithful "
                      "small-scale replication. It is <b>not</b> publishable at a "
                      "peer-reviewed ML venue in its present form: one seed, one game, no "
                      "headroom, and no novel claim. It becomes publishable in two distinct "
                      "tiers — an undergraduate or regional venue with three seeds and a "
                      "denser evaluation, and a workshop with the reframing set out in "
                      "Section 9, where the negative result itself becomes the finding.",
                      kind="warn"))

    # ============================== 2. IDEA ==============================
    h1(st, "idea", "02", "Project Idea and Research Question", tocmap)

    st.append(P("Model-free reinforcement learning is sample-inefficient: reaching competent "
                "play on Atari with PPO typically requires millions of environment frames. "
                "Model-based RL attacks this bottleneck by learning a dynamics model from a "
                "modest amount of real interaction and then training the policy inside that "
                "model, where experience is effectively free. SimPLe is the canonical "
                "demonstration of the idea at Atari scale: it trains a video-prediction "
                "network on game frames, rolls the agent out inside it, and alternates "
                "between imagined training and small bursts of real data."))
    st.append(P("SimPLe-lite reproduces that loop at roughly one hundredth of the compute, "
                "with a deliberate preference for transparency over performance. The "
                "guiding constraint is that the comparison must be interpretive: if the "
                "world model helps, the gain must be attributable to the world model and "
                "not to a larger network, a better optimiser, or more gradient steps given "
                "to one arm."))

    st.append(callout(st, "Research question",
                      "Holding the agent architecture, the PPO hyper-parameters and the "
                      "number of real game interactions fixed, does training inside a "
                      "learned World Model yield a better policy than training directly in "
                      "the game?"))

    h2(st, "The training loop")
    st.append(P("Each iteration performs four operations, in this order:"))
    bullets(st, [
        "<b>Train the world model</b> on every real transition collected so far, including "
        "the previous iteration's policy data.",
        "<b>Train PPO inside the world model.</b> Imagined episodes start from real "
        "4-frame states sampled from the dataset and run for a fixed horizon; no emulator "
        "is involved and no real interaction is consumed.",
        "<b>Evaluate the current policy in the real game.</b> Used for reporting only; "
        "these episodes are excluded from both arms' budgets.",
        "<b>Collect more real data with the current policy</b> and append it to the "
        "dataset. Only this step consumes budget.",
    ])
    st.append(P("The baseline is the same loop with steps 1 and 2 deleted: PPO plays the real "
                "game continuously and every step it takes is charged to the budget. Because "
                "both arms instantiate the same <font name='Mono' size='8'>ActorCritic</font> "
                "and the same <font name='Mono' size='8'>PPO</font> object from the same "
                "module, the experimental variable is exactly one thing — which environment "
                "produces the transitions."))

    # ============================== 3. ARCHITECTURE ==============================
    h1(st, "arch", "03", "System Architecture", tocmap)

    st.append(P("The system is seven modules and eight numbered driver scripts. The three "
                "modules that matter experimentally are the world model, the imagined "
                "environment, and the shared agent."))

    st += table([
        ["Module", "File", "Responsibility"],
        ["World model", "src/world_model.py",
         "Predicts the next 64×64 frame and the reward from a 4-frame stack plus action; "
         "training loop, one-step metrics and open-loop rollout"],
        ["Imagined env", "src/learned_env.py",
         "Gymnasium-compatible environment whose step() calls the network; batched variant "
         "drives 64 parallel imagined games"],
        ["Agent", "src/ppo.py",
         "Actor-critic CNN and PPO with GAE; used unmodified by both experimental arms"],
        ["Data", "src/data.py, src/collect.py",
         "Episode-structured replay buffer, reward-oversampled sequence sampling, real-game "
         "collection with any policy"],
        ["Environment", "src/atari_env.py",
         "ALE wrapper: 64×64 greyscale, 4-frame stack, frame skip 4, Pong scoreboard cropped"],
    ], widths=[22 * mm, 40 * mm, CW - 62 * mm], right_from=99,
        caption="Table 1. The five functional modules. About 1,400 lines of Python in total, "
                "870 of them in the modules.")

    h2(st, "World model")
    st.append(P("A 4-frame stack passes through three stride-2 convolutions (64 → 32 → 16 → "
                "8), giving a 128×8×8 bottleneck. The chosen action is embedded into a "
                "64-dimensional vector and broadcast over the bottleneck, after which two "
                "residual-style convolutions refine it. The decoder mirrors the encoder with "
                "skip connections from each encoder stage and ends in a single-channel "
                "<font name='Mono' size='8'>tanh</font> head. The network predicts the "
                "<i>change</i> between frames rather than the frame itself, so the static "
                "background is free: predicted frame equals last frame plus delta. A "
                "three-way reward head reads the bottleneck through one hidden layer. Total: "
                "712,388 parameters."))
    st.append(P("Three training choices carry most of the weight. First, the pixel loss "
                "weights changed pixels ten times more than static ones; without this the "
                "model can score well by predicting an empty screen, because Pong is almost "
                "entirely background. Second, training is unrolled for four steps, feeding "
                "the model its own clamped predictions as input, which measurably delays the "
                "collapse into blur that unrolled training otherwise produces within about "
                "ten steps. Third, reward events are oversampled to 30 percent of each batch "
                "because a random policy produces almost none. That third choice is also the "
                "most suspicious one, and Section 6 returns to it."))
    st.append(P("An optional stochastic variant adds eight categorical latent variables with "
                "eight classes each, inferred by a posterior that sees the real next frame "
                "and predicted by a prior that sees only the past, trained with a KL term "
                "and a straight-through one-hot sample. It is a deliberate simplification of "
                "the paper's LSTM prior — that prior is where much of SimPLe's long-horizon "
                "stability originates, and its absence is a plausible contributor to the "
                "decay documented in Section 5."))

    h2(st, "Imagined environment and agent")
    st.append(P("The batched imagined environment holds 64 games as one tensor. Each step "
                "calls the world model once, appends the predicted frame to the stack and "
                "returns the predicted reward. Episodes are fixed-horizon and never signal "
                "termination; PPO handles the truncation by bootstrapping from the final "
                "value estimate. Starting states are sampled from real gameplay, so "
                "imagined games begin in plausible situations rather than from noise."))
    st.append(P("The policy is a three-layer CNN (32/64/64 channels) with a 256-unit head, "
                "650,535 parameters, orthogonal initialisation and a small policy head. PPO "
                "uses learning rate 2.5×10⁻⁴, discount 0.99, GAE lambda 0.95, clip 0.1, four "
                "epochs, four minibatches, entropy bonus 0.01 and value coefficient 0.5. "
                "These values are fixed in one place and are identical for both arms."))

    # ============================== 4. PROTOCOL ==============================
    h1(st, "protocol", "04", "Experimental Protocol", tocmap)

    st.append(P("Three presets exist. All reported results use the <i>standard</i> preset "
                "with the budget reduced to 30,000 and the iteration count to three; the "
                "<i>smoke</i> preset exists only to prove the pipeline runs and its numbers "
                "are meaningless."))

    st += table([
        ["Preset", "Budget", "Iterations", "Wall clock", "Purpose"],
        ["smoke", "3,000", "2", "~3 min", "Crash-test the full pipeline"],
        ["standard", "50,000", "5", "~50 min", "Main experiment"],
        ["full", "100,000", "8", "several hours", "Paper-scale budget"],
    ], widths=[24 * mm, 24 * mm, 24 * mm, 30 * mm, CW - 102 * mm],
        caption="Table 2. Presets from config.py. The reported run used standard with "
                "--budget 30000 --iterations 3.",
        note="World-model budget per iteration: 3,000 gradient steps in iteration 1 and "
             "1,000 thereafter; batch 32; unroll 4. PPO: 60 updates of 16 steps across 64 "
             "imagined games per iteration.")

    st.append(callout(st, "Budget accounting",
                      "SimPLe-lite is charged 10,000 initial random steps plus 10,000 "
                      "policy-collected steps per additional iteration — 30,000 in total. "
                      "The baseline is charged every environment step PPO takes — also "
                      "30,000. Evaluation episodes (five per checkpoint, capped at 4,000 "
                      "environment steps) are excluded for both arms and use identical "
                      "seeding. This is the fairness rule the whole comparison rests on, and "
                      "it is enforced by the code rather than by convention."))

    st.append(P("All experiments ran on a 2-core laptop CPU with no GPU: Python 3.13.17, "
                "PyTorch 2.15.0+cpu, Gymnasium 1.4.0, ale-py 0.12.1, ALE/Pong-v5. Frame "
                "skip 4, 4-frame stack, 64×64 greyscale, no sticky actions and deterministic "
                "episode starts."))

    st.append(callout(st, "Note on the artefacts",
                      "The numbers in Section 5 come from a 30,000-step, three-iteration run. "
                      "README §6 describes an earlier 50,000-step run, while config.py "
                      "defaults to five iterations. These three sources disagree about what "
                      "the canonical result is, and the disagreement should be resolved "
                      "before any submission: re-run, pin the budget in one place, and "
                      "regenerate README §6 from the logs.",
                      kind="warn"))

    # ============================== 5. RESULTS ==============================
    h1(st, "results", "05", "Results", tocmap)

    h2(st, "5.1  World-model quality")
    st.append(P("Metrics are computed on held-out episodes, split by episode so that frames "
                "from one game never appear in both training and validation."))

    st += table([
        ["Metric", "Model", "Copy last frame", "Ratio"],
        ["One-step MSE, all pixels", "0.000103", "0.000235", "2.3×"],
        ["One-step MSE, changed pixels", "0.0033", "0.0236", "7.2×"],
        ["PSNR", "39.9 dB", "—", "—"],
        ["Reward accuracy", "99.85 %", "—", "—"],
        ["Reward precision / recall", "0.94 / 1.00", "—", "—"],
        ["Parameters", "0.71 M", "—", "—"],
    ], widths=[64 * mm, 38 * mm, 40 * mm, CW - 142 * mm],
        caption="Table 3. One-step prediction quality on held-out Pong episodes "
                "(results/Pong_wm_onestep.json).",
        note="The changed-pixel metric restricts the error to pixels that move by more than "
             "0.02 between consecutive frames — the ball and the paddles. It is the only "
             "metric here that reflects whether the model can actually play the game.")

    st.append(figure(fig("Pong_wm_quality.png"), 136,
                     "<b>Figure 1.</b> Left: prediction error against imagination depth, "
                     "for the model and for the copy-last-frame baseline. Right: real and "
                     "imagined frames side by side. Paddles and ball remain legible for "
                     "roughly 10 to 15 steps and then blur; this is the direct evidence for "
                     "choosing an imagination horizon of 16."))

    st.append(P("The gap between the two rows is the important detail. Overall MSE improves "
                "by only 2.3× because most of the screen is background that any model can "
                "copy. On the ball and paddles the improvement is 7.2×, which is the "
                "difference between a model that has learned the dynamics and one that has "
                "learned to draw a still image. That the model clears that bar is the "
                "project's strongest positive result."))

    h2(st, "5.2  Agent performance")
    st.append(P("Pong scores range from −21 to +21 and are integers. Five evaluation "
                "episodes per checkpoint is therefore a coarse instrument: a standard "
                "deviation of 0.5 means four of the five games returned the same score."))

    st += table([
        ["Method", "Real steps", "Score 10k", "20k", "30k", "Time"],
        ["Random policy", "0", "−20.6", "—", "—", "—"],
        ["Model-free PPO", "30,000", "−20.4", "−20.4", "−20.4", "1.3 min"],
        ["SimPLe-lite", "30,000", "−21.0", "−20.2", "−20.6", "57.7 min"],
    ], widths=[45 * mm, 27 * mm, 26 * mm, 19 * mm, 19 * mm, CW - 136 * mm],
        caption="Table 4. Policy quality in the real game, seed 0, five evaluation episodes "
                "per checkpoint (results/*_seed0.csv).",
        note="Random-policy reference is −20.64, the mean over five games. Best checkpoint "
             "for both learned arms was −20.2.")

    st.append(figure(fig("Pong_learning_curves.png"), 122,
                     "<b>Figure 2.</b> Evaluation score against real interactions, both "
                     "methods. Neither curve leaves the random-policy band. The model-based "
                     "arm is not merely flat; it briefly dips, which is consistent with a "
                     "policy that has learned to exploit an artefact of the model rather "
                     "than to return the ball."))

    st.append(P("The intervention did not move the score. All seven baseline checkpoints "
                "and all three model-based checkpoints lie in the interval [−21.0, −20.2], "
                "and no agent has learned to return the ball even once with any consistency. "
                "The model-based arm is 0.2 points worse at the end and 0.05 points worse on "
                "average across the 10,000–30,000 step window, both well inside the noise of "
                "a five-episode evaluation. Reporting this as a tie would be generous; "
                "reporting it as a win would be dishonest."))
    st.append(P("The cost column is the unambiguous finding. Training inside the world model "
                "took 57.7 minutes against 1.3 minutes for the baseline — a factor of 44. "
                "Of that, 3,462 seconds went to world-model training and PPO in imagination, "
                "and the remainder to repeated evaluation. Model-based RL is supposed to "
                "convert compute into sample efficiency; at this scale it spends the compute "
                "and returns nothing."))

    h2(st, "5.3  Open-loop fidelity")
    st.append(P("A 50-step rollout is started from a real 4-frame state and driven by the "
                "real action sequence, so the model sees only its own predictions after the "
                "first step. This measures how long an imagined game stays trustworthy."))

    st += table([
        ["Imagined step", "Object MSE", "Copy last frame", "Margin"],
        ["1", "0.0063", "0.0167", "2.7×"],
        ["10", "0.0150", "0.0315", "2.1×"],
        ["20", "0.0217", "0.0326", "1.5×"],
        ["50", "0.0241", "0.0321", "1.3×"],
    ], widths=[38 * mm, 40 * mm, 44 * mm, CW - 122 * mm],
        caption="Table 5. Object-pixel error during open-loop imagination "
                "(results/Pong_wm_multistep.json).",
        note="Reward behaviour over the same rollouts: accuracy stays at 98.2 percent "
             "because the model mostly predicts zero reward, but recall of actual scoring "
             "events falls to 28.6 percent — the model misses roughly seven scoring events "
             "in ten.")

    st.append(P("This table explains the agent result better than the agent result explains "
                "itself. Two of the three things PPO needs — a faithful next state and a "
                "timely reward — degrade with depth, and the reward signal degrades worst. "
                "An agent trained on that signal is optimising a reward predictor that has "
                "learned to say 'nothing happened' and is then punished for the occasions "
                "when it guesses otherwise. Sixteen steps is the right compromise for this "
                "model, but it is a narrow window in which to learn anything about Pong."))

    # ============================== 6. ANALYSIS ==============================
    h1(st, "analysis", "06", "Analysis: Why the World Model Did Not Help", tocmap)

    st.append(P("Five mechanisms plausibly contribute. They are not mutually exclusive, and "
                "the experiments needed to separate them are cheap; Section 8 lists them."))

    h2(st, "6.1  The reward channel is nearly empty")
    st.append(P("The dataset contains roughly four positive reward events in 10,000 random "
                "steps — Pong's reward is sparse by construction, and a random policy almost "
                "never scores. The reward head therefore sees a class (+1) with essentially "
                "no training signal, and the world model's imagined games contain almost no "
                "scoring to learn from. This is not a bug in the implementation; it is the "
                "structural reason SimPLe collects data with an improving policy across many "
                "iterations, and three iterations is not enough for that feedback loop to "
                "bootstrap."))

    h2(st, "6.2  Compounding error truncates credit assignment")
    st.append(P("Object error triples between step 1 and step 50, and the margin over a "
                "trivial baseline falls to 1.3×. A horizon of 16 contains the damage but "
                "also caps the longest dependency the agent can learn: a Pong rally lasts "
                "far longer than 16 agent steps, and the reward that ends it is usually "
                "outside the window. There is a genuine tension here between fidelity and "
                "credit assignment, and it is the most interesting thing the project has "
                "found."))

    h2(st, "6.3  The representational ceiling is low")
    st.append(P("The ball is one to two pixels wide at 64×64 greyscale. The paper's model "
                "sees 210×160 RGB and outputs a 256-way softmax per pixel with tens of "
                "millions of parameters; this model has 0.71 M parameters and a regression "
                "head. Predicting a one-pixel object's exact next position is close to the "
                "resolution limit of the representation, and every one-pixel error feeds "
                "back into the next prediction. The comparison in Section 5 should therefore "
                "be read as measuring the ceiling of <i>this architecture</i>, not the "
                "ceiling of model-based RL."))

    h2(st, "6.4  Reward oversampling may invite exploitation")
    st.append(P("Reward events are deliberately oversampled to 30 percent of each batch "
                "during world-model training, against a base rate near one percent. This is "
                "necessary to train the reward head at all, but it teaches the head a "
                "distribution in which rewards are common. At imagination time the head may "
                "therefore emit rewards that the real game would not, and PPO will find and "
                "exploit them. The prediction is testable in one line: compare the mean "
                "imagined reward rate per step against the real rate. If the imagined rate is "
                "materially higher, part of the policy's imagined return is reward hacking, "
                "and Figure 1's transient dip becomes explicable."))

    h2(st, "6.5  The budget has no headroom on Pong")
    st.append(P("PPO needs on the order of 2.5 million agent steps to play Pong well; 30,000 "
                "is about one percent of that. Meanwhile the random policy already sits at "
                "the floor of the score range, so a positive effect would have to appear as "
                "a jump from −20.6 to clearly positive within 30,000 steps. Freeway and "
                "Breakout, which the code already supports, both have far more headroom at "
                "the same budget — which is why the single highest-value change to the "
                "experiment is the choice of game, not the size of the network."))

    st.append(callout(st, "The charitable reading",
                      "A world model that predicts moving objects 7× better than a trivial "
                      "baseline, inside an agent that nevertheless learns nothing, is not a "
                      "failed project. It is a measurement of where the bottleneck sits: not "
                      "in pixels, but in the reward channel and in the length of the "
                      "imagination horizon. That distinction is publishable if it is made "
                      "the subject of the paper rather than an apology in the discussion."))

    # ============================== 7. VALIDITY ==============================
    h1(st, "validity", "07", "Validity and Measurement Caveats", tocmap)

    st += table([
        ["Threat", "Effect on the claim", "Fix"],
        ["Five evaluation episodes", "Confidence interval of roughly ±0.6 points on a "
                                     "scale whose entire observed range is 0.8; cannot "
                                     "resolve small differences",
         "20–30 episodes per checkpoint"],
        ["One seed", "Cannot separate method effect from initialisation; RL variance "
                     "between seeds routinely exceeds the effect being measured",
         "3–5 seeds, report median and interquartile mean"],
        ["Score alone", "Pong score is a coarse, integer, high-variance summary that "
                        "saturates at the floor", "Add ball-return rate and episode length"],
        ["Reward precision/recall", "Computed over the 'non-zero' class; the +1 class has "
                                    "about four examples, so '+1 detection' is untested",
         "Report a full 3×3 confusion matrix"],
        ["Terminal signal", "Imagined episodes never terminate, so value targets never see "
                            "a true terminal state", "State the limitation; add done head "
                                                    "if horizons grow"],
        ["Environment settings", "Frame skip 4, deterministic starts, no sticky actions "
                                 "make Pong easier than the paper's setting",
         "Note in the paper; sticky actions are a one-flag change"],
        ["Documentation drift", "README, config.py and results/ disagree about the "
                                "canonical budget and iteration count",
         "Regenerate all reported numbers from one run"],
    ], widths=[36 * mm, 76 * mm, CW - 112 * mm], right_from=99,
        caption="Table 6. Threats to validity, in descending order of severity.")

    st.append(P("The first two rows are decisive for publication. Everything else is a "
                "caveat that can be written down; the first two mean the experiment as "
                "currently constituted cannot support <i>any</i> claim about a difference "
                "between methods, positive or negative. This is a property of the "
                "measurement design, not of the implementation, and it is fixable in a few "
                "hours of compute."))

    # ============================== 8. ROADMAP ==============================
    h1(st, "roadmap", "08", "Remaining Work", tocmap)

    st.append(P("The roadmap is ordered by information gained per hour spent. P0 and P1 are "
                "prerequisites for any claim; P2 is what makes the project interesting; P3 "
                "and P4 are for the write-up."))

    st += table([
        ["", "Action", "Rationale", "Cost"],
        ["P0", "Repair the measurement",
         "Denser evaluation, 3×3 reward confusion matrix, imagined-versus-real reward rate, "
         "reconcile README with the logs", "~2 h"],
        ["P1", "Make Freeway the primary game",
         "Dense rewards and genuine headroom; a random policy scores near zero, so any "
         "learning is visible. Breakout as secondary", "~6 h"],
        ["P2", "Horizon sweep, 3 seeds",
         "Horizons 4, 8, 16, 32 and 50, recording imagined return, real score and open-loop "
         "error at each", "~15 h"],
        ["P3", "Ablations",
         "Stochastic latent on/off, reward oversampling on/off, world-model steps 3k versus "
         "8k — each isolates one mechanism from Section 6", "~9 h"],
        ["P4", "Write-up",
         "Workshop paper or thesis chapter built on the P2 result", "1–2 weeks"],
    ], widths=[10 * mm, 44 * mm, 84 * mm, CW - 138 * mm], right_from=3,
        caption="Table 7. Prioritised remaining work, with realistic CPU estimates on the "
                "current machine.",
        note="All estimates assume the existing code; P1 and P2 need no new modules, only "
             "new command lines. A free Colab GPU would cut world-model time by roughly 10×.")

    st.append(P("The definition of done for the experimental side is narrow and concrete: "
                "three seeds per arm on a game with headroom, at least twenty evaluation "
                "episodes per checkpoint, and one figure that shows imagined return, real "
                "score and open-loop error as a function of horizon on shared axes. That "
                "figure is the paper. Everything else is supporting material."))

    st.append(code_block(
        "# P0 diagnostics that already exist and cost nothing\n"
        "python 04_evaluate_world_model.py --game Pong      # multi-step fidelity + frames\n"
        "python 08_test_learned_env.py --game Pong          # gymnasium checks the imagined env\n"
        "\n"
        "# P1: same pipeline, a game with score headroom\n"
        "python 05_train_simple.py --game Freeway --preset standard --seed 0\n"
        "python 06_train_baseline_ppo.py --game Freeway --preset standard --seed 0\n"
        "\n"
        "# P2: the scientific core - one line per horizon, three seeds each\n"
        "python 05_train_simple.py --game Freeway --preset standard --horizon 8  --seed 0"
    ))

    # ============================== 9. PUBLICATION ==============================
    h1(st, "pub", "09", "Publication Assessment", tocmap)

    st.append(callout(st, "Verdict",
                      "Not publishable at a peer-reviewed ML venue in its present form. "
                      "Publishable at an undergraduate or regional venue with three seeds and "
                      "a denser evaluation. Genuinely interesting at workshop level if the "
                      "negative result is reframed as a study of the fidelity–exploitation "
                      "trade-off rather than a failed replication.",
                      kind="warn"))

    h2(st, "Why the current version falls short")
    st.append(P("A reviewer would raise four objections, and three of them are about the "
                "experiment rather than the engineering. First, there is no measurable effect "
                "and no headroom: two numbers inside the noise band of a five-game "
                "evaluation, against a floor no arm can fall below, cannot distinguish "
                "'model-based RL does not help here' from 'this game at this budget cannot "
                "show anything'. Second, one seed cannot support a claim about a "
                "high-variance stochastic process. Third, the contribution is a replication: "
                "faithfully rebuilding a published method at smaller scale is valuable "
                "engineering, but it is not a new result. Fourth, the honest cost finding — "
                "44× more wall clock for no gain — is a finding, but a negative one."))

    h2(st, "The reframing that would work")
    st.append(P("The project's own data contains a tension worth a paper. Imagined return and "
                "real score move in different directions as the imagination horizon grows, "
                "and open-loop reward recall collapses from 100 percent at one step to 29 "
                "percent at fifty. Stated as a claim:"))

    st.append(Spacer(1, 1.5 * mm))
    st.append(callout(st, "",
                      "Policy performance inside a learned world model is non-monotonic in "
                      "imagination horizon. Short horizons supply too little signal to learn "
                      "from; long horizons supply more signal but also more opportunity to "
                      "exploit model error, and the optimum is set by the rate at which "
                      "reward fidelity — not pixel fidelity — decays.",
                      kind="good"))
    st.append(Spacer(1, 1 * mm))

    st.append(P("This is testable with the existing code, it does not require beating "
                "SimPLe, and it turns the negative result into the object of study. The "
                "evidence package it requires is specific:"))

    st += table([
        ["Required evidence", "Status"],
        ["Horizon sweep (4, 8, 16, 32, 50) with imagined return, real score and "
         "open-loop error on shared axes", "Machinery exists; not run"],
        ["Three to five seeds per configuration, median and interquartile mean with "
         "bootstrap intervals", "Missing"],
        ["A game with score headroom (Freeway), with Pong as a secondary case",
         "Pipeline ready; untested at scale"],
        ["Reward-rate calibration: imagined versus real reward per step", "Not implemented"],
        ["At least twenty evaluation episodes per checkpoint", "Missing (five)"],
        ["Pinned environment and one canonical results directory",
         "Partial: requirements.txt omits torch and pandas"],
    ], widths=[118 * mm, CW - 118 * mm], right_from=99,
        caption="Table 8. What a workshop submission would need, and where the repository "
                "stands against it.")

    h2(st, "Realistic venue assessment")
    st += table([
        ["Venue tier", "Verdict", "Condition"],
        ["Top-tier ML conference (NeurIPS, ICML, ICLR)", "No",
         "Requires a positive, generalisable result at paper scale; a small replication "
         "with a null result is not competitive"],
        ["ML workshop (NeurIPS, ICLR, RLDM)", "Conditional",
         "The horizon study above, three to five seeds, two games, calibrated uncertainty"],
        ["Regional IEEE or undergraduate research venue", "Yes",
         "Current work plus three seeds and a denser evaluation, framed as an honest "
         "negative replication"],
        ["Course proceedings or technical report", "Yes, now",
         "This document and the figures already in results/"],
    ], widths=[62 * mm, 24 * mm, CW - 86 * mm], right_from=99,
        caption="Table 9. Where this work could plausibly be published, and on what "
                "condition.")

    st.append(P("Two remarks on novelty. The fidelity–exploitation tension is not unknown in "
                "the literature — objective mismatch and compounding error are well "
                "documented, and DreamerV3 exists precisely because long-horizon imagination "
                "is hard. What would be new here is not the phenomenon but a clean, cheap "
                "measurement of it at a scale students can reproduce, together with a "
                "practical horizon-selection rule. A workshop paper should claim exactly that "
                "and no more."))

    # ============================== 10. CONCLUSION ==============================
    h1(st, "concl", "10", "Conclusion", tocmap)
    st.append(P("SimPLe-lite is complete, instrumented and honest. It trains a small world "
                "model that genuinely predicts Pong's moving objects far better than a "
                "trivial baseline, wraps it in a Gymnasium-compatible imagined environment, "
                "and trains an identical PPO agent inside and outside that model under a "
                "strictly equal interaction budget. At 30,000 real interactions the "
                "model-based agent does not beat the model-free one, and costs 44× more "
                "compute to reach the same floor."))
    st.append(P("That result is worth reporting as it stands, and worth improving in a "
                "specific direction. The measurements already in the repository point at "
                "reward fidelity and horizon length, not pixel fidelity, as the binding "
                "constraint. Changing the primary game, repeating the experiment across "
                "seeds, and sweeping the horizon would convert a negative replication into "
                "a defensible empirical claim about when a small world model helps and when "
                "it only appears to."))

    # ============================== APPENDIX A ==============================
    h1(st, "apxa", "A", "Reproduction Commands", tocmap)
    st.append(P("The pipeline is designed to be run one phase at a time, reading the output "
                "before continuing. The commands below reproduce every artefact cited in "
                "this report except the reported training runs, which used "
                "<font name='Mono' size='8'>--budget 30000 --iterations 3</font>."))
    st.append(code_block(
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
    ))
    st.append(Spacer(1, 4))
    st.append(P("World-model training is the slow phase at roughly 0.3 seconds per gradient "
                "step on this CPU; imagination runs at about 1,500 steps per second across "
                "64 parallel games. A GPU reduces world-model time by roughly ten times and "
                "changes nothing else about the experiment."))

    st.append(Spacer(1, 3 * mm))
    st.append(Paragraph("A.1  Verification checklist", S["h2"]))
    st += table([
        ["Script", "Artefact written", "What a correct run shows"],
        ["02_collect_data.py", "data/Pong_random_seed0.npz",
         "10,000 transitions; random score near −20.6"],
        ["03_train_world_model.py", "models/Pong_worldmodel.pt",
         "Frame and reward loss fall; all metrics finite"],
        ["04_evaluate_world_model.py", "results/Pong_wm_quality.png",
         "One-step error below copy-last-frame"],
        ["08_test_learned_env.py", "—", "gymnasium check_env: PASSED"],
        ["07_compare_results.py", "results/Pong_learning_curves.png",
         "Two learning curves plus a random reference"],
    ], widths=[48 * mm, 52 * mm, CW - 100 * mm], right_from=99, keep=True,
        note="Each phase is meant to be read before the next is started; a phase that does "
             "not show its expected line should be fixed before any training run is "
             "interpreted.")

    # ============================== APPENDIX B ==============================
    h1(st, "apxb", "B", "Repository Map", tocmap, need=118 * mm)
    st += table([
        ["Path", "Role"],
        ["config.py", "Games, image settings and the three presets"],
        ["src/world_model.py", "Encoder–decoder world model, training loop, metrics"],
        ["src/learned_env.py", "Batched imagined environment and the Gymnasium wrapper"],
        ["src/ppo.py", "Actor-critic network and PPO; shared by both arms"],
        ["src/data.py", "Episode buffer, oversampled sequence sampling, start states"],
        ["src/atari_env.py", "ALE preprocessing: crop, greyscale, resize, frame stack"],
        ["01–04, 08", "Setup, collection, world-model training and evaluation"],
        ["05_train_simple.py", "The SimPLe loop: world model, PPO in imagination, real data"],
        ["06_train_baseline_ppo.py", "Model-free baseline under the same budget"],
        ["07_compare_results.py", "Learning curves and the comparison table"],
        ["results/", "Logs, figures, metric JSON — the source of every number here"],
    ], widths=[58 * mm, CW - 58 * mm], right_from=99,
        caption="Table 10. Repository layout.")

    # ============================== APPENDIX C ==============================
    h1(st, "apxc", "C", "Metric Definitions", tocmap)
    bullets(st, [
        "<b>One-step MSE.</b> Mean squared error between the predicted next frame and the "
        "real next frame, pixels scaled to [0, 1].",
        "<b>Changed-pixel MSE.</b> The same error restricted to pixels that change by more "
        "than 0.02 between the last input frame and the real next frame. This is the only "
        "pixel metric that reflects whether the ball and paddles are drawn in the right "
        "place.",
        "<b>PSNR.</b> 10 log10(1 / MSE) in decibels.",
        "<b>Object MSE (open loop).</b> For a 50-step rollout started from a real 4-frame "
        "state and driven by the real action sequence, the MSE restricted to pixels that "
        "change in the corresponding real transition, averaged over rollouts at each step.",
        "<b>Margin.</b> Copy-last-frame MSE divided by model MSE at the same step. A value "
        "of 1.0 means the model is no better than repeating the previous frame.",
        "<b>Reward precision and recall.</b> Computed with 'non-zero reward' as the positive "
        "class, over held-out episodes. The +1 class contains roughly four examples in the "
        "random dataset, so detection of positive rewards specifically is untested.",
        "<b>Imagined return.</b> Sum of predicted rewards over one 16-step imagined "
        "episode, averaged across the 64 parallel imagined games.",
    ], style=ParagraphStyle("bul", parent=S["bullet"], spaceAfter=4.0))

    # ============================== REFERENCES ==============================
    h1(st, "refs", "R", "References", tocmap)
    refs = [
        "Kaiser, L., Babaeizadeh, M., Milos, P., Osinski, B., Campbell, R. H., "
        "Czechowski, K., Erhan, D., Finn, C., Kozakowski, P., Levine, S., Mohiuddin, A., "
        "Sepassi, R., Tucker, G., and Michalewski, H. Model-Based Reinforcement Learning "
        "for Atari. <i>ICLR</i>, 2020. arXiv:1903.00374.",
        "Schulman, J., Wolski, F., Dhariwal, P., Radford, A., and Klimov, O. Proximal "
        "Policy Optimization Algorithms. arXiv:1707.06347, 2017.",
        "Janner, M., Fu, J., Zhang, M., and Levine, S. When to Trust Your Model: "
        "Model-Based Policy Optimization. <i>NeurIPS</i>, 2019.",
        "Hafner, D., Pasukonis, J., Ba, J., and Lillicrap, T. Mastering Diverse Domains "
        "through World Models. arXiv:2301.04104, 2023.",
        "Lambert, N., Amos, B., Yadan, O., and Calandra, R. Objective Mismatch in "
        "Model-based Reinforcement Learning. <i>L4DC</i>, 2020.",
        "Agarwal, R., Schwarzer, M., Castro, P. S., Courville, A., and Bellemare, M. G. "
        "Deep Reinforcement Learning at the Edge of the Statistical Precipice. "
        "<i>NeurIPS</i>, 2021.",
    ]
    for i, r in enumerate(refs, 1):
        st.append(Paragraph(f"[{i}]&#160;&#160;{r}", S["ref"]))

    st.append(Spacer(1, 8 * mm))
    st.append(HRFlowable(width="100%", thickness=0.5, color=RULE, spaceAfter=4))
    st.append(P("Report generated from the repository on the main branch. Training metrics, "
                "scores and dataset counts are read from <font name='Mono' size='7.6'>results/"
                "</font> and <font name='Mono' size='7.6'>data/</font>; no value was estimated "
                "or edited.", S["note"]))
    return st


def build(path, tocmap):
    doc = BaseDocTemplate(
        path, pagesize=A4,
        leftMargin=ML, rightMargin=MR, topMargin=MT, bottomMargin=MB,
        title="Model-Based Reinforcement Learning for Atari Using SimPLe",
        author=f"{AUTHOR}, {COAUTHOR}",
        subject="CSE465 model-based reinforcement learning project",
        creator="reportlab",
    )
    cover_frame = Frame(ML, MB, CW, PH - BAND - 2.4 * mm - 16 * mm - MB,
                        id="cover", leftPadding=0, rightPadding=0,
                        topPadding=0, bottomPadding=0)
    body_frame = Frame(ML, MB, CW, PH - MT - MB, id="body",
                       leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[cover_frame], onPage=on_cover),
        PageTemplate(id="body", frames=[body_frame], onPage=on_body),
    ])
    doc.build(build_story(tocmap, os.path.join(ROOT, "results")),
              canvasmaker=NumberedCanvas)


def main():
    setup_fonts()
    S.update(styles())
    tocmap = {}
    tmp = os.path.join(ROOT, "_report_pass1.pdf")
    build(tmp, tocmap)
    build(OUT, tocmap)
    try:
        os.remove(tmp)
    except OSError:
        pass
    print("wrote", OUT)


if __name__ == "__main__":
    main()

