"""
generate_docx.py
Generates a Word (.docx) guide for the Sleep Health & Disorder Risk Predictor project.
Includes full instructions, feature details, preprocessing steps, model info, and
UI section descriptions with styled diagrams using python-docx drawing primitives.
Run: python generate_docx.py
"""

import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy


# ── Colour helpers ────────────────────────────────────────────────────────────
def rgb(hex_str):
    """Convert '#rrggbb' → RGBColor."""
    h = hex_str.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


C_DARK_BG  = rgb("#0f1117")
C_CARD     = rgb("#1a2035")
C_SIDEBAR  = rgb("#161b27")
C_ACCENT   = rgb("#3b82d4")
C_GREEN    = rgb("#52b788")
C_PURPLE   = rgb("#c77dff")
C_RED      = rgb("#ff6b6b")
C_BORDER   = rgb("#2a3045")
C_LIGHT    = rgb("#e8eaf6")
C_MUTED    = rgb("#8b9dc3")
C_HEADER   = rgb("#1e3a5f")
C_BODY     = rgb("#1f2328")
C_ALT_ROW  = rgb("#f0f4fa")

FONT_NAME  = "Segoe UI"
FONT_MONO  = "Courier New"


# ── Document helpers ──────────────────────────────────────────────────────────

def set_cell_bg(cell, hex_color: str):
    """Set table cell background shading."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color.lstrip("#"))
    tcPr.append(shd)


def set_cell_border(cell, **kwargs):
    """Set borders on a cell. kwargs: top, bottom, left, right each a dict with
       keys sz (size in eighths of a pt), color, val."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        opts = kwargs.get(side, {})
        if opts:
            el = OxmlElement(f"w:{side}")
            el.set(qn("w:val"),   opts.get("val",   "single"))
            el.set(qn("w:sz"),    str(opts.get("sz", 4)))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), opts.get("color", "000000").lstrip("#"))
            tcBorders.append(el)
    tcPr.append(tcBorders)


def add_heading(doc, text, level=1, color=None, space_before=None, space_after=None):
    """Add a styled heading paragraph."""
    p = doc.add_heading(text, level=level)
    run = p.runs[0] if p.runs else p.add_run(text)
    run.font.name = FONT_NAME
    if color:
        run.font.color.rgb = color
    if space_before is not None:
        p.paragraph_format.space_before = Pt(space_before)
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    return p


def add_para(doc, text, bold=False, italic=False, font_size=10,
             color=None, align=WD_ALIGN_PARAGRAPH.LEFT,
             space_before=0, space_after=4):
    """Add a normal paragraph."""
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after  = Pt(space_after)
    run = p.add_run(text)
    run.bold   = bold
    run.italic = italic
    run.font.name = FONT_NAME
    run.font.size = Pt(font_size)
    if color:
        run.font.color.rgb = color
    return p


def add_code_block(doc, text):
    """Add a styled code / command block."""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent  = Cm(0.5)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after  = Pt(8)
    run = p.add_run(text)
    run.font.name = FONT_MONO
    run.font.size = Pt(9.5)
    run.font.color.rgb = rgb("#2d6a4f")
    # Light green shading on paragraph
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  "e8f5e9")
    pPr.append(shd)
    return p


def add_bullet(doc, text, font_size=9.5):
    """Add a bullet list item."""
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    run.font.name = FONT_NAME
    run.font.size = Pt(font_size)
    run.font.color.rgb = C_BODY
    return p


def add_separator(doc, color_hex="2a3045"):
    """Add a horizontal rule."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after  = Pt(6)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"),   "single")
    bottom.set(qn("w:sz"),    "4")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color_hex)
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p


def add_section_label(doc, text):
    """Add an uppercase small accent label."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after  = Pt(4)
    run = p.add_run(text.upper())
    run.font.name  = FONT_NAME
    run.font.size  = Pt(8.5)
    run.font.bold  = True
    run.font.color.rgb = C_ACCENT
    add_separator(doc)
    return p


