"""SHAP and permutation-based feature importance."""
from typing import Any, Dict, List

import numpy as np
import pandas as pd
import shap
from sklearn.inspection import permutation_importance

from src.config import FEATURE_LABELS
from src.data.normalize import features_to_frame, get_preprocessor


def _get_feature_names_after_preprocess(pipeline, disease: str) -> List[str]:
    """Best-effort feature names from fitted preprocessor."""
    try:
        pre = pipeline.named_steps.get("preprocessor") or pipeline.steps[0][1]
        if hasattr(pre, "get_feature_names_out"):
            return list(pre.get_feature_names_out())
    except Exception:
        pass
    if disease == "heart":
        from src.config import HEART_COLUMNS
        return HEART_COLUMNS
    from src.config import DIABETES_COLUMNS
    return DIABETES_COLUMNS


def compute_global_importance(
    pipeline,
    X_sample: pd.DataFrame,
    disease: str,
    y_sample: pd.Series | None = None,
    max_samples: int = 100,
) -> List[Dict[str, Any]]:
    """Permutation importance on a sample."""
    clf = pipeline.named_steps["classifier"]
    sample = X_sample.head(max_samples)
    try:
        pre = pipeline.named_steps["preprocessor"]
        Xt = pre.transform(sample)
    except KeyError:
        pre = [s[1] for s in pipeline.steps if s[0] == "preprocessor"][0]
        Xt = pre.transform(sample)

    if y_sample is not None:
        y = y_sample.head(max_samples).values
    else:
        y = pipeline.predict(sample)

    result = permutation_importance(
        clf, Xt, y,
        n_repeats=10, random_state=42, n_jobs=1,
    )
    names = _get_feature_names_after_preprocess(pipeline, disease)
    if len(names) != len(result.importances_mean):
        names = [f"feature_{i}" for i in range(len(result.importances_mean))]

    items = [
        {"feature": names[i], "importance": float(result.importances_mean[i])}
        for i in np.argsort(-result.importances_mean)
    ]
    return items[:15]


def explain_prediction(
    pipeline,
    disease: str,
    features: dict,
    top_k: int = 5,
) -> Dict[str, Any]:
    """SHAP explanation for a single prediction."""
    frame = features_to_frame(disease, features)
    labels = FEATURE_LABELS.get(disease, {})

    try:
        pre = pipeline.named_steps["preprocessor"]
        clf = pipeline.named_steps["classifier"]
        Xt = pre.transform(frame)
    except KeyError:
        pre = [s[1] for s in pipeline.steps if s[0] == "preprocessor"][0]
        clf = pipeline.named_steps["classifier"]
        Xt = pre.transform(frame)

    proba = float(pipeline.predict_proba(frame)[0, 1])

    # Use TreeExplainer for tree models, else KernelExplainer fallback simplified
    try:
        if hasattr(clf, "feature_importances_"):
            explainer = shap.TreeExplainer(clf)
            shap_values = explainer.shap_values(Xt)
            if isinstance(shap_values, list):
                shap_values = shap_values[1]
        else:
            explainer = shap.LinearExplainer(clf, Xt)
            shap_values = explainer.shap_values(Xt)
            if isinstance(shap_values, list):
                shap_values = shap_values[1]
    except Exception:
        # Fallback: use feature importances or coefficients magnitude
        if hasattr(clf, "feature_importances_"):
            vals = clf.feature_importances_
        elif hasattr(clf, "coef_"):
            vals = np.abs(clf.coef_[0])
        else:
            vals = np.ones(Xt.shape[1])
        shap_values = vals.reshape(1, -1)

    if shap_values.ndim == 1:
        shap_values = shap_values.reshape(1, -1)

    raw_names = _get_feature_names_after_preprocess(pipeline, disease)
    if len(raw_names) != shap_values.shape[1]:
        raw_names = [f"feature_{i}" for i in range(shap_values.shape[1])]

    contributions = []
    for i, name in enumerate(raw_names):
        contributions.append({
            "feature": name,
            "shap_value": float(shap_values[0, i]),
            "label": labels.get(name.split("_")[0], name),
        })

    contributions.sort(key=lambda x: abs(x["shap_value"]), reverse=True)
    top = contributions[:top_k]

    plain = []
    for c in top:
        direction = "increases" if c["shap_value"] > 0 else "decreases"
        plain.append(f"{c['label']} {direction} estimated risk")

    return {
        "risk_score": proba,
        "contributions": contributions,
        "top_drivers": top,
        "plain_language": plain,
    }
