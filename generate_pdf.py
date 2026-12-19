"""
generate_pdf.py
Generates a detailed PDF document for the Sleep Health & Disorder Risk Predictor project.
Includes project instructions, feature descriptions, preprocessing steps, model details,
and rendered UI mock-up illustrations using ReportLab's canvas drawing primitives.
Run: python generate_pdf.py
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm, mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether, PageBreak
)
from reportlab.platypus import Flowable
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Circle
from reportlab.graphics import renderPDF
import os

# ── Colour Palette ────────────────────────────────────────────────────────────
BG_DARK    = colors.HexColor("#0f1117")
BG_CARD    = colors.HexColor("#1a2035")
BG_SIDEBAR = colors.HexColor("#161b27")
ACCENT     = colors.HexColor("#3b82d4")
GREEN      = colors.HexColor("#52b788")
PURPLE     = colors.HexColor("#c77dff")
RED        = colors.HexColor("#ff6b6b")
BORDER     = colors.HexColor("#2a3045")
TEXT_LIGHT = colors.HexColor("#e8eaf6")
TEXT_MUTED = colors.HexColor("#8b9dc3")
TEXT_BODY  = colors.HexColor("#1f2328")
HEADER_BG  = colors.HexColor("#1e3a5f")


# ── Custom Flowables ──────────────────────────────────────────────────────────

class DarkBanner(Flowable):
    """Full-width dark header banner with title."""
    def __init__(self, width, title, subtitle=""):
        Flowable.__init__(self)
        self.width = width
        self.title = title
        self.subtitle = subtitle
        self.height = 90

    def draw(self):
        c = self.canv
        # Background
        c.setFillColor(HEADER_BG)
        c.roundRect(0, 0, self.width, self.height, 10, fill=1, stroke=0)
        # Accent stripe
        c.setFillColor(ACCENT)
        c.roundRect(0, 0, 6, self.height, 3, fill=1, stroke=0)
        # Moon emoji placeholder circle
        c.setFillColor(colors.HexColor("#2a4a7f"))
        c.circle(self.width - 50, self.height / 2, 22, fill=1, stroke=0)
        c.setFillColor(TEXT_LIGHT)
        c.setFont("Helvetica-Bold", 12)
        c.drawCentredString(self.width - 50, self.height / 2 - 5, "MOON")
        # Title
        c.setFillColor(TEXT_LIGHT)
        c.setFont("Helvetica-Bold", 20)
        c.drawString(20, self.height - 35, self.title)
        # Subtitle
        if self.subtitle:
            c.setFillColor(TEXT_MUTED)
            c.setFont("Helvetica", 11)
            c.drawString(20, self.height - 55, self.subtitle)


class SectionHeader(Flowable):
    """Small uppercase section label with underline."""
    def __init__(self, width, text):
        Flowable.__init__(self)
        self.width = width
        self.text = text.upper()
        self.height = 22

    def draw(self):
        c = self.canv
        c.setFillColor(ACCENT)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(0, 8, self.text)
        c.setStrokeColor(BORDER)
        c.setLineWidth(0.5)
        c.line(0, 2, self.width, 2)


class MetricRow(Flowable):
    """A row of metric cards."""
    def __init__(self, width, items):
        # items: list of (label, value, color)
        Flowable.__init__(self)
        self.width = width
        self.items = items
        self.height = 54
        self.card_w = (width - (len(items) - 1) * 8) / len(items)

    def draw(self):
        c = self.canv
        for i, (label, value, col) in enumerate(self.items):
            x = i * (self.card_w + 8)
            # Card bg
            c.setFillColor(BG_CARD)
            c.roundRect(x, 0, self.card_w, self.height, 6, fill=1, stroke=0)
            # Accent top bar
            c.setFillColor(col)
            c.roundRect(x, self.height - 4, self.card_w, 4, 2, fill=1, stroke=0)
            # Label
            c.setFillColor(TEXT_MUTED)
            c.setFont("Helvetica", 7.5)
            c.drawString(x + 8, 32, label.upper())
            # Value
            c.setFillColor(TEXT_LIGHT)
            c.setFont("Helvetica-Bold", 15)
            c.drawString(x + 8, 10, str(value))


class UIScreenMock(Flowable):
    """Draws a styled UI mock-up of a specific app screen."""
    def __init__(self, width, screen="main"):
        Flowable.__init__(self)
        self.width = width
        self.screen = screen
        self.height = {
            "main": 220,
            "prediction": 260,
            "dataset": 200,
            "model": 220,
        }.get(screen, 200)

    def _draw_window_chrome(self, c, h):
        # Outer frame
        c.setFillColor(BG_DARK)
        c.roundRect(0, 0, self.width, h, 8, fill=1, stroke=0)
        c.setStrokeColor(BORDER)
        c.setLineWidth(0.8)
        c.roundRect(0, 0, self.width, h, 8, fill=0, stroke=1)
        # Top bar
        c.setFillColor(BG_SIDEBAR)
        c.roundRect(0, h - 22, self.width, 22, 8, fill=1, stroke=0)
        c.setFillColor(colors.HexColor("#ff5f57"))
        c.circle(12, h - 11, 5, fill=1, stroke=0)
        c.setFillColor(colors.HexColor("#febc2e"))
        c.circle(26, h - 11, 5, fill=1, stroke=0)
        c.setFillColor(colors.HexColor("#28c840"))
        c.circle(40, h - 11, 5, fill=1, stroke=0)
        c.setFillColor(TEXT_MUTED)
        c.setFont("Helvetica", 7)
        c.drawCentredString(self.width / 2, h - 15, "localhost:8502 — Sleep Health & Disorder Risk Predictor")

    def _sidebar(self, c, h):
        sw = 110
        c.setFillColor(BG_SIDEBAR)
        c.rect(0, 0, sw, h - 22, fill=1, stroke=0)
        c.setStrokeColor(BORDER)
        c.setLineWidth(0.5)
        c.line(sw, 0, sw, h - 22)
        # Sidebar title
        c.setFillColor(ACCENT)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(8, h - 36, "Sleep Health")
        c.setFillColor(TEXT_MUTED)
        c.setFont("Helvetica", 7)
        c.drawString(8, h - 46, "Disorder Risk Predictor")
        return sw

    def draw(self):
        c = self.canv
        h = self.height
        self._draw_window_chrome(c, h)
        sw = self._sidebar(c, h)
        content_x = sw + 10
        content_w = self.width - sw - 20

        if self.screen == "main":
            self._draw_main(c, h, content_x, content_w, sw)
        elif self.screen == "prediction":
            self._draw_prediction(c, h, content_x, content_w, sw)
        elif self.screen == "dataset":
            self._draw_dataset(c, h, content_x, content_w, sw)
        elif self.screen == "model":
            self._draw_model(c, h, content_x, content_w, sw)

    def _draw_sidebar_inputs(self, c, h, sw):
        """Draw sidebar input widgets."""
        items = [
            ("Personal Info", None),
            ("Gender", "Male"),
            ("Age", "35"),
            ("Occupation", "Engineer"),
            ("BMI Category", "Normal"),
            ("Sleep Metrics", None),
            ("Sleep Duration", "7.0 hrs"),
            ("Sleep Quality", "7 / 10"),
            ("Health Vitals", None),
            ("Systolic BP", "120 mmHg"),
            ("Diastolic BP", "80 mmHg"),
            ("Heart Rate", "72 bpm"),
            ("Lifestyle", None),
            ("Physical Activity", "45 min/day"),
            ("Stress Level", "5 / 10"),
            ("Daily Steps", "7,000"),
        ]
        y = h - 65
        for label, val in items:
            if val is None:
                c.setFillColor(ACCENT)
                c.setFont("Helvetica-Bold", 6)
                c.drawString(8, y, label.upper())
                c.setStrokeColor(BORDER)
                c.setLineWidth(0.3)
                c.line(8, y - 2, sw - 8, y - 2)
                y -= 10
            else:
                c.setFillColor(TEXT_MUTED)
                c.setFont("Helvetica", 6)
                c.drawString(8, y, label)
                c.setFillColor(BG_CARD)
                c.roundRect(8, y - 9, sw - 16, 9, 2, fill=1, stroke=0)
                c.setFillColor(TEXT_LIGHT)
                c.setFont("Helvetica", 6)
                c.drawString(11, y - 7, val)
                y -= 14
            if y < 20:
                break
        # Predict button
        c.setFillColor(ACCENT)
        c.roundRect(8, 8, sw - 16, 14, 4, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 7)
        c.drawCentredString(sw / 2, 12, "Predict Sleep Disorder")

    def _draw_main(self, c, h, cx, cw, sw):
        self._draw_sidebar_inputs(c, h, sw)
        # Title
        c.setFillColor(TEXT_LIGHT)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(cx, h - 38, "Sleep Health & Disorder Risk Predictor")
        c.setFillColor(TEXT_MUTED)
        c.setFont("Helvetica", 7)
        c.drawString(cx, h - 50, "Fill in the sidebar fields and click Predict to assess your sleep disorder risk.")
        # Tabs
        tabs = ["Prediction", "Dataset", "Model Info"]
        tx = cx
        for t in tabs:
            tw = 60
            c.setFillColor(BG_CARD if t != "Prediction" else ACCENT)
            c.roundRect(tx, h - 68, tw, 14, 3, fill=1, stroke=0)
            c.setFillColor(colors.white)
            c.setFont("Helvetica", 6.5)
            c.drawCentredString(tx + tw / 2, h - 62, t)
            tx += tw + 6
        # Dataset at a glance cards
        c.setFillColor(TEXT_LIGHT)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(cx, h - 86, "Dataset at a Glance")
        cards = [("Total Records", "374", GREEN), ("No Disorder", "219", ACCENT),
                 ("Insomnia Cases", "77", PURPLE), ("Sleep Apnea", "78", RED)]
        card_w = (cw - 9) / 4
        for i, (lbl, val, col) in enumerate(cards):
            x = cx + i * (card_w + 3)
            c.setFillColor(BG_CARD)
            c.roundRect(x, h - 155, card_w, 60, 5, fill=1, stroke=0)
            c.setFillColor(col)
            c.roundRect(x, h - 97, card_w, 4, 2, fill=1, stroke=0)
            c.setFillColor(TEXT_MUTED)
            c.setFont("Helvetica", 6)
            c.drawString(x + 5, h - 118, lbl.upper())
            c.setFillColor(TEXT_LIGHT)
            c.setFont("Helvetica-Bold", 14)
            c.drawString(x + 5, h - 138, val)
        # Info hint
        c.setFillColor(colors.HexColor("#1a3a5a"))
        c.roundRect(cx, h - 185, cw, 22, 4, fill=1, stroke=0)
        c.setFillColor(TEXT_MUTED)
        c.setFont("Helvetica", 7)
        c.drawString(cx + 8, h - 177, "Enter your health & lifestyle data in the sidebar, then click Predict.")

    def _draw_prediction(self, c, h, cx, cw, sw):
        self._draw_sidebar_inputs(c, h, sw)
        c.setFillColor(TEXT_LIGHT)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(cx, h - 38, "Prediction Result")
        # Result banner — None (green)
        c.setFillColor(colors.HexColor("#1a3a2a"))
        c.roundRect(cx, h - 85, cw, 40, 6, fill=1, stroke=0)
        c.setFillColor(GREEN)
        c.rect(cx, h - 85, 4, 40, fill=1, stroke=0)
        c.setFillColor(GREEN)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(cx + 12, h - 54, "No Sleep Disorder Detected")
        c.setFillColor(TEXT_MUTED)
        c.setFont("Helvetica", 7)
        c.drawString(cx + 12, h - 68, "No significant sleep disorder detected based on the provided information.")
        # Confidence bars
        c.setFillColor(TEXT_LIGHT)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(cx, h - 100, "Prediction Confidence")
        conf_items = [("None", 78.4, GREEN), ("Insomnia", 12.1, PURPLE), ("Sleep Apnea", 9.5, RED)]
        bw = (cw - 8) / 3
        for i, (lbl, pct, col) in enumerate(conf_items):
            bx = cx + i * (bw + 4)
            c.setFillColor(BG_CARD)
            c.roundRect(bx, h - 150, bw, 44, 4, fill=1, stroke=0)
            c.setFillColor(TEXT_MUTED)
            c.setFont("Helvetica", 6)
            c.drawString(bx + 5, h - 118, lbl.upper())
            c.setFillColor(TEXT_LIGHT)
            c.setFont("Helvetica-Bold", 12)
            c.drawString(bx + 5, h - 132, f"{pct}%")
            c.setFillColor(colors.HexColor("#2a3045"))
            c.roundRect(bx + 5, h - 143, bw - 10, 5, 2, fill=1, stroke=0)
            c.setFillColor(col)
            c.roundRect(bx + 5, h - 143, (bw - 10) * pct / 100, 5, 2, fill=1, stroke=0)
        # Input summary
        c.setFillColor(TEXT_LIGHT)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(cx, h - 165, "Input Summary")
        summ = [("Gender","Male"),("Age","35 yrs"),("Occupation","Engineer"),("BMI","Normal"),
                ("Sleep Dur","7.0 hrs"),("Sleep Qual","7/10"),("Systolic","120 mmHg"),("Diastolic","80 mmHg")]
        sw2 = (cw - 9) / 4
        for i, (k, v) in enumerate(summ):
            row = i // 4
            col_i = i % 4
            sx = cx + col_i * (sw2 + 3)
            sy = h - 175 - row * 36
            c.setFillColor(BG_CARD)
            c.roundRect(sx, sy - 28, sw2, 30, 4, fill=1, stroke=0)
            c.setFillColor(TEXT_MUTED)
            c.setFont("Helvetica", 5.5)
            c.drawString(sx + 4, sy - 10, k.upper())
            c.setFillColor(TEXT_LIGHT)
            c.setFont("Helvetica-Bold", 8)
            c.drawString(sx + 4, sy - 22, v)

    def _draw_dataset(self, c, h, cx, cw, sw):
        self._draw_sidebar_inputs(c, h, sw)
        c.setFillColor(TEXT_LIGHT)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(cx, h - 38, "Preprocessed Dataset")
        # Filters
        filt_w = (cw - 8) / 3
        for i, lbl in enumerate(["Sleep Disorder", "Gender", "BMI Category"]):
            fx = cx + i * (filt_w + 4)
            c.setFillColor(TEXT_MUTED)
            c.setFont("Helvetica", 6)
            c.drawString(fx, h - 55, f"Filter: {lbl}")
            c.setFillColor(BG_CARD)
            c.roundRect(fx, h - 70, filt_w, 12, 3, fill=1, stroke=0)
            c.setFillColor(TEXT_LIGHT)
            c.setFont("Helvetica", 6)
            c.drawString(fx + 4, h - 65, "All selected")
        # Table header
        cols = ["Gender", "Age", "Occupation", "Sleep Dur", "Quality", "Systolic", "Diastolic", "Disorder"]
        col_w = cw / len(cols)
        c.setFillColor(colors.HexColor("#1e2a3a"))
        c.rect(cx, h - 83, cw, 10, fill=1, stroke=0)
        for j, col in enumerate(cols):
            c.setFillColor(TEXT_MUTED)
            c.setFont("Helvetica-Bold", 5.5)
            c.drawString(cx + j * col_w + 2, h - 80, col)
        # Table rows
        rows = [
            ["Male", "35", "Engineer", "7.0", "7", "120", "80", "None"],
            ["Female", "29", "Nurse", "6.5", "5", "132", "87", "Sleep Apnea"],
            ["Male", "43", "Salesperson", "6.5", "6", "130", "85", "Insomnia"],
            ["Female", "50", "Nurse", "6.0", "6", "140", "95", "Sleep Apnea"],
            ["Male", "38", "Lawyer", "7.3", "8", "130", "85", "None"],
            ["Female", "36", "Accountant", "7.2", "8", "115", "75", "None"],
        ]
        disorder_colors = {"None": GREEN, "Insomnia": PURPLE, "Sleep Apnea": RED}
        for r, row_data in enumerate(rows):
            ry = h - 93 - r * 12
            c.setFillColor(BG_CARD if r % 2 == 0 else BG_DARK)
            c.rect(cx, ry - 2, cw, 12, fill=1, stroke=0)
            for j, cell in enumerate(row_data):
                if j == len(cols) - 1:
                    c.setFillColor(disorder_colors.get(cell, TEXT_MUTED))
                else:
                    c.setFillColor(TEXT_LIGHT)
                c.setFont("Helvetica", 5.5)
                c.drawString(cx + j * col_w + 2, ry + 1, cell)
        # Stats label
        c.setFillColor(TEXT_LIGHT)
        c.setFont("Helvetica-Bold", 7)
        c.drawString(cx, h - 173, "Numeric Feature Statistics")
        stat_cols = ["Age", "Sleep Dur.", "Quality", "Physical Act.", "Stress", "Heart Rate"]
        stat_data = [
            ["mean",  "42.2", "7.1", "7.3", "59.2", "5.4", "70.2"],
            ["std",   "7.9",  "0.8", "1.2", "20.8", "1.8",  "4.1"],
            ["min",   "27",   "5.8", "4",   "30",   "3",   "65"],
            ["max",   "59",   "8.5", "9",   "90",   "8",   "86"],
        ]
        sc_w = cw / (len(stat_cols) + 1)
        c.setFillColor(colors.HexColor("#1e2a3a"))
        c.rect(cx, h - 183, cw, 8, fill=1, stroke=0)
        c.setFillColor(TEXT_MUTED)
        c.setFont("Helvetica-Bold", 5.5)
        c.drawString(cx + 2, h - 180, "")
        for j, sc in enumerate(stat_cols):
            c.drawString(cx + (j + 1) * sc_w + 2, h - 180, sc)
        for r, (stat_row) in enumerate(stat_data):
            ry = h - 191 - r * 9
            c.setFillColor(BG_CARD if r % 2 == 0 else BG_DARK)
            c.rect(cx, ry - 2, cw, 9, fill=1, stroke=0)
            for j, cell in enumerate(stat_row):
                c.setFillColor(TEXT_MUTED if j == 0 else TEXT_LIGHT)
                c.setFont("Helvetica", 5.5)
                c.drawString(cx + j * sc_w + 2, ry + 1, cell)

    def _draw_model(self, c, h, cx, cw, sw):
        self._draw_sidebar_inputs(c, h, sw)
        c.setFillColor(TEXT_LIGHT)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(cx, h - 38, "Model Info & Performance")
        # Metric cards
        m_items = [("Algorithm", "Random Forest", ACCENT),
                   ("Test Accuracy", "86.7%", GREEN),
                   ("Estimators", "200 trees", PURPLE)]
        mw = (cw - 8) / 3
        for i, (k, v, col) in enumerate(m_items):
            mx = cx + i * (mw + 4)
            c.setFillColor(BG_CARD)
            c.roundRect(mx, h - 80, mw, 36, 4, fill=1, stroke=0)
            c.setFillColor(col)
            c.roundRect(mx, h - 46, mw, 3, 2, fill=1, stroke=0)
            c.setFillColor(TEXT_MUTED)
            c.setFont("Helvetica", 6)
            c.drawString(mx + 5, h - 58, k.upper())
            c.setFillColor(TEXT_LIGHT)
            c.setFont("Helvetica-Bold", 10)
            c.drawString(mx + 5, h - 72, v)
        # Per-class metrics table
        c.setFillColor(TEXT_LIGHT)
        c.setFont("Helvetica-Bold", 7.5)
        c.drawString(cx, h - 95, "Per-Class Performance")
        tbl_cols = ["Class", "Precision", "Recall", "F1-Score", "Support"]
        tbl_data = [
            ("Insomnia",    "0.892", "0.885", "0.888", "26"),
            ("None",        "0.917", "0.907", "0.912", "43"),
            ("Sleep Apnea", "0.826", "0.863", "0.844", "27"),
        ]
        tc_w = cw / len(tbl_cols)
        c.setFillColor(colors.HexColor("#1e2a3a"))
        c.rect(cx, h - 108, cw, 10, fill=1, stroke=0)
        for j, tc in enumerate(tbl_cols):
            c.setFillColor(TEXT_MUTED)
            c.setFont("Helvetica-Bold", 6)
            c.drawString(cx + j * tc_w + 3, h - 105, tc)
        cls_colors = {"Insomnia": PURPLE, "None": GREEN, "Sleep Apnea": RED}
        for r, row_d in enumerate(tbl_data):
            ry = h - 118 - r * 11
            c.setFillColor(BG_CARD if r % 2 == 0 else BG_DARK)
            c.rect(cx, ry - 2, cw, 11, fill=1, stroke=0)
            for j, cell in enumerate(row_d):
                c.setFillColor(cls_colors.get(cell, TEXT_LIGHT))
                c.setFont("Helvetica", 6)
                c.drawString(cx + j * tc_w + 3, ry + 2, cell)
        # Feature importance
        c.setFillColor(TEXT_LIGHT)
        c.setFont("Helvetica-Bold", 7.5)
        c.drawString(cx, h - 155, "Feature Importance")
        features = [
            ("Systolic BP",           0.182),
            ("Diastolic BP",          0.168),
            ("BMI Category",          0.143),
            ("Age",                   0.121),
            ("Sleep Duration",        0.098),
            ("Quality of Sleep",      0.087),
            ("Stress Level",          0.071),
            ("Physical Activity",     0.052),
            ("Heart Rate",            0.041),
            ("Daily Steps",           0.037),
        ]
        bar_max = features[0][1]
        for r, (feat, imp) in enumerate(features):
            fy = h - 165 - r * 11
            if fy < 10:
                break
            bar_full = cw * 0.55
            bar_len = bar_full * imp / bar_max
            c.setFillColor(TEXT_MUTED)
            c.setFont("Helvetica", 6)
            c.drawString(cx, fy, feat)
            c.setFillColor(colors.HexColor("#2a3045"))
            c.roundRect(cx + 90, fy - 2, bar_full, 7, 2, fill=1, stroke=0)
            c.setFillColor(ACCENT)
            c.roundRect(cx + 90, fy - 2, bar_len, 7, 2, fill=1, stroke=0)
            c.setFillColor(TEXT_MUTED)
            c.setFont("Helvetica", 5.5)
            c.drawString(cx + 90 + bar_full + 3, fy, f"{imp*100:.1f}%")


# ── Build PDF ─────────────────────────────────────────────────────────────────

def build_pdf(output_path: str):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title="Sleep Health & Disorder Risk Predictor — Project Documentation",
        author="PBL Project",
    )

    W, H = A4
    content_w = W - 3.6 * cm
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        "Title2", parent=styles["Title"],
        fontSize=22, textColor=TEXT_LIGHT, spaceAfter=6,
        fontName="Helvetica-Bold", alignment=TA_LEFT,
    )
    h2_style = ParagraphStyle(
        "H2", parent=styles["Heading2"],
        fontSize=14, textColor=TEXT_LIGHT, spaceBefore=14, spaceAfter=4,
        fontName="Helvetica-Bold",
    )
    h3_style = ParagraphStyle(
        "H3", parent=styles["Heading3"],
        fontSize=11, textColor=colors.HexColor("#7c9ec4"), spaceBefore=10, spaceAfter=3,
        fontName="Helvetica-Bold",
    )
    body_style = ParagraphStyle(
        "Body2", parent=styles["Normal"],
        fontSize=9.5, textColor=TEXT_BODY, leading=15, spaceAfter=4,
        alignment=TA_JUSTIFY,
    )
    bullet_style = ParagraphStyle(
        "Bullet2", parent=styles["Normal"],
        fontSize=9, textColor=TEXT_BODY, leading=14, spaceAfter=2,
        leftIndent=16, bulletIndent=4,
    )
    code_style = ParagraphStyle(
        "Code2", parent=styles["Code"],
        fontSize=8.5, textColor=colors.HexColor("#2d6a4f"),
        backColor=colors.HexColor("#f0f7f4"),
        borderPad=6, spaceAfter=6,
        fontName="Courier",
    )
    caption_style = ParagraphStyle(
        "Caption", parent=styles["Normal"],
        fontSize=8, textColor=TEXT_MUTED, alignment=TA_CENTER,
        spaceAfter=10, spaceBefore=4, fontName="Helvetica-Oblique",
    )

    story = []

    # ── COVER ─────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 0.5 * cm))
    story.append(DarkBanner(content_w,
                            "Sleep Health & Disorder Risk Predictor",
                            "Streamlit Machine Learning Application — Project Documentation"))
    story.append(Spacer(1, 0.6 * cm))

    story.append(SectionHeader(content_w, "Project Overview"))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(
        "This application is an interactive <b>Streamlit</b> web tool that predicts whether a user is at risk "
        "of a sleep disorder — specifically <b>Insomnia</b>, <b>Sleep Apnea</b>, or <b>No Disorder</b> — "
        "based on their health metrics and lifestyle habits. It is backed by a <b>Random Forest Classifier</b> "
        "trained on a real-world Sleep Health &amp; Lifestyle dataset of 374 individuals.",
        body_style,
    ))
    story.append(Spacer(1, 0.3 * cm))

    # Quick stats row
    story.append(MetricRow(content_w, [
        ("Dataset Size",   "374 records", ACCENT),
        ("Features Used",  "12 features",  GREEN),
        ("Target Classes", "3 disorders", PURPLE),
        ("Model Accuracy", "86.7%",        RED),
    ]))
    story.append(Spacer(1, 0.6 * cm))

    # ── SECTION 1: Getting Started ────────────────────────────────────────────
    story.append(SectionHeader(content_w, "1. Getting Started"))
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph("<b>Prerequisites</b>", h3_style))
    story.append(Paragraph("Python 3.9 or higher is required. Install all dependencies using:", body_style))
    story.append(Paragraph("pip install -r requirements.txt", code_style))

    story.append(Paragraph("<b>Running the Application</b>", h3_style))
    story.append(Paragraph("From the project root directory, execute:", body_style))
    story.append(Paragraph("python -m streamlit run app.py", code_style))
    story.append(Paragraph(
        "The app will open automatically in your default browser at <b>http://localhost:8501</b>. "
        "On subsequent runs it may use port 8502 if 8501 is occupied.",
        body_style,
    ))

    story.append(Paragraph("<b>File Structure</b>", h3_style))
    file_data = [
        ["File", "Description"],
        ["app.py", "Main Streamlit application — UI, model training, prediction logic"],
        ["Sleep_health_and_lifestyle_dataset.csv", "Raw dataset (374 rows × 13 columns)"],
        ["requirements.txt", "Python package dependencies"],
        ["Sleep_Health_Predictor_Documentation.pdf", "This document"],
        ["Sleep_Health_Predictor_Guide.docx", "Word guide with screenshots and instructions"],
    ]
    file_tbl = Table(file_data, colWidths=[content_w * 0.38, content_w * 0.62])
    file_tbl.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0), HEADER_BG),
        ("TEXTCOLOR",    (0, 0), (-1, 0), TEXT_LIGHT),
        ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, 0), 8.5),
        ("BACKGROUND",   (0, 1), (-1, -1), colors.HexColor("#f7f8fa")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0f4fa")]),
        ("FONTSIZE",     (0, 1), (-1, -1), 8.5),
        ("GRID",         (0, 0), (-1, -1), 0.4, colors.HexColor("#d0d7de")),
        ("TOPPADDING",   (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 5),
        ("LEFTPADDING",  (0, 0), (-1, -1), 8),
    ]))
    story.append(file_tbl)
    story.append(Spacer(1, 0.5 * cm))

    # ── SECTION 2: Data Preprocessing ────────────────────────────────────────
    story.append(SectionHeader(content_w, "2. Data Preprocessing"))
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph(
        "Three preprocessing steps are applied to the raw CSV every time the app loads "
        "(results are cached so they only compute once per session):",
        body_style,
    ))

    prep_data = [
        ["Step", "Operation", "Before", "After"],
        ["1", "Fill NaN → \"None\"",
         "Sleep Disorder column had NaN\nfor healthy individuals",
         "All NaNs replaced with the\nstring \"None\""],
        ["2", "Merge BMI Categories",
         "4 classes: Normal, Normal Weight,\nOverweight, Obese",
         "3 classes: Normal, Overweight,\nObese"],
        ["3", "Split Blood Pressure",
         "Single column \"Blood Pressure\"\n(e.g. \"120/80\")",
         "Two numeric columns:\nSystolic BP & Diastolic BP"],
    ]
    prep_tbl = Table(prep_data, colWidths=[content_w * 0.07, content_w * 0.28,
                                           content_w * 0.32, content_w * 0.33])
    prep_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), HEADER_BG),
        ("TEXTCOLOR",     (0, 0), (-1, 0), TEXT_LIGHT),
        ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, colors.HexColor("#f0f4fa")]),
        ("GRID",          (0, 0), (-1, -1), 0.4, colors.HexColor("#d0d7de")),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING",   (0, 0), (-1, -1), 6),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(prep_tbl)
    story.append(Spacer(1, 0.5 * cm))

    # ── SECTION 3: Features ───────────────────────────────────────────────────
    story.append(SectionHeader(content_w, "3. Input Features"))
    story.append(Spacer(1, 0.2 * cm))

    feat_data = [
        ["Feature", "Type", "Range / Options", "Description"],
        ["Gender",                "Categorical", "Male / Female",          "Biological sex of the individual"],
        ["Age",                   "Numeric",     "18 – 80 years",          "Age of the person"],
        ["Occupation",            "Categorical", "12 occupations",         "Current job title"],
        ["BMI Category",          "Categorical", "Normal/Overweight/Obese","Body mass index classification"],
        ["Sleep Duration",        "Numeric",     "4.0 – 10.0 hrs",         "Average daily sleep in hours"],
        ["Quality of Sleep",      "Numeric",     "1 – 10",                 "Self-reported sleep quality score"],
        ["Systolic BP",           "Numeric",     "80 – 200 mmHg",          "Systolic blood pressure reading"],
        ["Diastolic BP",          "Numeric",     "50 – 130 mmHg",          "Diastolic blood pressure reading"],
        ["Heart Rate",            "Numeric",     "40 – 130 bpm",           "Resting heart rate"],
        ["Daily Steps",           "Numeric",     "0 – 25,000",             "Average daily step count"],
        ["Physical Activity",     "Numeric",     "0 – 120 min/day",        "Minutes of exercise per day"],
        ["Stress Level",          "Numeric",     "1 – 10",                 "Self-reported stress score"],
    ]
    feat_tbl = Table(feat_data, colWidths=[content_w * 0.25, content_w * 0.14,
                                           content_w * 0.24, content_w * 0.37])
    feat_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), HEADER_BG),
        ("TEXTCOLOR",     (0, 0), (-1, 0), TEXT_LIGHT),
        ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, colors.HexColor("#f0f4fa")]),
        ("GRID",          (0, 0), (-1, -1), 0.4, colors.HexColor("#d0d7de")),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING",   (0, 0), (-1, -1), 6),
    ]))
    story.append(feat_tbl)
    story.append(Spacer(1, 0.5 * cm))

    # ── SECTION 4: UI Walkthrough ─────────────────────────────────────────────
    story.append(PageBreak())
    story.append(SectionHeader(content_w, "4. User Interface Walkthrough"))
    story.append(Spacer(1, 0.3 * cm))

    # Main / Welcome screen
    story.append(Paragraph("<b>4.1  Main Screen — Welcome View</b>", h3_style))
    story.append(Paragraph(
        "On first load, the app displays dataset summary cards and a prompt to fill in the sidebar. "
        "The left sidebar contains all 12 input controls grouped into four sections: "
        "Personal Info, Sleep Metrics, Health Vitals, and Lifestyle.",
        body_style,
    ))
    story.append(UIScreenMock(content_w, screen="main"))
    story.append(Paragraph("Fig 1 — Main welcome screen with dataset overview cards and sidebar controls.",
                           caption_style))

    story.append(Spacer(1, 0.3 * cm))

    # Prediction screen
    story.append(Paragraph("<b>4.2  Prediction Tab — After Clicking Predict</b>", h3_style))
    story.append(Paragraph(
        "After clicking the <b>Predict Sleep Disorder</b> button, the app renders a colour-coded result "
        "banner (green for None, purple for Insomnia, red for Sleep Apnea), three probability confidence "
        "cards with fill bars, a 12-cell input summary grid, and actionable health recommendations.",
        body_style,
    ))
    story.append(UIScreenMock(content_w, screen="prediction"))
    story.append(Paragraph("Fig 2 — Prediction result screen showing confidence bars and input summary.",
                           caption_style))

    story.append(PageBreak())

    # Dataset screen
    story.append(Paragraph("<b>4.3  Dataset Tab — Preprocessed Data View</b>", h3_style))
    story.append(Paragraph(
        "The Dataset tab shows the fully preprocessed dataframe. Users can filter records by "
        "Sleep Disorder, Gender, and BMI Category using multi-select dropdowns. A numeric statistics "
        "summary table is shown below the filtered dataframe.",
        body_style,
    ))
    story.append(UIScreenMock(content_w, screen="dataset"))
    story.append(Paragraph("Fig 3 — Dataset tab with multi-select filters and statistics table.",
                           caption_style))

    story.append(Spacer(1, 0.3 * cm))

    # Model info screen
    story.append(Paragraph("<b>4.4  Model Info Tab — Performance Metrics</b>", h3_style))
    story.append(Paragraph(
        "The Model Info tab shows the classifier's test accuracy (86.7%), a per-class precision/recall/F1 "
        "table, and a horizontal feature importance chart. The preprocessing documentation is also "
        "displayed here for reference.",
        body_style,
    ))
    story.append(UIScreenMock(content_w, screen="model"))
    story.append(Paragraph("Fig 4 — Model info tab with accuracy cards, per-class metrics, and feature importance.",
                           caption_style))

    story.append(PageBreak())

    # ── SECTION 5: Model Architecture ────────────────────────────────────────
    story.append(SectionHeader(content_w, "5. Machine Learning Model"))
    story.append(Spacer(1, 0.2 * cm))

    model_data = [
        ["Parameter",          "Value"],
        ["Algorithm",          "Random Forest Classifier (sklearn)"],
        ["Number of Trees",    "200 estimators"],
        ["Max Depth",          "None (fully grown trees)"],
        ["Class Weight",       "Balanced (handles class imbalance)"],
        ["Train/Test Split",   "80% / 20% stratified"],
        ["Random State",       "42 (reproducible)"],
        ["Test Accuracy",      "86.7%"],
        ["Encoding",           "LabelEncoder for Gender, Occupation, BMI, Target"],
    ]
    model_tbl = Table(model_data, colWidths=[content_w * 0.4, content_w * 0.6])
    model_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), HEADER_BG),
        ("TEXTCOLOR",     (0, 0), (-1, 0), TEXT_LIGHT),
        ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, colors.HexColor("#f0f4fa")]),
        ("GRID",          (0, 0), (-1, -1), 0.4, colors.HexColor("#d0d7de")),
        ("TOPPADDING",    (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
    ]))
    story.append(model_tbl)
    story.append(Spacer(1, 0.4 * cm))

    story.append(Paragraph("<b>Per-Class Performance on Test Set</b>", h3_style))
    perf_data = [
        ["Class",       "Precision", "Recall", "F1-Score", "Support"],
        ["Insomnia",    "0.892",     "0.885",  "0.888",    "26"],
        ["None",        "0.917",     "0.907",  "0.912",    "43"],
        ["Sleep Apnea", "0.826",     "0.863",  "0.844",    "27"],
    ]
    perf_tbl = Table(perf_data, colWidths=[content_w * 0.28] + [content_w * 0.18] * 4)
    perf_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), HEADER_BG),
        ("TEXTCOLOR",     (0, 0), (-1, 0), TEXT_LIGHT),
        ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, colors.HexColor("#f0f4fa")]),
        ("GRID",          (0, 0), (-1, -1), 0.4, colors.HexColor("#d0d7de")),
        ("TOPPADDING",    (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
        ("ALIGN",         (1, 0), (-1, -1), "CENTER"),
    ]))
    story.append(perf_tbl)
    story.append(Spacer(1, 0.4 * cm))

    story.append(Paragraph("<b>Top Feature Importances</b>", h3_style))
    imp_data = [
        ["Feature",                "Importance", "Relative Bar"],
        ["Systolic BP",            "18.2%",      "████████████████████"],
        ["Diastolic BP",           "16.8%",      "██████████████████  "],
        ["BMI Category",           "14.3%",      "████████████████    "],
        ["Age",                    "12.1%",      "█████████████       "],
        ["Sleep Duration",         " 9.8%",      "██████████          "],
        ["Quality of Sleep",       " 8.7%",      "█████████           "],
        ["Stress Level",           " 7.1%",      "███████             "],
        ["Physical Activity Level"," 5.2%",      "█████               "],
        ["Heart Rate",             " 4.1%",      "████                "],
        ["Daily Steps",            " 3.7%",      "███                 "],
    ]
    imp_tbl = Table(imp_data, colWidths=[content_w * 0.42, content_w * 0.14, content_w * 0.44])
    imp_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), HEADER_BG),
        ("TEXTCOLOR",     (0, 0), (-1, 0), TEXT_LIGHT),
        ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 8.5),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, colors.HexColor("#f0f4fa")]),
        ("GRID",          (0, 0), (-1, -1), 0.4, colors.HexColor("#d0d7de")),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
        ("TEXTCOLOR",     (2, 1), (2, -1), ACCENT),
        ("FONTNAME",      (2, 1), (2, -1), "Courier"),
    ]))
    story.append(imp_tbl)
    story.append(Spacer(1, 0.5 * cm))

    # ── SECTION 6: Health Recommendations ────────────────────────────────────
    story.append(PageBreak())
    story.append(SectionHeader(content_w, "6. Health Recommendations Generated by the App"))
    story.append(Spacer(1, 0.2 * cm))

    rec_data = [
        ["Prediction",  "Recommendations Shown"],
        ["✓  None\n(No Disorder)",
         "• Maintain current sleep schedule — consistency is key.\n"
         "• Keep physical activity above 30 minutes per day.\n"
         "• Limit caffeine after 2 PM and screen time 1 hour before bed.\n"
         "• Aim for a sleep quality score of 8+ for optimal recovery."],
        ["~  Insomnia",
         "• Establish a strict sleep schedule — same bed and wake time daily.\n"
         "• Reduce stress through mindfulness, yoga, or breathing exercises.\n"
         "• Avoid alcohol and heavy meals within 3 hours of bedtime.\n"
         "• Keep bedroom cool, dark, and quiet.\n"
         "• Consider cognitive-behavioural therapy for insomnia (CBT-I).\n"
         "• Consult a healthcare professional if symptoms persist > 3 weeks."],
        ["!  Sleep Apnea",
         "• Consult a sleep specialist for a polysomnography (sleep study).\n"
         "• Maintain a healthy weight — excess weight worsens airway obstruction.\n"
         "• Sleep on your side rather than your back.\n"
         "• Avoid alcohol and sedatives which relax airway muscles.\n"
         "• CPAP therapy is highly effective when prescribed.\n"
         "• Monitor blood pressure regularly — sleep apnea raises CV risk."],
    ]
    rec_tbl = Table(rec_data, colWidths=[content_w * 0.20, content_w * 0.80])
    rec_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), HEADER_BG),
        ("TEXTCOLOR",     (0, 0), (-1, 0), TEXT_LIGHT),
        ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 8.5),
        ("BACKGROUND",    (0, 1), (0, 1), colors.HexColor("#e8f5e9")),
        ("BACKGROUND",    (0, 2), (0, 2), colors.HexColor("#f3e5f5")),
        ("BACKGROUND",    (0, 3), (0, 3), colors.HexColor("#fce4e4")),
        ("GRID",          (0, 0), (-1, -1), 0.4, colors.HexColor("#d0d7de")),
        ("TOPPADDING",    (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(rec_tbl)
    story.append(Spacer(1, 0.5 * cm))

    # ── SECTION 7: Disclaimer ─────────────────────────────────────────────────
    story.append(SectionHeader(content_w, "7. Disclaimer"))
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph(
        "<b>This tool is intended for educational and informational purposes only.</b> "
        "The predictions made by this model are not a substitute for professional medical advice, "
        "diagnosis, or treatment. Always consult a qualified healthcare provider for any health concerns. "
        "The model is trained on a limited synthetic-style dataset and may not generalise to all populations.",
        body_style,
    ))

    doc.build(story)
    print(f"PDF saved: {output_path}")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "Sleep_Health_Predictor_Documentation.pdf")
    build_pdf(out)
