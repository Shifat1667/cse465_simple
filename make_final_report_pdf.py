"""
Builds the final CSE465 project report as a PDF, directly with ReportLab.

This never launches Microsoft Word. It reuses the same content, tables, figures,
and design language as make_final_report.py, so the DOCX and PDF match.

Run:  python make_final_report_pdf.py
Out:  CSE465_Final_Report.pdf

All numbers are taken from results/ and data/; nothing is estimated.
"""
import os
import re

import matplotlib
matplotlib.use("Agg")

from PIL import Image
from reportlab import rl_config
rl_config.allowTTFSubsetting = 0  # keep ToUnicode correct for non-ASCII glyphs

from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, HRFlowable, Image as RLImage, KeepTogether,
    PageBreak, PageTemplate, Paragraph, Preformatted, Spacer, Table, TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(ROOT, "results")
OUT_PDF = os.path.join(ROOT, "CSE465_Final_Report.pdf")
DIAGRAM = os.path.join(RESULTS, "final_system_diagram.png")

TITLE = "Model-Based Reinforcement Learning for Atari Using SimPLe"
SUBTITLE = "A CPU-Scale Replication and Empirical Study"
COURSE = "CSE465  ·  Machine Learning Project"
AUTHOR = "Foysal Hasan Shifat"
AUTHOR_ID = "2222347042"
COAUTHOR = "Marzia Hossain"
COAUTHOR_ID = "2222465642"
DATE = "December 2026"

NAVY = HexColor("#12314F")
ACCENT = HexColor("#2E6DA4")
MUTED = HexColor("#61717F")
RULE = HexColor("#CBD5DD")
LIGHT = HexColor("#F3F6F9")
INK = HexColor("#1B1F24")
WHITE = HexColor("#FFFFFF")
CALLOUT = HexColor("#EEF4FA")

# --------------------------------------------------------------------------- fonts
FONT_DIR = r"C:\Windows\Fonts"
pdfmetrics.registerFont(TTFont("TNR", os.path.join(FONT_DIR, "times.ttf")))
pdfmetrics.registerFont(TTFont("TNR-Bold", os.path.join(FONT_DIR, "timesbd.ttf")))
pdfmetrics.registerFont(TTFont("TNR-Italic", os.path.join(FONT_DIR, "timesi.ttf")))
pdfmetrics.registerFont(TTFont("TNR-BoldItalic", os.path.join(FONT_DIR, "timesbi.ttf")))
registerFontFamily("TNR", normal="TNR", bold="TNR-Bold",
                   italic="TNR-Italic", boldItalic="TNR-BoldItalic")
pdfmetrics.registerFont(TTFont("Consolas", os.path.join(FONT_DIR, "consola.ttf")))

# --------------------------------------------------------------------------- layout
PAGE_W, PAGE_H = A4
MARGIN = 2.5 * cm
BOTTOM = 2.4 * cm
CONTENT_W = PAGE_W - 2 * MARGIN
CONTENT_H = PAGE_H - MARGIN - BOTTOM

FIG = [0]
TAB = [0]


# --------------------------------------------------------------------------- text
def md(text):
    """Escape XML and turn **bold**, *italic*, `code` into ReportLab markup."""
    text = (str(text).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))
    text = re.sub(r"`([^`]+)`",
                  r'<font name="Consolas" size="9">\1</font>', text)
    parts = re.split(r"(\*\*.+?\*\*|\*[^*]+?\*)", text)
    out = []
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            out.append("<b>" + part[2:-2] + "</b>")
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            out.append("<i>" + part[1:-1] + "</i>")
        else:
            out.append(part)
    return "".join(out)


S = {}


def setup_styles():
    S["Body"] = ParagraphStyle(
        "Body", fontName="TNR", fontSize=11.5, leading=15.4,
        alignment=TA_JUSTIFY, spaceAfter=6, textColor=INK)
    S["H1"] = ParagraphStyle(
        "H1", fontName="TNR-Bold", fontSize=15.5, leading=18.5,
        spaceBefore=4, spaceAfter=8, textColor=NAVY)
    S["H2"] = ParagraphStyle(
        "H2", fontName="TNR-Bold", fontSize=12.5, leading=15.5,
        spaceBefore=12, spaceAfter=5, textColor=NAVY)
    S["Display"] = ParagraphStyle(
        "Display", fontName="TNR-Bold", fontSize=16, leading=19,
        spaceBefore=0, spaceAfter=10, textColor=NAVY)
    S["Caption"] = ParagraphStyle(
        "Caption", fontName="TNR-Italic", fontSize=8.8, leading=11.2,
        alignment=TA_LEFT, textColor=MUTED, spaceBefore=3, spaceAfter=10)
    S["Bullet"] = ParagraphStyle(
        "Bullet", parent=S["Body"], leftIndent=16, bulletIndent=3,
        spaceAfter=3)
    S["Cell"] = ParagraphStyle(
        "Cell", fontName="TNR", fontSize=8.7, leading=10.9,
        alignment=TA_LEFT, textColor=INK)
    S["CellRight"] = ParagraphStyle(
        "CellRight", parent=S["Cell"], alignment=TA_RIGHT)
    S["CellHead"] = ParagraphStyle(
        "CellHead", fontName="TNR-Bold", fontSize=8.7, leading=10.9,
        alignment=TA_LEFT, textColor=WHITE)
    S["Code"] = ParagraphStyle(
        "Code", fontName="Consolas", fontSize=8.4, leading=10.6,
        backColor=LIGHT, borderColor=RULE, borderWidth=0.5,
        borderPadding=6, leftIndent=8, spaceBefore=4, spaceAfter=8,
        textColor=INK)
    S["Callout"] = ParagraphStyle(
        "Callout", fontName="TNR", fontSize=10, leading=13.4,
        alignment=TA_JUSTIFY, textColor=INK)
    S["Title"] = ParagraphStyle(
        "Title", fontName="TNR-Bold", fontSize=25, leading=30,
        alignment=TA_CENTER, textColor=NAVY)
    S["Subtitle"] = ParagraphStyle(
        "Subtitle", fontName="TNR-Italic", fontSize=13.5, leading=17,
        alignment=TA_CENTER, textColor=HexColor("#2B4C6F"))
    S["Center"] = ParagraphStyle(
        "Center", fontName="TNR", fontSize=11, leading=15,
        alignment=TA_CENTER, textColor=MUTED)
    S["CenterSmall"] = ParagraphStyle(
        "CenterSmall", fontName="TNR-Italic", fontSize=8.8, leading=12,
        alignment=TA_CENTER, textColor=MUTED)
    S["Kicker"] = ParagraphStyle(
        "Kicker", fontName="TNR-Bold", fontSize=10, leading=14,
        alignment=TA_CENTER, textColor=ACCENT)
    S["Final"] = ParagraphStyle(
        "Final", fontName="TNR-Bold", fontSize=9.5, leading=13,
        alignment=TA_CENTER, textColor=MUTED)
    S["TOC1"] = ParagraphStyle(
        "TOC1", fontName="TNR-Bold", fontSize=10.5, leading=14,
        leftIndent=0, spaceBefore=3, textColor=NAVY)
    S["TOC2"] = ParagraphStyle(
        "TOC2", fontName="TNR", fontSize=9.5, leading=12.5,
        leftIndent=16, textColor=INK)


