import streamlit as st
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import warnings
warnings.filterwarnings("ignore")

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Sleep Health & Disorder Risk Predictor",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #0f1117; }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #161b27;
        border-right: 1px solid #2a3045;
    }

    /* Cards */
    .metric-card {
        background: #1a2035;
        border: 1px solid #2a3045;
        border-radius: 12px;
        padding: 20px 24px;
        margin-bottom: 12px;
    }
    .metric-card h3 { color: #8b9dc3; font-size: 13px; margin: 0 0 4px 0;
                      text-transform: uppercase; letter-spacing: 0.08em; }
    .metric-card p  { color: #e8eaf6; font-size: 26px; font-weight: 700;
                      margin: 0; }

    /* Section headers */
    .section-header {
        color: #7c9ec4;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin: 24px 0 10px 0;
        padding-bottom: 6px;
        border-bottom: 1px solid #2a3045;
    }

    /* Result banner */
    .result-none {
        background: linear-gradient(135deg, #1a3a2a 0%, #0d2718 100%);
        border: 1px solid #2d6a4f;
        border-left: 4px solid #52b788;
        border-radius: 10px;
        padding: 20px 24px;
    }
    .result-insomnia {
        background: linear-gradient(135deg, #2a1a3a 0%, #1a0d2a 100%);
        border: 1px solid #6a2d8a;
        border-left: 4px solid #c77dff;
        border-radius: 10px;
        padding: 20px 24px;
    }
    .result-apnea {
        background: linear-gradient(135deg, #3a1a1a 0%, #2a0d0d 100%);
        border: 1px solid #8a2d2d;
        border-left: 4px solid #ff6b6b;
        border-radius: 10px;
        padding: 20px 24px;
    }
    .result-label {
        font-size: 22px;
        font-weight: 700;
        margin: 0 0 6px 0;
        color: #e8eaf6;
    }
    .result-desc {
        font-size: 14px;
        color: #9aafc8;
        margin: 0;
    }

    /* Confidence bar */
    .conf-bar-bg {
        background: #2a3045;
        border-radius: 6px;
        height: 10px;
        margin: 6px 0 2px 0;
    }
    .conf-bar-fill {
        height: 10px;
        border-radius: 6px;
    }
    .conf-label {
        font-size: 12px;
        color: #8b9dc3;
        margin: 0;
    }

    /* Tips */
    .tip-box {
        background: #1a2035;
        border: 1px solid #2a3045;
        border-radius: 8px;
        padding: 14px 18px;
        margin-top: 10px;
        font-size: 13.5px;
        color: #c8d6e8;
        line-height: 1.6;
    }

    /* DataFrame */
    [data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden; }

    /* Streamlit elements tweak */
    h1, h2, h3 { color: #e8eaf6 !important; }
    .stSelectbox label, .stSlider label, .stNumberInput label,
    .stRadio label { color: #9aafc8 !important; font-size: 13px !important; }
    div[data-testid="stMetricValue"] { color: #52b788 !important; }
</style>
""", unsafe_allow_html=True)


# ── Data loading & preprocessing ─────────────────────────────────────────────
@st.cache_data
def load_and_preprocess():
    df = pd.read_csv("Sleep_health_and_lifestyle_dataset.csv")

    # 1. Fill NaN Sleep Disorder with "None"
    df["Sleep Disorder"] = df["Sleep Disorder"].fillna("None")

    # 2. Merge "Normal Weight" → "Normal"
    df["BMI Category"] = df["BMI Category"].replace("Normal Weight", "Normal")

    # 3. Split Blood Pressure into Systolic / Diastolic
    bp_split = df["Blood Pressure"].str.split("/", expand=True)
    df["Systolic BP"]  = pd.to_numeric(bp_split[0])
    df["Diastolic BP"] = pd.to_numeric(bp_split[1])
    df.drop(columns=["Blood Pressure"], inplace=True)

    return df


@st.cache_resource
def train_model(df: pd.DataFrame):
    feature_cols = [
        "Gender", "Age", "Occupation", "Sleep Duration",
        "Quality of Sleep", "Physical Activity Level", "Stress Level",
        "BMI Category", "Heart Rate", "Daily Steps",
        "Systolic BP", "Diastolic BP",
    ]
    target_col = "Sleep Disorder"

    df_model = df[feature_cols + [target_col]].copy()

    # Encode categoricals
    encoders: dict = {}
    for col in ["Gender", "Occupation", "BMI Category"]:
        le = LabelEncoder()
        df_model[col] = le.fit_transform(df_model[col])
        encoders[col] = le

    target_le = LabelEncoder()
    df_model[target_col] = target_le.fit_transform(df_model[target_col])
    encoders["__target__"] = target_le

    X = df_model[feature_cols]
    y = df_model[target_col]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    clf = RandomForestClassifier(n_estimators=200, max_depth=None,
                                 random_state=42, class_weight="balanced")
    clf.fit(X_train, y_train)

    acc = accuracy_score(y_test, clf.predict(X_test))
    report = classification_report(
        y_test, clf.predict(X_test),
        target_names=target_le.classes_, output_dict=True
    )

    return clf, encoders, feature_cols, acc, report


# ── Load everything ───────────────────────────────────────────────────────────
df = load_and_preprocess()
clf, encoders, feature_cols, model_acc, report = train_model(df)

# Unique values for dropdowns
genders      = sorted(df["Gender"].unique().tolist())
occupations  = sorted(df["Occupation"].unique().tolist())
bmi_cats     = sorted(df["BMI Category"].unique().tolist())
target_le    = encoders["__target__"]


# ── Sidebar: input form ───────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🌙 Sleep Health")
    st.markdown("#### Disorder Risk Predictor")
    st.markdown("---")

    st.markdown('<p class="section-header">Personal Info</p>', unsafe_allow_html=True)
    gender     = st.selectbox("Gender", genders)
    age        = st.slider("Age", 18, 80, 35)
    occupation = st.selectbox("Occupation", occupations)
    bmi_cat    = st.selectbox("BMI Category", bmi_cats)

    st.markdown('<p class="section-header">Sleep Metrics</p>', unsafe_allow_html=True)
    sleep_dur  = st.slider("Sleep Duration (hrs)", 4.0, 10.0, 7.0, 0.1)
    sleep_qual = st.slider("Quality of Sleep (1–10)", 1, 10, 7)

    st.markdown('<p class="section-header">Health Vitals</p>', unsafe_allow_html=True)
    systolic   = st.number_input("Systolic BP (mmHg)",  80, 200, 120)
    diastolic  = st.number_input("Diastolic BP (mmHg)", 50, 130, 80)
    heart_rate = st.number_input("Heart Rate (bpm)",    40, 130, 72)

    st.markdown('<p class="section-header">Lifestyle</p>', unsafe_allow_html=True)
    phys_act   = st.slider("Physical Activity Level (mins/day)", 0, 120, 45)
    stress     = st.slider("Stress Level (1–10)", 1, 10, 5)
    daily_steps = st.number_input("Daily Steps", 0, 25000, 7000, step=500)

    predict_btn = st.button("🔍  Predict Sleep Disorder", use_container_width=True,
                            type="primary")


# ── Encode single input ───────────────────────────────────────────────────────
def encode_input():
    return np.array([[
        encoders["Gender"].transform([gender])[0],
        age,
        encoders["Occupation"].transform([occupation])[0],
        sleep_dur,
        sleep_qual,
        phys_act,
        stress,
        encoders["BMI Category"].transform([bmi_cat])[0],
        heart_rate,
        daily_steps,
        systolic,
        diastolic,
    ]])


# ── Main content ──────────────────────────────────────────────────────────────
st.markdown("# 🌙 Sleep Health & Disorder Risk Predictor")
st.markdown(
    "Fill in the sidebar fields and click **Predict** to assess your sleep disorder risk. "
    "The model is trained on a real-world sleep health & lifestyle dataset."
)

tab_predict, tab_data, tab_model = st.tabs(["🔮 Prediction", "📊 Dataset", "📈 Model Info"])

# ── TAB 1: Prediction ─────────────────────────────────────────────────────────
with tab_predict:
    if predict_btn:
        X_input = encode_input()
        pred_idx   = clf.predict(X_input)[0]
        pred_proba = clf.predict_proba(X_input)[0]
        pred_label = target_le.inverse_transform([pred_idx])[0]
        confidence = pred_proba[pred_idx] * 100

        # Result banner
        result_class = {
            "None": "result-none",
            "Insomnia": "result-insomnia",
            "Sleep Apnea": "result-apnea",
        }.get(pred_label, "result-none")

        result_icon = {
            "None": "✅",
            "Insomnia": "😴",
            "Sleep Apnea": "⚠️",
        }.get(pred_label, "✅")

        result_desc = {
            "None": "No significant sleep disorder detected based on the provided information.",
            "Insomnia": "Indicators suggest potential insomnia — difficulty falling or staying asleep.",
            "Sleep Apnea": "Indicators suggest potential sleep apnea — interrupted breathing during sleep.",
        }.get(pred_label, "")

        st.markdown(f"""
        <div class="{result_class}">
            <p class="result-label">{result_icon}  {pred_label}</p>
            <p class="result-desc">{result_desc}</p>
        </div>
        """, unsafe_allow_html=True)

        # Confidence breakdown
        st.markdown("### Prediction Confidence")
        cols_conf = st.columns(len(target_le.classes_))
        bar_colors = {"None": "#52b788", "Insomnia": "#c77dff", "Sleep Apnea": "#ff6b6b"}

        for i, cls in enumerate(target_le.classes_):
            cls_idx  = list(target_le.classes_).index(cls)
            cls_prob = pred_proba[cls_idx] * 100
            color    = bar_colors.get(cls, "#8b9dc3")
            with cols_conf[i]:
                st.markdown(f"""
                <div class="metric-card">
                    <h3>{cls}</h3>
                    <p>{cls_prob:.1f}%</p>
                    <div class="conf-bar-bg">
                        <div class="conf-bar-fill"
                             style="width:{cls_prob:.1f}%;background:{color}"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        # Input summary
        st.markdown("### Input Summary")
        c1, c2, c3, c4 = st.columns(4)
        summary_items = [
            ("Gender",           gender,          c1),
            ("Age",              f"{age} yrs",     c1),
            ("Occupation",       occupation,       c2),
            ("BMI Category",     bmi_cat,          c2),
            ("Sleep Duration",   f"{sleep_dur} hrs", c3),
            ("Sleep Quality",    f"{sleep_qual}/10", c3),
            ("Systolic BP",      f"{systolic} mmHg", c4),
            ("Diastolic BP",     f"{diastolic} mmHg", c4),
            ("Heart Rate",       f"{heart_rate} bpm", c1),
            ("Daily Steps",      f"{daily_steps:,}",  c2),
            ("Physical Activity",f"{phys_act} min/day", c3),
            ("Stress Level",     f"{stress}/10",    c4),
        ]
        for label, val, col in summary_items:
            with col:
                st.markdown(f"""
                <div class="metric-card">
                    <h3>{label}</h3>
                    <p style="font-size:16px">{val}</p>
                </div>
                """, unsafe_allow_html=True)

        # Health tips
        st.markdown("### 💡 Recommendations")
        tips = {
            "None": """
                <ul>
                  <li>Maintain your current sleep schedule — consistency is key.</li>
                  <li>Keep physical activity above 30 minutes per day.</li>
                  <li>Limit caffeine after 2 PM and screen time 1 hour before bed.</li>
                  <li>Aim for a sleep quality score of 8+ for optimal recovery.</li>
                </ul>""",
            "Insomnia": """
                <ul>
                  <li>Establish a strict sleep schedule — same bed and wake time daily.</li>
                  <li>Reduce stress through mindfulness, yoga, or breathing exercises.</li>
                  <li>Avoid alcohol and heavy meals within 3 hours of bedtime.</li>
                  <li>Keep your bedroom cool, dark, and quiet.</li>
                  <li>Consider cognitive-behavioural therapy for insomnia (CBT-I).</li>
                  <li>Consult a healthcare professional if symptoms persist &gt; 3 weeks.</li>
                </ul>""",
            "Sleep Apnea": """
                <ul>
                  <li>Consult a sleep specialist for a polysomnography (sleep study).</li>
                  <li>Maintain a healthy weight — excess weight worsens airway obstruction.</li>
                  <li>Sleep on your side rather than your back.</li>
                  <li>Avoid alcohol and sedatives which relax airway muscles.</li>
                  <li>CPAP therapy is highly effective when prescribed.</li>
                  <li>Monitor your blood pressure regularly — sleep apnea raises CV risk.</li>
                </ul>""",
        }
        st.markdown(
            f'<div class="tip-box">{tips.get(pred_label, "")}</div>',
            unsafe_allow_html=True
        )

    else:
        st.info("👈  Enter your health & lifestyle data in the sidebar, then click **Predict**.")

        # Dataset overview cards
        st.markdown("### Dataset at a Glance")
        c1, c2, c3, c4 = st.columns(4)
        disorder_counts = df["Sleep Disorder"].value_counts()
        with c1:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Total Records</h3>
                <p>{len(df):,}</p>
            </div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
            <div class="metric-card">
                <h3>No Disorder</h3>
                <p>{disorder_counts.get("None", 0)}</p>
            </div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Insomnia Cases</h3>
                <p>{disorder_counts.get("Insomnia", 0)}</p>
            </div>""", unsafe_allow_html=True)
        with c4:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Sleep Apnea Cases</h3>
                <p>{disorder_counts.get("Sleep Apnea", 0)}</p>
            </div>""", unsafe_allow_html=True)


# ── TAB 2: Dataset ────────────────────────────────────────────────────────────
with tab_data:
    st.markdown("### Preprocessed Dataset")
    st.markdown(
        "Blood Pressure split into **Systolic BP** / **Diastolic BP**. "
        "`Normal Weight` merged into `Normal`. NaN Sleep Disorder → `None`."
    )

    # Filters
    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        filter_disorder = st.multiselect(
            "Filter by Sleep Disorder",
            options=df["Sleep Disorder"].unique().tolist(),
            default=df["Sleep Disorder"].unique().tolist(),
        )
    with col_f2:
        filter_gender = st.multiselect(
            "Filter by Gender",
            options=df["Gender"].unique().tolist(),
            default=df["Gender"].unique().tolist(),
        )
    with col_f3:
        filter_bmi = st.multiselect(
            "Filter by BMI Category",
            options=df["BMI Category"].unique().tolist(),
            default=df["BMI Category"].unique().tolist(),
        )

    df_view = df[
        df["Sleep Disorder"].isin(filter_disorder) &
        df["Gender"].isin(filter_gender) &
        df["BMI Category"].isin(filter_bmi)
    ].drop(columns=["Person ID"], errors="ignore")

    st.markdown(f"**{len(df_view)} rows** shown")
    st.dataframe(df_view, use_container_width=True, height=420)

    # Column statistics
    st.markdown("### Numeric Feature Statistics")
    num_cols = ["Age", "Sleep Duration", "Quality of Sleep",
                "Physical Activity Level", "Stress Level",
                "Heart Rate", "Daily Steps", "Systolic BP", "Diastolic BP"]
    st.dataframe(df[num_cols].describe().T.round(2), use_container_width=True)


# ── TAB 3: Model Info ─────────────────────────────────────────────────────────
with tab_model:
    st.markdown("### Model Overview")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>Algorithm</h3>
            <p style="font-size:16px">Random Forest</p>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="metric-card">
            <h3>Test Accuracy</h3>
            <p>{model_acc * 100:.1f}%</p>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="metric-card">
            <h3>Estimators</h3>
            <p>200 trees</p>
        </div>""", unsafe_allow_html=True)

    # Per-class metrics
    st.markdown("### Per-Class Performance")
    report_rows = []
    for cls in target_le.classes_:
        m = report.get(cls, {})
        report_rows.append({
            "Class": cls,
            "Precision": f"{m.get('precision', 0):.3f}",
            "Recall":    f"{m.get('recall', 0):.3f}",
            "F1-Score":  f"{m.get('f1-score', 0):.3f}",
            "Support":   int(m.get("support", 0)),
        })
    st.dataframe(pd.DataFrame(report_rows), use_container_width=True, hide_index=True)

    # Feature importance
    st.markdown("### Feature Importance")
    importance_df = pd.DataFrame({
        "Feature":   feature_cols,
        "Importance": clf.feature_importances_,
    }).sort_values("Importance", ascending=False)

    for _, row in importance_df.iterrows():
        pct = row["Importance"] * 100
        bar_w = min(pct / importance_df["Importance"].max() * 100, 100)
        st.markdown(f"""
        <div style="margin-bottom:8px">
            <div style="display:flex;justify-content:space-between;
                        color:#9aafc8;font-size:13px;margin-bottom:3px">
                <span>{row['Feature']}</span>
                <span>{pct:.2f}%</span>
            </div>
            <div class="conf-bar-bg">
                <div class="conf-bar-fill"
                     style="width:{bar_w:.1f}%;background:#3b82d4"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### Preprocessing Steps Applied")
    st.markdown("""
    <div class="tip-box">
        <ol>
          <li><b>NaN Sleep Disorder → "None"</b> — missing values treated as no diagnosed disorder.</li>
          <li><b>"Normal Weight" → "Normal"</b> — BMI category consolidated to 3 classes: Normal, Overweight, Obese.</li>
          <li><b>Blood Pressure split</b> — <code>Blood Pressure</code> (e.g. <code>120/80</code>) expanded into
              <code>Systolic BP</code> and <code>Diastolic BP</code> numeric columns.</li>
          <li><b>Label encoding</b> — categorical features (Gender, Occupation, BMI Category, Sleep Disorder)
              encoded as integers for the model.</li>
          <li><b>Stratified train/test split</b> — 80/20 split with class-balanced training.</li>
        </ol>
    </div>
    """, unsafe_allow_html=True)
