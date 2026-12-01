"""VITA full-page prediction results."""

import base64
import json
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
ICON_PATH = ROOT / "frontend" / "assets" / "heart-pulse.png"
ICON_URL = "data:image/png;base64," + base64.b64encode(ICON_PATH.read_bytes()).decode("ascii")

st.set_page_config(
    page_title="Prediction Results | VITA",
    page_icon=str(ICON_PATH),
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.html("""
<style>
.block-container { max-width: 1060px; padding-top: 2rem; padding-bottom: 2.5rem; }
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"] { display: none !important; }
.vita-head {
    background: linear-gradient(115deg, #102c44, #176a82);
    padding: 26px 34px; border-radius: 19px; margin: 6px 0 26px;
    display: flex; gap: 15px; align-items: center;
}
.vita-heart { width: 52px; height: 52px; object-fit: contain; }
.vita-name { font-size: 2.4rem; color: white; font-weight: 800; letter-spacing: .04em; }
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 16px;
}
.vita-note { color: inherit; opacity: .75; font-size: .86rem; margin-top: 20px; }
</style>
""")

st.html(f"""
<div class="vita-head">
    <img class="vita-heart" src="{ICON_URL}" alt="Heart pulse logo" />
    <span class="vita-name">VITA</span>
</div>
""")

if st.button("← Back to Upload / Patient Entry"):
    st.switch_page("web.py")

result = st.session_state.get("vita_result")
bundle = st.session_state.get("vita_bundle")
source = st.session_state.get("vita_source", "")

if not result or not bundle:
    st.warning("No prediction is available. Upload a FHIR Bundle or enter patient data first.")
    st.stop()

probability = float(result["probability"])
label = int(result["label"])
features = result["features"]

st.title("Prediction Results")
st.caption(f"Input method: {source} · Model: Logistic Regression")

with st.container(border=True):
    st.subheader("Prediction Summary")

    if label == 1:
        st.warning("Model classification: Positive")
    else:
        st.success("Model classification: Negative")

    st.markdown(
        """
        <div style="font-size: 1rem; font-weight: 600; margin-bottom: 0.35rem;">
            Estimated heart disease probability
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div style="font-size: 2.2rem; font-weight: 700; margin-bottom: 0.8rem;">
            {probability:.2%}
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div style="margin: 0.4rem 0 0.8rem 0;">
            <div style="
                width: 100%;
                height: 25px;
                background-color: rgba(128,128,128,0.14);
                border-radius: 999px;
                overflow: hidden;
            ">
                <div style="
                    width: {max(0, min(100, probability * 100)):.2f}%;
                    height: 100%;
                    background: linear-gradient(90deg, #116E83, #1896aa);
                    border-radius: 999px;
                "></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.caption(
        "This is an uncalibrated model estimate for this dataset, not a verified "
        "patient-specific clinical risk or a medical diagnosis."
    )

with st.container(border=True):
    st.subheader("Patient clinical features")
    rows = [
        {
            "Feature": field,
            "Value": "Missing (model imputation)" if value is None else str(value),
        }
        for field, value in features.items()
    ]
    st.dataframe(rows, hide_index=True, use_container_width=True)


st.html("""
<div class="vita-note">
Educational demonstration for Georgia Tech CS 6440 only. VITA is not intended for clinical diagnosis or treatment decisions.
</div>
""")