def P(text, style="Body"):
    return Paragraph(md(text), S[style])


def h1(story, text):
    story.append(Paragraph(md(text), S["H1"]))


def h2(story, text):
    story.append(Paragraph(md(text), S["H2"]))


def body(story, text):
    story.append(P(text))


def bullets(story, items):
    for it in items:
        story.append(Paragraph(md(it), S["Bullet"], bulletText="•"))


def rule(story, color=ACCENT, thickness=0.9, before=6, after=8):
    story.append(HRFlowable(width="100%", thickness=thickness, color=color,
                            spaceBefore=before, spaceAfter=after))


def caption(story, text):
    story.append(P(text, "Caption"))


def code(story, text):
    story.append(Preformatted(text, S["Code"]))


def callout(story, text):
    t = Table([[Paragraph(md(text), S["Callout"])]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CALLOUT),
        ("LINEBEFORE", (0, 0), (0, -1), 2.6, ACCENT),
        ("BOX", (0, 0), (-1, -1), 0, CALLOUT),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    t.hAlign = "CENTER"
    story.append(t)
    story.append(Spacer(1, 8))


def add_table(story, rows, widths, header=True, first_col_bold=False,
              align_right_from=None, repeat=True):
    TAB[0] += 1
    # normalise column widths to the content width so nothing overflows
    total = sum(widths)
    widths = [w * (CONTENT_W / (total * cm)) * cm for w in widths]
    data = []
    for r_i, row in enumerate(rows):
        line = []
        for c_i, value in enumerate(row):
            if header and r_i == 0:
                st = "CellHead"
            elif align_right_from is not None and c_i >= align_right_from:
                st = "CellRight"
            else:
                st = "Cell"
            p = Paragraph(md(value), S[st])
            if header and r_i == 0:
                # header cells are white bold; first column optional bold
                pass
            elif first_col_bold and c_i == 0:
                p = Paragraph("<b>" + md(value) + "</b>", S[st])
            line.append(p)
        data.append(line)
    t = Table(data, colWidths=widths, repeatRows=1 if (header and repeat) else 0)
    cmds = [
        ("GRID", (0, 0), (-1, -1), 0.4, RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if header:
        cmds.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
    for r in range(1, len(rows)):
        if r % 2 == 0:
            cmds.append(("BACKGROUND", (0, r), (-1, r), LIGHT))
    t.setStyle(TableStyle(cmds))
    t.hAlign = "CENTER"
    story.append(t)
    story.append(Spacer(1, 4))


def add_figure(story, path, width_cm, text):
    FIG[0] += 1
    with Image.open(path) as im:
        w, h = im.size
    width = width_cm * cm
    height = width * h / w
    story.append(Spacer(1, 2))
    story.append(RLImage(path, width=width, height=height))
    story.append(P(f"**Figure {FIG[0]}.** {text}", "Caption"))


def ensure_diagram():
    if os.path.exists(DIAGRAM):
        return
    from make_final_report import make_diagram
    make_diagram(DIAGRAM)


# --------------------------------------------------------------------------- doc
class ReportDoc(BaseDocTemplate):
    def __init__(self, filename, **kw):
        BaseDocTemplate.__init__(self, filename, **kw)
        frame = Frame(MARGIN, BOTTOM, CONTENT_W, CONTENT_H,
                      leftPadding=0, rightPadding=0,
                      topPadding=0, bottomPadding=0, id="normal")
        self.addPageTemplates([PageTemplate(id="main", frames=[frame])])

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            style = flowable.style.name
            if style == "H1":
                self.notify("TOCEntry",
                            (0, flowable.getPlainText(), self.page))
            elif style == "H2":
                self.notify("TOCEntry",
                            (1, flowable.getPlainText(), self.page))


# --------------------------------------------------------------------------- pages
def title_page(story):
    story.append(Spacer(1, 1.6 * cm))
    story.append(P(COURSE.upper(), "Kicker"))
    story.append(Spacer(1, 0.9 * cm))
    story.append(P(TITLE, "Title"))
    story.append(Spacer(1, 0.25 * cm))
    story.append(P(SUBTITLE, "Subtitle"))
    rule(story, thickness=1.3, before=14, after=12)
    story.append(P("FINAL PROJECT REPORT", "Final"))
    story.append(Spacer(1, 0.9 * cm))

    team = Table([
        [Paragraph(md(AUTHOR), ParagraphStyle("n1", fontName="TNR-Bold",
                                              fontSize=12, leading=16,
                                              alignment=TA_RIGHT, textColor=INK)),
         Paragraph(md(AUTHOR_ID), ParagraphStyle("i1", fontName="TNR",
                                                 fontSize=11, leading=16,
                                                 alignment=TA_LEFT, textColor=INK))],
        [Paragraph(md(COAUTHOR), ParagraphStyle("n2", fontName="TNR-Bold",
                                                fontSize=12, leading=16,
                                                alignment=TA_RIGHT, textColor=INK)),
         Paragraph(md(COAUTHOR_ID), ParagraphStyle("i2", fontName="TNR",
                                                   fontSize=11, leading=16,
                                                   alignment=TA_LEFT, textColor=INK))],
    ], colWidths=[8.5 * cm, 4.3 * cm])
    team.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    team.hAlign = "CENTER"
    story.append(team)

    story.append(Spacer(1, 2.0 * cm))
    story.append(P("Department of Computer Science and Engineering", "Center"))
    story.append(P(DATE, "Center"))
    story.append(Spacer(1, 1.3 * cm))
    story.append(P("Reference: Kaiser et al., Model-Based Reinforcement Learning "
                   "for Atari, ICLR 2020", "CenterSmall"))


def abstract_page(story):
    story.append(P("Abstract", "Display"))
    body(story,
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
         "needed to test that claim.")
    story.append(Spacer(1, 6))
    story.append(P("**Keywords:** model-based reinforcement learning, world models, "
                   "SimPLe, PPO, Atari, sample efficiency", "Body"))


def contents_page(story):
    story.append(P("Contents", "Display"))
    toc = TableOfContents()
    toc.levelStyles = [S["TOC1"], S["TOC2"]]
    toc.dotsMinLevel = 0
    story.append(toc)


# --------------------------------------------------------------------------- sections
def introduction(story):
    h1(story, "1  Introduction")

    h2(story, "1.1  Motivation")
    body(story,
         "Reinforcement learning has produced agents that play Atari games at superhuman "
         "level, but the sample cost is extreme. PPO needs on the order of tens of millions "
         "of frames to reach strong play on a single game, and each frame is a real "
         "interaction with an emulator that must be executed and stored. This is the central "
         "practical weakness of model-free RL: it is sample-inefficient precisely where "
         "data are expensive, as in robotics, medicine, or any system where a mistake has a "
         "cost. Atari is a useful test bed for the problem because the environment is cheap "
         "enough to run many experiments yet rich enough that competent play requires real "
         "temporal reasoning.")
    body(story,
         "Model-based reinforcement learning attacks the bottleneck by learning a predictive "
         "model of the environment from a modest amount of real interaction and then "
         "training the policy inside that model, where additional experience is effectively "
         "free. SimPLe (Kaiser et al., 2020) is the canonical demonstration at Atari scale. "
         "It trains a video-prediction network on game frames, rolls the agent out inside "
         "the network, and alternates between imagined training and short bursts of real "
         "data. The approach is attractive but fragile: a learned model is wrong in ways "
         "that a policy can exploit, and long imagined rollouts accumulate error until the "
         "imagined game no longer resembles the real one.")

    h2(story, "1.2  Problem Statement and Research Question")
    body(story,
         "This project asks a narrow, falsifiable question. Rather than attempting to "
         "reproduce SimPLe at paper scale, it builds the smallest complete version of the "
         "loop that can answer whether the idea survives a two-orders-of-magnitude "
         "reduction in compute.")
    callout(story,
            "**Research question.** Holding the agent architecture, the PPO hyper-parameters, "
            "and the number of real game interactions fixed, does training inside a learned "
            "world model yield a better policy than training directly in the game?")
    body(story,
         "The comparison is deliberately interpretive. If the world model helps, the gain "
         "must be attributable to the world model and not to a larger network, a better "
         "optimiser, or more gradient steps given to one arm. Both arms therefore instantiate "
         "the same actor-critic network and the same PPO object from the same module, and "
         "the real-interaction budget is enforced by the code rather than by convention.")

    h2(story, "1.3  Contributions")
    bullets(story, [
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

    h2(story, "1.4  Report Organisation")
    body(story,
         "Section 2 summarises the background and the SimPLe method. Section 3 relates the "
         "work to nearby literature. Section 4 describes the implemented system in detail. "
         "Section 5 defines the experimental protocol and metrics. Section 6 reports the "
         "results, Section 7 interprets them, and Section 8 states the limitations and "
         "threats to validity. Section 9 concludes and lists the experiments that would "
         "strengthen the claim. Appendices give reproduction commands, a repository map, "
         "and a mapping from the project proposal to the delivered artefacts.")


def background(story):
    h1(story, "2  Background")

    h2(story, "2.1  Model-Free Reinforcement Learning and PPO")
    body(story,
         "A reinforcement-learning agent interacts with an environment that returns an "
         "observation and a reward at each step. The goal is a policy that maximises "
         "discounted return. Model-free methods learn the policy or a value function "
         "directly from experienced transitions and never build an explicit model of the "
         "environment's dynamics. Proximal Policy Optimization (PPO; Schulman et al., 2017) "
         "is a widely used policy-gradient method that constrains the size of each policy "
         "update with a clipped surrogate objective, which makes training comparatively "
         "stable. Its sample cost, however, is high: every gradient step requires fresh "
         "transitions from the real environment.")

    h2(story, "2.2  SimPLe")
    body(story,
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
         "trained on far more data.")

    h2(story, "2.3  Why a Learned Model Can Help, and Why It Can Fail")
    body(story,
         "A model converts compute into data: once trained, it can generate unlimited "
         "imagined experience, so the policy can be improved without touching the real "
         "environment. The difficulty is that the model is an approximation. Errors in the "
         "predicted next state feed back into subsequent predictions, so fidelity decays "
         "with rollout length. A policy optimised inside an imperfect model will find and "
         "exploit its errors, a phenomenon related to objective mismatch (Lambert et al., "
         "2020). The practical question is therefore not whether a world model is accurate "
         "in general, but whether it is accurate over the horizon and in the reward channel "
         "that the policy actually needs.")


def related(story):
    h1(story, "3  Related Work")
    body(story,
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
         "explicit attention to its statistical power.")


def method(story):
    h1(story, "4  Method")
    body(story,
         "SimPLe-lite is organised as seven modules and eight numbered driver scripts. The "
         "three modules that matter experimentally are the world model, the imagined "
         "environment, and the shared agent. Figure 1 shows the training loop.")
    add_figure(story, DIAGRAM, 15.6,
               "The SimPLe-lite training loop. Each iteration trains the world model on "
               "all real data collected so far, trains PPO inside the imagined environment, "
               "evaluates the policy in the real game, and then collects a small amount of "
               "new real data with the current policy. Only data collection consumes the "
               "real-interaction budget.")

    h2(story, "4.1  Environment and Preprocessing")
    body(story,
         "The real environment is ALE/Pong-v5 through Gymnasium and ale-py. Each observation "
         "is a 64×64 grayscale frame; four consecutive frames are stacked to give the agent "
         "motion information. The action repeat is four, the Pong scoreboard is cropped out, "
         "and episodes start deterministically. These choices make the game somewhat easier "
         "than the setting used in the original paper, which is stated as a limitation in "
         "Section 8.")

    h2(story, "4.2  World Model")
    body(story,
         "The world model is a convolutional encoder–decoder. A four-frame stack passes "
         "through three stride-2 convolutions (64 → 32 → 16 → 8), producing a 128×8×8 "
         "bottleneck. The chosen action is embedded into a 64-dimensional vector and "
         "broadcast over the bottleneck, after which two residual-style convolutions refine "
         "the representation. The decoder mirrors the encoder with skip connections from "
         "each encoder stage and ends in a single-channel tanh head. The network predicts "
         "the *change* between consecutive frames rather than the frame itself, so the static "
         "background is free: the predicted frame is the last frame plus the predicted "
         "delta. A three-way reward head reads the bottleneck through one hidden layer and "
         "classifies the reward as −1, 0, or +1. The model has 712,388 parameters.")
    add_table(story, [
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
    caption(story, "**Table 1.** World-model architecture and prediction target.")

    h2(story, "4.3  World-Model Training")
    body(story,
         "Three training choices carry most of the weight. First, the pixel loss weights "
         "changed pixels ten times more than static ones. Without this weighting the model "
         "can score well by predicting an empty screen, because Pong is almost entirely "
         "background. Second, training is unrolled for four steps, feeding the model its own "
         "clamped predictions as input; this measurably delays the collapse into blur that "
         "unrolled training otherwise produces within about ten steps. Third, reward events "
         "are oversampled to 30 % of each batch because a random policy produces almost none. "
         "That third choice is also the most suspicious one, and Section 7.4 returns to it.")
    body(story,
         "An optional stochastic variant adds eight categorical latent variables with eight "
         "classes each. A posterior sees the real next frame and predicts the latent "
         "distribution; a prior sees only the past. The two are tied by a KL term and the "
         "latent is sampled with a straight-through one-hot estimator. This is a deliberate "
         "simplification of the paper's LSTM prior, and its absence is a plausible "
         "contributor to the fidelity decay documented in Section 6.")

    h2(story, "4.4  Imagined Environment")
    body(story,
         "The batched imagined environment holds 64 games as one tensor. Each step calls the "
         "world model once, appends the predicted frame to the stack, and returns the "
         "predicted reward. Episodes are fixed-horizon and never signal termination; PPO "
         "handles the truncation by bootstrapping from the final value estimate. Starting "
         "states are sampled from real gameplay, so imagined games begin in plausible "
         "situations rather than from noise. A single-frame Gymnasium wrapper is also "
         "provided so that the imagined environment can be validated with Gymnasium's "
         "environment checker.")

    h2(story, "4.5  Policy and PPO")
    body(story,
         "The policy is a three-layer CNN with 32, 64, and 64 channels and a 256-unit fully "
         "connected head, giving 650,535 parameters. Weights use orthogonal initialisation "
         "and the policy head is deliberately small. PPO uses generalised advantage "
         "estimation and the hyper-parameters in Table 2. These values are defined in one "
         "place and are identical for both arms.")
    add_table(story, [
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
    caption(story, "**Table 2.** PPO hyper-parameters, shared by the model-based and "
                   "model-free arms.")

    h2(story, "4.6  Budget Accounting")
    body(story,
         "The fairness rule is the foundation of the comparison. SimPLe-lite is charged "
         "10,000 initial random steps plus 10,000 policy-collected steps per additional "
         "iteration, for 30,000 in total. The baseline is charged every environment step PPO "
         "takes, which is also 30,000. Evaluation episodes — five per checkpoint, capped at "
         "4,000 environment steps — are excluded from both arms and use identical seeding. "
         "The rule is enforced by the training scripts rather than asserted in prose.")


def protocol(story):
    h1(story, "5  Experimental Protocol")

    h2(story, "5.1  Configuration")
    body(story,
         "All reported results use the standard preset with the budget reduced to 30,000 and "
         "the iteration count to three. The smoke preset exists only to prove that the "
         "pipeline runs; its numbers are meaningless. Table 3 lists the presets as defined "
         "in `config.py`. The checked-in artefacts correspond to the third row of the table "
         "with the command-line overrides shown.")
    add_table(story, [
        ["Preset", "Budget", "Iterations", "Wall clock", "Purpose"],
        ["smoke", "3,000", "2", "≈ 3 min", "Crash-test the pipeline"],
        ["standard", "50,000", "5", "≈ 50 min", "Main experiment (preset default)"],
        ["reported run", "30,000", "3", "≈ 58 min", "The artefacts in this report"],
    ], widths=[3.0, 3.0, 2.8, 3.2, 4.0], first_col_bold=True)
    caption(story, "**Table 3.** Experiment presets from `config.py` and the configuration "
                   "actually used for the reported results (`--preset standard --budget "
                   "30000 --iterations 3`).")

    h2(story, "5.2  Data")
    body(story,
         "Phase 3 collects 10,000 transitions of random gameplay in 12 episodes. The rewards "
         "are highly sparse: 231 transitions carry −1, 9,765 carry 0, and only 4 carry +1. "
         "This distribution is the structural reason SimPLe collects data with an improving "
         "policy across many iterations, and it directly limits how much the reward head can "
         "learn in three iterations. Validation is split by episode so that frames from one "
         "game never appear in both training and validation.")

    h2(story, "5.3  Software and Hardware")
    body(story,
         "All experiments ran on a 2-core laptop CPU with no GPU: Python 3.13.17, PyTorch "
         "2.15.0+cpu, Gymnasium 1.4.0, ale-py 0.12.1, and ALE/Pong-v5. World-model training "
         "costs about 0.3 seconds per gradient step; imagination runs at roughly 1,500 steps "
         "per second across 64 parallel games. A GPU would reduce world-model time by "
         "roughly ten times and change nothing else about the experiment.")

    h2(story, "5.4  Evaluation and Metrics")
    body(story,
         "Five evaluation episodes are run per checkpoint in the real game with fixed "
         "seeding, and are excluded from the budget. Pong scores are integers from −21 to "
         "+21, which makes five episodes a coarse instrument: a standard deviation of 0.5 "
         "means four of the five games returned the same score. Table 4 defines the remaining "
         "metrics used in Section 6.")
    add_table(story, [
        ["Metric", "Definition"],
        ["One-step MSE", "Mean squared error between the predicted and real next frame, "
                         "pixels in [0, 1]."],
        ["Changed-pixel MSE", "The same error restricted to pixels that change by more than "
                              "0.02 between the last input frame and the real next frame."],
        ["PSNR", "10 log₁₀(1 / MSE), in decibels."],
        ["Object MSE", "Open-loop MSE restricted to pixels that change in the corresponding "
                       "real transition."],
        ["Margin", "Copy-last-frame MSE divided by model MSE at the same step; 1.0 means no "
                   "better than repeating the previous frame."],
        ["Reward precision / recall", "Computed with non-zero reward as the positive class "
                                      "on held-out episodes."],
        ["Imagined return", "Sum of predicted rewards over one 16-step imagined episode, "
                            "averaged across the 64 parallel games."],
    ], widths=[4.4, 11.6], first_col_bold=True)
    caption(story, "**Table 4.** Metric definitions. Every value in Section 6 is produced "
                   "by the scripts in the repository from these definitions.")


def results(story):
    h1(story, "6  Results")

    h2(story, "6.1  World-Model Quality")
    body(story,
         "Table 5 reports one-step prediction quality on held-out Pong episodes. The "
         "distinction between the first and second row is the important one. Overall MSE "
         "improves by only 2.3× because most of the screen is background that any model can "
         "copy. On the ball and paddles the improvement is 7.2×, which is the difference "
         "between a model that has learned the dynamics and one that has learned to draw a "
         "still image.")
    add_table(story, [
        ["Metric", "Model", "Copy last frame", "Ratio"],
        ["One-step MSE, all pixels", "0.000103", "0.000235", "2.3×"],
        ["One-step MSE, changed pixels", "0.0033", "0.0236", "7.2×"],
        ["PSNR", "39.9 dB", "—", "—"],
        ["Reward accuracy", "99.85 %", "—", "—"],
        ["Reward precision", "0.94", "—", "—"],
        ["Reward recall", "1.00", "—", "—"],
        ["Parameters", "0.71 M", "—", "—"],
    ], widths=[6.0, 3.8, 4.0, 2.2], align_right_from=1)
    caption(story, "**Table 5.** One-step prediction quality on held-out Pong episodes "
                   "(`results/Pong_wm_onestep.json`). The changed-pixel metric restricts the "
                   "error to pixels that move by more than 0.02 between consecutive frames, "
                   "i.e. the ball and paddles.")
    add_figure(story, os.path.join(RESULTS, "Pong_wm_quality.png"), 15.0,
               "World-model prediction quality. Left: prediction error against imagination "
               "depth, for the model and for the copy-last-frame baseline. Right: real and "
               "imagined frames side by side. Paddles and ball remain legible for roughly 10 "
               "to 15 steps and then blur, which is the direct evidence for choosing an "
               "imagination horizon of 16.")
    body(story,
         "Figure 2 also shows why the horizon is 16. The model is clearly better than the "
         "trivial baseline at one step, but the gap narrows with depth, and by about fifteen "
         "steps the imagined frames are visibly blurred. A longer horizon would give the "
         "policy more imagined reward signal at the cost of training it on frames that no "
         "longer correspond to the game.")

    h2(story, "6.2  Agent Performance")
    body(story,
         "Table 6 reports policy quality in the real game at three checkpoints. The "
         "intervention did not move the score. All baseline checkpoints and all three "
         "model-based checkpoints lie in the interval [−21.0, −20.2], and no agent has "
         "learned to return the ball with any consistency. The model-based arm is 0.2 points "
         "worse at the end and 0.05 points worse on average across the 10,000–30,000 step "
         "window, both well inside the noise of a five-episode evaluation. Reporting this as "
         "a tie would be generous; reporting it as a win would be dishonest.")
    add_table(story, [
        ["Method", "Real steps", "Score at 10k", "20k", "30k", "Wall clock"],
        ["Random policy", "0", "−20.64", "—", "—", "—"],
        ["Model-free PPO", "30,000", "−20.4", "−20.4", "−20.4", "1.3 min"],
        ["SimPLe-lite", "30,000", "−21.0", "−20.2", "−20.6", "57.7 min"],
    ], widths=[5.0, 2.9, 2.2, 2.0, 2.0, 2.9], align_right_from=1)
    caption(story, "**Table 6.** Policy quality in the real game, seed 0, five evaluation "
                   "episodes per checkpoint (`results/*_seed0.csv`). The random-policy "
                   "reference is −20.64, the mean over eleven games.")
    add_figure(story, os.path.join(RESULTS, "Pong_learning_curves.png"), 13.4,
               "Evaluation score against real interactions for both methods. Neither curve "
               "leaves the random-policy band. The model-based arm briefly dips, which is "
               "consistent with a policy that has learned to exploit an artefact of the "
               "model rather than to return the ball.")
    add_figure(story, os.path.join(RESULTS, "Pong_wm_error_over_iterations.png"), 12.0,
               "World-model validation error across the three training iterations. The "
               "model continues to improve slightly while the real-game score does not, "
               "which is the central dissociation of this study.")
    body(story,
         "The cost column is the unambiguous finding. Training inside the world model took "
         "57.7 minutes against 1.3 minutes for the baseline, a factor of 44. Model-based RL "
         "is supposed to convert compute into sample efficiency; at this scale it spends the "
         "compute and returns no score. Figure 3 makes the same point visually: the "
         "model-based curve is not merely flat, it briefly falls, and it never separates from "
         "the random band.")

    h2(story, "6.3  Open-Loop Fidelity and the Reward Channel")
    body(story,
         "A 50-step rollout is started from a real four-frame state and driven by the real "
         "action sequence, so the model sees only its own predictions after the first step. "
         "Table 7 reports object-pixel error at four depths. The model's advantage over "
         "copy-last-frame falls from 2.7× at one step to 1.3× at fifty, while the absolute "
         "error roughly quadruples.")
    add_table(story, [
        ["Imagined step", "Object MSE", "Copy last frame", "Margin"],
        ["1", "0.0063", "0.0167", "2.7×"],
        ["10", "0.0149", "0.0315", "2.1×"],
        ["20", "0.0217", "0.0326", "1.5×"],
        ["50", "0.0241", "0.0321", "1.3×"],
    ], widths=[4.0, 4.3, 4.5, 3.2], align_right_from=1)
    caption(story, "**Table 7.** Object-pixel error during open-loop imagination "
                   "(`results/Pong_wm_multistep.json`). Reward behaviour over the same "
                   "rollouts: accuracy stays at 98.2 % because the model mostly predicts "
                   "zero reward, but recall of actual scoring events falls to 28.6 %, so the "
                   "model misses roughly seven scoring events in ten.")
    body(story,
         "This table explains the agent result better than the agent result explains itself. "
         "Two of the three things PPO needs — a faithful next state and a timely reward — "
         "degrade with depth, and the reward signal degrades worst. An agent trained on that "
         "signal is optimising a reward predictor that has learned to say *nothing happened*, "
         "and is then punished for the occasions when it guesses otherwise. Sixteen steps is "
         "the right compromise for this model, but it is a narrow window in which to learn "
         "anything about Pong.")

    h2(story, "6.4  Summary of Findings")
    bullets(story, [
        "The world model is real and measurably better than trivial baselines: 7.2× lower "
        "changed-pixel error and 39.9 dB PSNR at one step.",
        "Fidelity decays quickly: the margin over copy-last-frame collapses from 2.7× to "
        "1.3× over fifty steps, and open-loop reward recall falls to 28.6 %.",
        "The agent does not learn: PPO −20.4, SimPLe-lite −20.6, random −20.64, a total "
        "observed range of 0.8 points that is smaller than the evaluation noise.",
        "The efficiency claim is inverted at this scale: 44× more wall-clock time for no "
        "measurable gain.",
    ])


def discussion(story):
    h1(story, "7  Discussion")
    body(story,
         "Five mechanisms plausibly explain why the world model did not help. They are not "
         "mutually exclusive, and the experiments needed to separate them are cheap; "
         "Section 9 lists them.")

    h2(story, "7.1  The Reward Channel Is Nearly Empty")
    body(story,
         "The dataset contains roughly four positive reward events in 10,000 random steps. "
         "Pong's reward is sparse by construction, and a random policy almost never scores. "
         "The reward head therefore sees a class (+1) with essentially no training signal, "
         "and the imagined games contain almost no scoring to learn from. This is not a bug "
         "in the implementation; it is the structural reason SimPLe collects data with an "
         "improving policy across many iterations. Three iterations is not enough for that "
         "feedback loop to bootstrap.")

    h2(story, "7.2  Compounding Error Truncates Credit Assignment")
    body(story,
         "Object error triples between step 1 and step 50, and the margin over a trivial "
         "baseline falls to 1.3×. A horizon of 16 contains the damage but also caps the "
         "longest dependency the agent can learn. A Pong rally lasts far longer than sixteen "
         "agent steps, and the reward that ends it is usually outside the window. There is a "
         "genuine tension here between fidelity and credit assignment, and it is the most "
         "interesting thing the project has found.")

    h2(story, "7.3  The Representational Ceiling Is Low")
    body(story,
         "The ball is one to two pixels wide at 64×64 grayscale. The paper's model sees "
         "210×160 RGB and outputs a 256-way softmax per pixel with tens of millions of "
         "parameters; this model has 0.71 million parameters and a regression head. "
         "Predicting a one-pixel object's exact next position is close to the resolution "
         "limit of the representation, and every one-pixel error feeds back into the next "
         "prediction. The comparison in Section 6 should therefore be read as measuring the "
         "ceiling of *this architecture*, not the ceiling of model-based RL.")

    h2(story, "7.4  Reward Oversampling May Invite Exploitation")
    body(story,
         "Reward events are deliberately oversampled to 30 % of each batch during "
         "world-model training against a base rate near one percent. This is necessary to "
         "train the reward head at all, but it teaches the head a distribution in which "
         "rewards are common. At imagination time the head may therefore emit rewards that "
         "the real game would not, and PPO will find and exploit them. The prediction is "
         "testable in one line: compare the mean imagined reward rate per step against the "
         "real rate. If the imagined rate is materially higher, part of the policy's "
         "imagined return is reward hacking, and the transient dip in Figure 3 becomes "
         "explicable.")

    h2(story, "7.5  The Budget Has No Headroom on Pong")
    body(story,
         "PPO needs on the order of millions of agent steps to play Pong well; 30,000 is "
         "about one percent of that. Meanwhile the random policy already sits at the floor of "
         "the score range, so a positive effect would have to appear as a jump from −20.6 to "
         "clearly positive within 30,000 steps. Freeway and Breakout, which the code already "
         "supports, both have far more headroom at the same budget, which is why the single "
         "highest-value change to the experiment is the choice of game, not the size of the "
         "network.")
    callout(story,
            "**The charitable reading.** A world model that predicts moving objects seven "
            "times better than a trivial baseline, inside an agent that nevertheless learns "
            "nothing, is not a failed project. It is a measurement of where the bottleneck "
            "sits: not in pixels, but in the reward channel and in the length of the "
            "imagination horizon. That distinction is worth reporting precisely because it is "
            "what a larger replication would need to test.")


def limitations(story):
    h1(story, "8  Limitations and Threats to Validity")
    body(story,
         "The implementation is complete, but the experiment is underpowered. Table 8 lists "
         "the threats in descending order of severity and the fix for each.")
    add_table(story, [
        ["Threat", "Effect on the claim", "Fix"],
        ["Five evaluation episodes",
         "Confidence interval of roughly ±0.6 points on a scale whose entire observed range "
         "is 0.8; cannot resolve small differences",
         "20–30 episodes per checkpoint"],
        ["One seed",
         "Cannot separate method effect from initialisation; RL variance between seeds "
         "routinely exceeds the effect being measured",
         "3–5 seeds, report median and interquartile mean"],
        ["Score alone",
         "Pong score is a coarse, integer, high-variance summary that saturates at the floor",
         "Add ball-return rate and episode length"],
        ["Reward precision/recall",
         "Computed over the non-zero class; the +1 class has about four examples, so +1 "
         "detection is untested",
         "Report a full 3×3 confusion matrix"],
        ["Terminal signal",
         "Imagined episodes never terminate, so value targets never see a true terminal state",
         "State the limitation; add a done head if horizons grow"],
        ["Environment settings",
         "Frame skip 4, deterministic starts, and no sticky actions make Pong easier than "
         "the paper's setting",
         "Note in the paper; sticky actions are a one-flag change"],
    ], widths=[3.6, 8.0, 4.4], first_col_bold=True)
    caption(story, "**Table 8.** Threats to validity, in descending order of severity.")
    body(story,
         "The first two rows are decisive for the strength of the conclusion. Everything else "
         "is a caveat that can be written down; the first two mean the experiment as "
         "currently constituted cannot support any claim about a difference between methods, "
         "positive or negative. This is a property of the measurement design, not of the "
         "implementation, and it is fixable in a few hours of compute.")
    body(story,
         "A further limitation is specific to Pong. Because the random policy already sits at "
         "the floor, the experiment has no headroom. A null result on Pong therefore cannot "
         "distinguish *model-based RL does not help here* from *this game at this budget "
         "cannot show anything*. The code supports Freeway and Breakout, which were only "
         "smoke-tested; using one of them is the most direct remedy.")


def conclusion(story):
    h1(story, "9  Conclusion and Future Work")

    h2(story, "9.1  Conclusion")
    body(story,
         "SimPLe-lite is complete, instrumented, and honest. It trains a small world model "
         "that genuinely predicts Pong's moving objects far better than a trivial baseline, "
         "wraps it in a Gymnasium-compatible imagined environment, and trains an identical "
         "PPO agent inside and outside that model under a strictly equal interaction budget. "
         "At 30,000 real interactions the model-based agent does not beat the model-free one, "
         "and it costs 44× more compute to reach the same floor.")
    body(story,
         "That result is worth reporting as it stands. The measurements already in the "
         "repository point at reward fidelity and horizon length, not pixel fidelity, as the "
         "binding constraint. The world model is good at what it was trained to do; the "
         "policy is not learning because the signal it needs decays faster than the "
         "appearance it sees.")

    h2(story, "9.2  Future Work")
    body(story,
         "The following steps are ordered by information gained per hour spent. P0 and P1 "
         "are prerequisites for any comparative claim; P2 is what makes the project "
         "scientifically interesting.")
    add_table(story, [
        ["Priority", "Action", "Rationale", "Cost"],
        ["P0", "Repair the measurement",
         "Denser evaluation, a 3×3 reward confusion matrix, and imagined-versus-real reward "
         "rate", "≈ 2 h"],
        ["P1", "Make Freeway the primary game",
         "Dense rewards and genuine headroom; a random policy scores near zero", "≈ 6 h"],
        ["P2", "Horizon sweep, 3 seeds",
         "Horizons 4, 8, 16, 32, 50 with imagined return, real score, and open-loop error",
         "≈ 15 h"],
        ["P3", "Ablations",
         "Stochastic latent on/off, reward oversampling on/off, world-model steps 3k versus "
         "8k", "≈ 9 h"],
        ["P4", "Write-up", "A workshop paper or thesis chapter built on the P2 result",
         "1–2 weeks"],
    ], widths=[2.0, 4.4, 7.4, 2.2], first_col_bold=True)
    caption(story, "**Table 9.** Prioritised future work with realistic CPU estimates.")
    body(story,
         "The definition of done for the experimental side is narrow and concrete: three "
         "seeds per arm on a game with headroom, at least twenty evaluation episodes per "
         "checkpoint, and one figure that shows imagined return, real score, and open-loop "
         "error as a function of horizon on shared axes. That figure would be the core of a "
         "workshop submission. Everything else is supporting material.")


def references(story):
    h1(story, "References")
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
    ref_style = ParagraphStyle("Ref", fontName="TNR", fontSize=10, leading=13.2,
                               alignment=TA_LEFT, leftIndent=24, firstLineIndent=-24,
                               spaceAfter=6, textColor=INK)
    for i, r in enumerate(refs, 1):
        story.append(Paragraph(f"[{i}]&nbsp;&nbsp;{md(r)}", ref_style))


def appendix_a(story):
    h1(story, "Appendix A  Reproduction Commands")
    body(story,
         "The pipeline is designed to be run one phase at a time, reading the output before "
         "continuing. The commands below reproduce every artefact cited in this report except "
         "the reported training runs, which used `--budget 30000 --iterations 3`.")
    code(story,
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
         "python 07_compare_results.py --game Pong           # curves + comparison table")
    body(story,
         "World-model training is the slow phase at roughly 0.3 seconds per gradient step on "
         "this CPU; imagination runs at about 1,500 steps per second across 64 parallel "
         "games. A GPU reduces world-model time by roughly ten times and changes nothing else "
         "about the experiment.")


def appendix_b(story):
    h1(story, "Appendix B  Repository Map")
    add_table(story, [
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
    caption(story, "**Table 10.** Repository layout.")


def appendix_c(story):
    h1(story, "Appendix C  Deliverables Against the Proposal")
    add_table(story, [
        ["Proposal deliverable", "Where it is delivered"],
        ["1. Working small-scale SimPLe implementation",
         "8 driver scripts and 6 modules in src/; the smoke preset runs end to end"],
        ["2. Trained model predicting frames and rewards",
         "models/Pong_worldmodel.pt; 712,388 parameters; metrics in Section 6.1"],
        ["3. PPO agent trained in the learned model",
         "05_train_simple.py → models/Pong_simple_policy_seed0.pt"],
        ["4. Comparison with model-free PPO",
         "06_train_baseline_ppo.py; both arms share src/ppo.py and its hyper-parameters"],
        ["5. Score and sample efficiency at equal interactions",
         "results/Pong_comparison_table.md; 30,000 steps per arm"],
        ["6. Graphs and analysis", "results/*.png and Sections 6–7 of this report"],
        ["7. Source code and final report", "This repository and this document"],
    ], widths=[7.0, 9.0], first_col_bold=True)
    caption(story, "**Table 11.** The seven proposal deliverables and the artefacts that "
                   "satisfy them.")


# --------------------------------------------------------------------------- canvas
class NumberedCanvas:
    pass


def make_canvas_class():
    from reportlab.pdfgen import canvas as pdfcanvas

    class _NumberedCanvas(pdfcanvas.Canvas):
        def __init__(self, *args, **kwargs):
            pdfcanvas.Canvas.__init__(self, *args, **kwargs)
            self._saved_page_states = []

        def showPage(self):
            self._saved_page_states.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            total = len(self._saved_page_states)
            for state in self._saved_page_states:
                self.__dict__.update(state)
                self._decorate(total)
                pdfcanvas.Canvas.showPage(self)
            pdfcanvas.Canvas.save(self)

        def _decorate(self, total):
            if self._pageNumber == 1:
                return
            self.saveState()
            self.setStrokeColor(RULE)
            self.setLineWidth(0.5)
            self.setFont("TNR", 8)
            self.setFillColor(MUTED)
            top = PAGE_H - 1.2 * cm
            self.drawString(MARGIN, top, "SimPLe-lite  ·  Model-Based RL for Atari")
            self.drawRightString(PAGE_W - MARGIN, top, "CSE465  ·  Final Report")
            self.line(MARGIN, top - 6, PAGE_W - MARGIN, top - 6)
            self.drawCentredString(PAGE_W / 2.0, 1.2 * cm,
                                   "Page %d of %d" % (self._pageNumber, total))
            self.restoreState()

    return _NumberedCanvas


def main():
    setup_styles()
    ensure_diagram()

    story = []
    title_page(story)
    story.append(PageBreak())
    abstract_page(story)
    story.append(PageBreak())
    contents_page(story)
    story.append(PageBreak())

    introduction(story)
    story.append(PageBreak())
    background(story)
    related(story)
    story.append(PageBreak())
    method(story)
    story.append(PageBreak())
    protocol(story)
    story.append(PageBreak())
    results(story)
    story.append(PageBreak())
    discussion(story)
    story.append(PageBreak())
    limitations(story)
    story.append(PageBreak())
    conclusion(story)
    story.append(PageBreak())
    references(story)
    story.append(PageBreak())
    appendix_a(story)
    story.append(PageBreak())
    appendix_b(story)
    story.append(PageBreak())
    appendix_c(story)

    doc = ReportDoc(
        OUT_PDF, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=MARGIN, bottomMargin=BOTTOM,
        title=TITLE, author="%s; %s" % (AUTHOR, COAUTHOR),
        subject="CSE465 final project report",
    )
    doc.multiBuild(story, canvasmaker=make_canvas_class())

    size = os.path.getsize(OUT_PDF)
    print("wrote", OUT_PDF)
    print("size", size, "bytes")
    print("pages", doc.page)


if __name__ == "__main__":
    main()
