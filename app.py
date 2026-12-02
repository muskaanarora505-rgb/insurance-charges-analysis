"""Streamlit premium estimator for the insurance-charges model.

Run locally:   streamlit run app.py
Deploy:        push this folder to GitHub -> share.streamlit.io -> New app -> app.py
"""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from features import risk_segment  # must be importable before the model is loaded

st.set_page_config(page_title="Insurance Premium Estimator", page_icon="🩺", layout="centered")


@st.cache_resource
def load_bundle():
    return joblib.load(Path(__file__).parent / "models" / "insurance_model.joblib")


bundle = load_bundle()
model, interval_q = bundle["model"], bundle["interval_q"]


def predict(row: pd.DataFrame):
    point = float(np.clip(model.predict(row)[0], 0, None))
    seg = risk_segment(row)[0]
    low = max(0.0, min(point + interval_q.loc[seg, "q10"], point))
    high = max(point + interval_q.loc[seg, "q90"], point)
    return point, low, high, seg


st.title("🩺 Medical Insurance Charge Estimator")
st.caption(f"Model: {bundle['model_name']} · 80% prediction range from out-of-fold residuals per risk segment")

c1, c2 = st.columns(2)
age = c1.slider("Age", 18, 64, 35)
bmi = c2.slider("BMI", 16.0, 53.0, 27.0, 0.1)
children = c1.selectbox("Children", list(range(6)), index=1)
smoker = c2.radio("Smoker", ["no", "yes"], horizontal=True)
sex = c1.radio("Sex", ["female", "male"], horizontal=True)
region = c2.selectbox("Region", ["northeast", "northwest", "southeast", "southwest"])

row = pd.DataFrame([dict(age=age, sex=sex, bmi=bmi, children=children, smoker=smoker, region=region)])
point, low, high, seg = predict(row)

st.metric("Predicted annual charges", f"{point:,.0f}")
st.write(f"**80% range:** {low:,.0f} – {high:,.0f}  ·  **Risk segment:** {seg}")

st.subheader("What-if levers")
levers = []
if smoker == "yes":
    p_quit = predict(row.assign(smoker="no"))[0]
    levers.append(("Quits smoking", p_quit, point - p_quit))
if bmi >= 30:
    p_bmi = predict(row.assign(bmi=29.9))[0]
    levers.append(("BMI reduced to 29.9", p_bmi, point - p_bmi))
if levers:
    st.table(pd.DataFrame(levers, columns=["Scenario", "New estimate", "Saving"]).round(0))
else:
    st.info("No major modifiable risk factors (non-smoker, BMI below 30).")

st.caption("Model-based estimates from observational data; not a causal or actuarial quote.")
