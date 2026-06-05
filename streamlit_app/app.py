"""Streamlit companion for Healthcare Detective."""
import json
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.config import (  # noqa: E402
    DISCLAIMER,
    FEATURE_LABELS,
    MODELS_DIR,
    DISEASES,
)
from src.ethics.privacy import ETHICS_CONTENT  # noqa: E402
from src.models.explain import explain_prediction  # noqa: E402
from src.models.predict import load_pipeline, predict  # noqa: E402

st.set_page_config(
    page_title="Healthcare Detective",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(90deg, #0d9488, #0369a1);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .disclaimer { color: #64748b; font-size: 0.9rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

PAGES = ["Overview", "Model Metrics", "Predict", "Explain", "Ethics & Privacy"]


def sidebar() -> str:
    st.sidebar.markdown("## 🩺 Healthcare Detective")
    st.sidebar.caption("ML exploration (local)")
    page = st.sidebar.radio("Navigate", PAGES)
    st.sidebar.markdown("---")
    st.sidebar.markdown(f'<p class="disclaimer">{DISCLAIMER}</p>', unsafe_allow_html=True)
    return page


def load_metrics(disease: str) -> dict | None:
    path = MODELS_DIR / disease / "metrics.json"
    if path.exists():
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return None


def page_overview() -> None:
    st.markdown('<p class="main-header">Healthcare Predictive Analytics</p>', unsafe_allow_html=True)
    st.write("Dual-disease risk classification using UCI datasets with normalized pipelines.")
    cols = st.columns(2)
    for i, disease in enumerate(DISEASES):
        m = load_metrics(disease)
        with cols[i]:
            st.subheader("Heart Disease" if disease == "heart" else "Diabetes")
            if m:
                st.metric("Samples", m["eda"]["n_samples"])
                st.metric("Test ROC-AUC", f"{m['test_metrics']['roc_auc']:.3f}")
                st.metric("Best Model", m["best_model"])
                balance = m["eda"]["class_balance"]
                fig = px.pie(
                    names=list(balance.keys()),
                    values=list(balance.values()),
                    title="Class balance",
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("Model not trained. Run `python scripts/train_all.py`")


def page_metrics() -> None:
    st.header("Model Metrics & Comparison")
    disease = st.selectbox("Disease", DISEASES)
    m = load_metrics(disease)
    if not m:
        st.error("No metrics found. Train models first.")
        return
    comparison = m["model_comparison"]
    rows = [
        {
            "Model": name,
            "ROC-AUC": data["roc_auc"],
            "F1": data["f1"],
            "Accuracy": data["accuracy"],
        }
        for name, data in comparison.items()
    ]
    st.dataframe(pd.DataFrame(rows).sort_values("ROC-AUC", ascending=False), use_container_width=True)

    test = m["test_metrics"]
    cm = test["confusion_matrix"]
    fig = go.Figure(data=go.Heatmap(
        z=cm,
        x=["Pred 0", "Pred 1"],
        y=["Actual 0", "Actual 1"],
        colorscale="Teal",
    ))
    fig.update_layout(title="Confusion Matrix (test set)")
    st.plotly_chart(fig, use_container_width=True)

    roc = test["roc_curve"]
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=roc["fpr"], y=roc["tpr"], mode="lines", name="ROC"))
    fig2.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", name="Random", line=dict(dash="dash")))
    fig2.update_layout(title="ROC Curve", xaxis_title="FPR", yaxis_title="TPR")
    st.plotly_chart(fig2, use_container_width=True)

    if m.get("global_importance"):
        imp_df = pd.DataFrame(m["global_importance"][:10])
        fig3 = px.bar(imp_df, x="importance", y="feature", orientation="h", title="Permutation Importance")
        st.plotly_chart(fig3, use_container_width=True)


def _feature_inputs(disease: str) -> dict:
    labels = FEATURE_LABELS[disease]
    defaults = {
        "heart": {
            "age": 54, "sex": 1, "cp": 2, "trestbps": 130, "chol": 246,
            "fbs": 0, "restecg": 1, "thalach": 150, "exang": 0,
            "oldpeak": 1.0, "slope": 1, "ca": 0, "thal": 3,
        },
        "diabetes": {
            "pregnancies": 2, "glucose": 120, "blood_pressure": 70,
            "skin_thickness": 20, "insulin": 80, "bmi": 28.5,
            "diabetes_pedigree": 0.35, "age": 35,
        },
    }[disease]
    features = {}
    cols = st.columns(2)
    for i, (key, label) in enumerate(labels.items()):
        with cols[i % 2]:
            features[key] = st.number_input(label, value=float(defaults[key]), key=f"{disease}_{key}")
    return features


def page_predict() -> None:
    st.header("Risk Prediction")
    disease = st.selectbox("Select disease", DISEASES, key="pred_disease")
    features = _feature_inputs(disease)
    if st.button("Predict Risk", type="primary"):
        try:
            result = predict(disease, features)
            pct = result["risk_percent"]
            level = result["risk_level"]
            color = {"low": "green", "moderate": "orange", "high": "red"}[level]
            st.markdown(f"### Risk: :{color}[{level.upper()}] ({pct}%)")
            st.progress(min(pct / 100, 1.0))
        except FileNotFoundError:
            st.error("Train models first: `python scripts/train_all.py`")


def page_explain() -> None:
    st.header("SHAP Explanation")
    disease = st.selectbox("Select disease", DISEASES, key="exp_disease")
    features = _feature_inputs(disease)
    if st.button("Explain Prediction", type="primary"):
        try:
            pipeline = load_pipeline(disease)
            exp = explain_prediction(pipeline, disease, features)
            st.metric("Risk Score", f"{exp['risk_score']*100:.1f}%")
            for line in exp["plain_language"]:
                st.info(line)
            df = pd.DataFrame(exp["top_drivers"])
            fig = px.bar(df, x="shap_value", y="feature", orientation="h", title="Top SHAP drivers")
            st.plotly_chart(fig, use_container_width=True)
        except FileNotFoundError:
            st.error("Train models first.")


def page_ethics() -> None:
    st.header(ETHICS_CONTENT["title"])
    for p in ETHICS_CONTENT["principles"]:
        with st.expander(p["name"], expanded=True):
            st.write(p["detail"])
    st.warning(ETHICS_CONTENT["disclaimer"])


def main() -> None:
    page = sidebar()
    if page == "Overview":
        page_overview()
    elif page == "Model Metrics":
        page_metrics()
    elif page == "Predict":
        page_predict()
    elif page == "Explain":
        page_explain()
    else:
        page_ethics()


if __name__ == "__main__":
    main()