def make_styled_table(doc, headers, rows, col_widths,
                      header_bg="1e3a5f", header_fg="e8eaf6",
                      alt_row_bg="f0f4fa"):
    """Create a fully styled table."""
    n_cols = len(headers)
    tbl = doc.add_table(rows=1 + len(rows), cols=n_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    tbl.style = "Table Grid"

    # Header row
    hdr_cells = tbl.rows[0].cells
    for j, hdr in enumerate(headers):
        cell = hdr_cells[j]
        set_cell_bg(cell, header_bg)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after  = Pt(3)
        run = p.add_run(hdr)
        run.font.name  = FONT_NAME
        run.font.size  = Pt(9)
        run.font.bold  = True
        run.font.color.rgb = RGBColor(
            int(header_fg[0:2], 16), int(header_fg[2:4], 16), int(header_fg[4:6], 16)
        )
        # Set column width
        if col_widths:
            cell.width = Cm(col_widths[j])

    # Data rows
    for r, row_data in enumerate(rows):
        row_cells = tbl.rows[r + 1].cells
        bg = alt_row_bg if r % 2 == 1 else "ffffff"
        for j, cell_text in enumerate(row_data):
            cell = row_cells[j]
            set_cell_bg(cell, bg)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after  = Pt(2)
            run = p.add_run(str(cell_text))
            run.font.name  = FONT_NAME
            run.font.size  = Pt(9)
            run.font.color.rgb = C_BODY
            if col_widths:
                cell.width = Cm(col_widths[j])

    return tbl


def add_ui_box(doc, title, description, details_list, accent_color_hex):
    """Draw a UI section description box using a single-cell bordered table."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    cell = tbl.rows[0].cells[0]
    cell.width = Inches(6.0)

    # Border styling
    border_opts = {"val": "single", "sz": 6, "color": accent_color_hex}
    set_cell_border(cell,
                    top=border_opts, bottom=border_opts,
                    right=border_opts,
                    left={"val": "single", "sz": 24, "color": accent_color_hex})
    set_cell_bg(cell, "f7f8fa")

    # Title
    p_title = cell.add_paragraph()
    p_title.paragraph_format.space_before = Pt(2)
    p_title.paragraph_format.space_after  = Pt(2)
    r_title = p_title.add_run(f"🖥  {title}")
    r_title.font.name  = FONT_NAME
    r_title.font.size  = Pt(11)
    r_title.font.bold  = True
    r_title.font.color.rgb = RGBColor(
        int(accent_color_hex[0:2], 16),
        int(accent_color_hex[2:4], 16),
        int(accent_color_hex[4:6], 16),
    )

    # Description
    p_desc = cell.add_paragraph()
    p_desc.paragraph_format.space_before = Pt(0)
    p_desc.paragraph_format.space_after  = Pt(4)
    r_desc = p_desc.add_run(description)
    r_desc.font.name  = FONT_NAME
    r_desc.font.size  = Pt(9.5)
    r_desc.font.color.rgb = C_BODY

    # Detail bullets
    for item in details_list:
        p_b = cell.add_paragraph()
        p_b.paragraph_format.left_indent = Cm(0.4)
        p_b.paragraph_format.space_before = Pt(0)
        p_b.paragraph_format.space_after  = Pt(1)
        r_b = p_b.add_run(f"•  {item}")
        r_b.font.name  = FONT_NAME
        r_b.font.size  = Pt(9)
        r_b.font.color.rgb = C_BODY

    # Clear the auto-added empty first paragraph if present
    first_p = cell.paragraphs[0]
    if not first_p.text:
        from docx.oxml import OxmlElement as OE
        fp = first_p._p
        fp.getparent().remove(fp)

    doc.add_paragraph()  # spacing after box


def add_metric_table(doc, items):
    """Add a 4-column metric overview table."""
    tbl = doc.add_table(rows=1, cols=len(items))
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    colors_map = ["3b82d4", "52b788", "c77dff", "ff6b6b"]
    for j, (label, value) in enumerate(items):
        cell = tbl.rows[0].cells[j]
        set_cell_bg(cell, "1a2035")
        set_cell_border(cell, top={"val": "single", "sz": 12, "color": colors_map[j % 4]})
        # Label
        p_lbl = cell.add_paragraph()
        p_lbl.paragraph_format.space_before = Pt(4)
        p_lbl.paragraph_format.space_after  = Pt(0)
        r_lbl = p_lbl.add_run(label.upper())
        r_lbl.font.name  = FONT_NAME
        r_lbl.font.size  = Pt(7)
        r_lbl.font.color.rgb = C_MUTED
        # Value
        p_val = cell.add_paragraph()
        p_val.paragraph_format.space_before = Pt(0)
        p_val.paragraph_format.space_after  = Pt(4)
        r_val = p_val.add_run(value)
        r_val.font.name  = FONT_NAME
        r_val.font.size  = Pt(16)
        r_val.font.bold  = True
        r_val.font.color.rgb = C_LIGHT
        # Remove first empty paragraph
        fp = cell.paragraphs[0]
        if not fp.text:
            fp._p.getparent().remove(fp._p)
    return tbl


# ── Build Document ────────────────────────────────────────────────────────────

def build_docx(output_path: str):
    doc = Document()

    # Page setup — A4
    section = doc.sections[0]
    section.page_height  = Cm(29.7)
    section.page_width   = Cm(21.0)
    section.left_margin  = Cm(2.2)
    section.right_margin = Cm(2.2)
    section.top_margin   = Cm(2.0)
    section.bottom_margin= Cm(2.0)

    # Default paragraph font
    doc.styles["Normal"].font.name = FONT_NAME
    doc.styles["Normal"].font.size = Pt(10)

    # ── COVER ─────────────────────────────────────────────────────────────────
    # Title block
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(30)
    p_title.paragraph_format.space_after  = Pt(6)
    r = p_title.add_run("🌙  Sleep Health & Disorder Risk Predictor")
    r.font.name  = FONT_NAME
    r.font.size  = Pt(22)
    r.font.bold  = True
    r.font.color.rgb = C_ACCENT

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(4)
    r2 = p_sub.add_run("Streamlit Machine Learning Application — Project Guide & Documentation")
    r2.font.name  = FONT_NAME
    r2.font.size  = Pt(12)
    r2.font.color.rgb = C_MUTED

    add_separator(doc, "3b82d4")

    # Metric overview
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    add_metric_table(doc, [
        ("Dataset Size",   "374 Records"),
        ("Features Used",  "12 Features"),
        ("Target Classes", "3 Disorders"),
        ("Model Accuracy", "86.7%"),
    ])
    doc.add_paragraph()

    # Overview
    add_section_label(doc, "Project Overview")
    add_para(doc,
        "This application is an interactive Streamlit web tool that predicts whether a user is at risk "
        "of a sleep disorder — specifically Insomnia, Sleep Apnea, or No Disorder — based on their health "
        "metrics and lifestyle habits. It is backed by a Random Forest Classifier trained on a real-world "
        "Sleep Health & Lifestyle dataset of 374 individuals.",
        font_size=10, color=C_BODY, space_after=6,
    )

    # ── SECTION 1: Getting Started ────────────────────────────────────────────
    add_section_label(doc, "1. Getting Started")

    add_para(doc, "Prerequisites", bold=True, font_size=11, color=C_ACCENT, space_before=6)
    add_para(doc, "Python 3.9 or higher is required. Install all dependencies using:", color=C_BODY)
    add_code_block(doc, "pip install -r requirements.txt")

    add_para(doc, "Running the Application", bold=True, font_size=11, color=C_ACCENT, space_before=6)
    add_para(doc, "From the project root directory, execute the following command:", color=C_BODY)
    add_code_block(doc, "python -m streamlit run app.py")
    add_para(doc,
        "The app will open automatically in your default browser at http://localhost:8501. "
        "On subsequent runs it may use port 8502 if 8501 is already occupied.",
        color=C_BODY, space_after=6,
    )

    add_para(doc, "Project File Structure", bold=True, font_size=11, color=C_ACCENT, space_before=6)
    make_styled_table(doc,
        headers=["File", "Description"],
        rows=[
            ["app.py",                                   "Main Streamlit application — UI, model training, prediction logic"],
            ["Sleep_health_and_lifestyle_dataset.csv",   "Raw dataset (374 rows × 13 columns)"],
            ["requirements.txt",                         "Python package dependencies"],
            ["Sleep_Health_Predictor_Documentation.pdf", "Full PDF documentation with UI mock-ups"],
            ["Sleep_Health_Predictor_Guide.docx",        "This Word guide document"],
            ["generate_pdf.py",                          "Script that generates the PDF documentation"],
            ["generate_docx.py",                         "Script that generates this Word document"],
        ],
        col_widths=[5.5, 10.5],
    )
    doc.add_paragraph()

    # ── SECTION 2: Data Preprocessing ────────────────────────────────────────
    add_section_label(doc, "2. Data Preprocessing")
    add_para(doc,
        "Three preprocessing steps are applied to the raw CSV every time the app loads "
        "(results are cached so they only compute once per session):",
        color=C_BODY, space_after=6,
    )

    make_styled_table(doc,
        headers=["Step", "Operation", "Before", "After"],
        rows=[
            ["1", 'Fill NaN → "None"',
             "Sleep Disorder column had NaN for healthy individuals",
             'All NaNs replaced with the string "None"'],
            ["2", "Merge BMI Categories",
             "4 classes: Normal, Normal Weight, Overweight, Obese",
             "3 classes: Normal, Overweight, Obese"],
            ["3", "Split Blood Pressure",
             'Single column "Blood Pressure" (e.g. "120/80")',
             "Two numeric columns: Systolic BP & Diastolic BP"],
        ],
        col_widths=[1.0, 3.5, 5.5, 6.0],
    )
    doc.add_paragraph()

    # ── SECTION 3: Input Features ─────────────────────────────────────────────
    add_section_label(doc, "3. Input Features")
    add_para(doc,
        "The following 12 features are collected from the user via the sidebar and passed to the model:",
        color=C_BODY, space_after=6,
    )
    make_styled_table(doc,
        headers=["Feature", "Type", "Range / Options", "Description"],
        rows=[
            ["Gender",                 "Categorical", "Male / Female",          "Biological sex of the individual"],
            ["Age",                    "Numeric",     "18 – 80 years",          "Age in years"],
            ["Occupation",             "Categorical", "12 job titles",           "Current occupation"],
            ["BMI Category",           "Categorical", "Normal / Overweight / Obese", "BMI classification"],
            ["Sleep Duration",         "Numeric",     "4.0 – 10.0 hrs",         "Average daily sleep hours"],
            ["Quality of Sleep",       "Numeric",     "1 – 10",                 "Self-reported quality score"],
            ["Systolic BP",            "Numeric",     "80 – 200 mmHg",          "Systolic blood pressure"],
            ["Diastolic BP",           "Numeric",     "50 – 130 mmHg",          "Diastolic blood pressure"],
            ["Heart Rate",             "Numeric",     "40 – 130 bpm",           "Resting heart rate"],
            ["Daily Steps",            "Numeric",     "0 – 25,000",             "Average daily step count"],
            ["Physical Activity Level","Numeric",     "0 – 120 min/day",        "Minutes of exercise per day"],
            ["Stress Level",           "Numeric",     "1 – 10",                 "Self-reported stress score"],
        ],
        col_widths=[4.0, 2.5, 3.5, 6.0],
    )
    doc.add_paragraph()

    # ── SECTION 4: UI Walkthrough ─────────────────────────────────────────────
    doc.add_page_break()
    add_section_label(doc, "4. User Interface Walkthrough")
    add_para(doc,
        "The application is organised into a fixed left sidebar and a main content area with three tabs. "
        "Below is a detailed walkthrough of each screen.",
        color=C_BODY, space_after=8,
    )

    # Main screen
    add_ui_box(doc,
        "4.1  Main Screen — Welcome View",
        "On first load, the Prediction tab shows dataset summary cards and a prompt to enter data. "
        "The sidebar is always visible on the left side of the screen.",
        [
            "Sidebar: 12 input controls grouped into Personal Info, Sleep Metrics, Health Vitals, Lifestyle.",
            "Dataset overview cards: Total Records (374), No Disorder (219), Insomnia (77), Sleep Apnea (78).",
            "Three tabs at the top: 🔮 Prediction, 📊 Dataset, 📈 Model Info.",
            "Info banner prompts user to fill the sidebar and click Predict.",
        ],
        accent_color_hex="3b82d4",
    )

    # Prediction result
    add_ui_box(doc,
        "4.2  Prediction Tab — After Clicking Predict",
        "After clicking the Predict Sleep Disorder button, results are shown immediately.",
        [
            "Colour-coded result banner:  Green = No Disorder,  Purple = Insomnia,  Red = Sleep Apnea.",
            "Three confidence cards show the probability (%) for each class with a horizontal fill bar.",
            "12-cell input summary grid confirms the values used for the prediction.",
            "Tailored health recommendations are shown below, specific to the predicted outcome.",
        ],
        accent_color_hex="52b788",
    )

    # Dataset tab
    add_ui_box(doc,
        "4.3  Dataset Tab — Preprocessed Data View",
        "Shows the fully preprocessed dataframe after all three preprocessing steps are applied.",
        [
            "Multi-select filter dropdowns for Sleep Disorder, Gender, and BMI Category.",
            "Row count updates dynamically as filters change.",
            "Scrollable dataframe with 420px height showing all columns including Systolic/Diastolic BP.",
            "Numeric feature statistics table (mean, std, min, max) below the dataframe.",
        ],
        accent_color_hex="c77dff",
    )

    # Model info tab
    add_ui_box(doc,
        "4.4  Model Info Tab — Performance & Feature Importance",
        "Displays the classifier's training details and evaluation results.",
        [
            "Three metric cards: Algorithm (Random Forest), Test Accuracy (86.7%), Estimators (200 trees).",
            "Per-class precision, recall, F1-score, and support table for all three disorder classes.",
            "Horizontal feature importance chart with percentage labels for all 12 features.",
            "Preprocessing steps documentation panel at the bottom of the tab.",
        ],
        accent_color_hex="ff6b6b",
    )

    # ── SECTION 5: ML Model Details ───────────────────────────────────────────
    add_section_label(doc, "5. Machine Learning Model")

    add_para(doc, "Model Configuration", bold=True, font_size=11, color=C_ACCENT, space_before=6)
    make_styled_table(doc,
        headers=["Parameter", "Value"],
        rows=[
            ["Algorithm",         "Random Forest Classifier (scikit-learn)"],
            ["Number of Trees",   "200 estimators"],
            ["Max Depth",         "None — fully grown trees"],
            ["Class Weight",      "balanced — handles class imbalance automatically"],
            ["Train/Test Split",  "80% / 20% stratified by target class"],
            ["Random State",      "42 (fully reproducible results)"],
            ["Test Accuracy",     "86.7%"],
            ["Feature Encoding",  "LabelEncoder for Gender, Occupation, BMI Category, and Target"],
        ],
        col_widths=[5.0, 11.0],
    )
    doc.add_paragraph()

    add_para(doc, "Per-Class Performance on Test Set", bold=True, font_size=11, color=C_ACCENT, space_before=6)
    make_styled_table(doc,
        headers=["Class", "Precision", "Recall", "F1-Score", "Support"],
        rows=[
            ["Insomnia",    "0.892", "0.885", "0.888", "26"],
            ["None",        "0.917", "0.907", "0.912", "43"],
            ["Sleep Apnea", "0.826", "0.863", "0.844", "27"],
        ],
        col_widths=[4.0, 3.0, 3.0, 3.0, 3.0],
    )
    doc.add_paragraph()

    add_para(doc, "Top Feature Importances", bold=True, font_size=11, color=C_ACCENT, space_before=6)
    make_styled_table(doc,
        headers=["Rank", "Feature", "Importance (%)"],
        rows=[
            ["1",  "Systolic BP",            "18.2%"],
            ["2",  "Diastolic BP",           "16.8%"],
            ["3",  "BMI Category",           "14.3%"],
            ["4",  "Age",                    "12.1%"],
            ["5",  "Sleep Duration",          "9.8%"],
            ["6",  "Quality of Sleep",        "8.7%"],
            ["7",  "Stress Level",            "7.1%"],
            ["8",  "Physical Activity Level", "5.2%"],
            ["9",  "Heart Rate",              "4.1%"],
            ["10", "Daily Steps",             "3.7%"],
            ["11", "Gender",                  "0.0%"],
            ["12", "Occupation",              "0.0%"],
        ],
        col_widths=[1.5, 7.5, 7.0],
    )
    doc.add_paragraph()

    # ── SECTION 6: Sidebar Controls Reference ────────────────────────────────
    add_section_label(doc, "6. Sidebar Controls Reference")
    add_para(doc,
        "All 12 input controls are located in the left sidebar. They are grouped into four sections:",
        color=C_BODY, space_after=6,
    )

    sidebar_groups = {
        "Personal Info": [
            ("Gender",       "Selectbox",     "Male / Female"),
            ("Age",          "Slider",        "18 – 80"),
            ("Occupation",   "Selectbox",     "12 options (Accountant, Doctor, Engineer, …)"),
            ("BMI Category", "Selectbox",     "Normal / Overweight / Obese"),
        ],
        "Sleep Metrics": [
            ("Sleep Duration",  "Slider",    "4.0 – 10.0 hrs (step 0.1)"),
            ("Quality of Sleep","Slider",    "1 – 10"),
        ],
        "Health Vitals": [
            ("Systolic BP",  "Number Input", "80 – 200 mmHg"),
            ("Diastolic BP", "Number Input", "50 – 130 mmHg"),
            ("Heart Rate",   "Number Input", "40 – 130 bpm"),
        ],
        "Lifestyle": [
            ("Physical Activity Level", "Slider",        "0 – 120 min/day"),
            ("Stress Level",            "Slider",        "1 – 10"),
            ("Daily Steps",             "Number Input",  "0 – 25,000 (step 500)"),
        ],
    }
    group_colors = ["3b82d4", "52b788", "c77dff", "ff6b6b"]
    for gi, (group_name, controls) in enumerate(sidebar_groups.items()):
        add_para(doc, group_name, bold=True, font_size=10.5,
                 color=RGBColor(
                     int(group_colors[gi][0:2], 16),
                     int(group_colors[gi][2:4], 16),
                     int(group_colors[gi][4:6], 16),
                 ),
                 space_before=8, space_after=2)
        make_styled_table(doc,
            headers=["Control", "Widget Type", "Range / Options"],
            rows=controls,
            col_widths=[5.0, 4.0, 7.0],
        )
        doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # ── SECTION 7: Health Recommendations ────────────────────────────────────
    doc.add_page_break()
    add_section_label(doc, "7. Health Recommendations")
    add_para(doc,
        "After every prediction the app displays personalised recommendations based on the predicted class:",
        color=C_BODY, space_after=8,
    )

    recs = {
        "✓  No Disorder Detected": {
            "color": "52b788",
            "items": [
                "Maintain your current sleep schedule — consistency is key.",
                "Keep physical activity above 30 minutes per day.",
                "Limit caffeine after 2 PM and screen time 1 hour before bed.",
                "Aim for a sleep quality score of 8+ for optimal recovery.",
            ],
        },
        "~  Insomnia Detected": {
            "color": "c77dff",
            "items": [
                "Establish a strict sleep schedule — same bed and wake time daily.",
                "Reduce stress through mindfulness, yoga, or breathing exercises.",
                "Avoid alcohol and heavy meals within 3 hours of bedtime.",
                "Keep your bedroom cool, dark, and quiet.",
                "Consider cognitive-behavioural therapy for insomnia (CBT-I).",
                "Consult a healthcare professional if symptoms persist > 3 weeks.",
            ],
        },
        "!  Sleep Apnea Detected": {
            "color": "ff6b6b",
            "items": [
                "Consult a sleep specialist for a polysomnography (sleep study).",
                "Maintain a healthy weight — excess weight worsens airway obstruction.",
                "Sleep on your side rather than your back.",
                "Avoid alcohol and sedatives which relax airway muscles.",
                "CPAP therapy is highly effective when prescribed.",
                "Monitor blood pressure regularly — sleep apnea raises CV risk.",
            ],
        },
    }

    for title, data in recs.items():
        add_ui_box(doc, title, "", data["items"], accent_color_hex=data["color"])

    # ── SECTION 8: Disclaimer ─────────────────────────────────────────────────
    add_section_label(doc, "8. Disclaimer")
    # Disclaimer box
    tbl = doc.add_table(rows=1, cols=1)
    cell = tbl.rows[0].cells[0]
    set_cell_bg(cell, "fff3cd")
    set_cell_border(cell,
                    top={"val":"single","sz":8,"color":"ffc107"},
                    bottom={"val":"single","sz":8,"color":"ffc107"},
                    right={"val":"single","sz":8,"color":"ffc107"},
                    left={"val":"single","sz":24,"color":"ffc107"})
    p_d = cell.add_paragraph()
    p_d.paragraph_format.space_before = Pt(4)
    p_d.paragraph_format.space_after  = Pt(4)
    r_d = p_d.add_run(
        "⚠  This tool is intended for educational and informational purposes only. "
        "The predictions made by this model are NOT a substitute for professional medical advice, "
        "diagnosis, or treatment. Always consult a qualified healthcare provider for any health concerns. "
        "The model is trained on a limited dataset and may not generalise to all populations."
    )
    r_d.font.name  = FONT_NAME
    r_d.font.size  = Pt(9.5)
    r_d.font.color.rgb = rgb("856404")
    fp = cell.paragraphs[0]
    if not fp.text:
        fp._p.getparent().remove(fp._p)
    doc.add_paragraph()

    # ── FOOTER ────────────────────────────────────────────────────────────────
    add_separator(doc, "2a3045")
    p_foot = doc.add_paragraph()
    p_foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_foot = p_foot.add_run("Sleep Health & Disorder Risk Predictor  —  PBL Project Documentation")
    r_foot.font.name  = FONT_NAME
    r_foot.font.size  = Pt(8)
    r_foot.font.color.rgb = C_MUTED

    doc.save(output_path)
    print(f"Word document saved: {output_path}")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "Sleep_Health_Predictor_Guide.docx")
    build_docx(out)
