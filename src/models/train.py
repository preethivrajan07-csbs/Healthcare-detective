"""Train and evaluate classification models."""
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.pipeline import Pipeline
from xgboost import XGBClassifier

from src.config import (
    DATA_PROCESSED,
    DIABETES_COLUMNS,
    DIABETES_TARGET,
    HEART_COLUMNS,
    HEART_TARGET,
    MODELS_DIR,
    RANDOM_SEED,
)
from src.data.load import load_disease
from src.data.normalize import get_preprocessor, iqr_outlier_flags
from src.data.split import split_data

def _get_estimators() -> Dict[str, Any]:
    return {
        "logistic_regression": LogisticRegression(
            max_iter=1000, random_state=RANDOM_SEED, class_weight="balanced",
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=200, random_state=RANDOM_SEED, class_weight="balanced",
        ),
        "xgboost": XGBClassifier(
            n_estimators=150,
            max_depth=5,
            learning_rate=0.1,
            random_state=RANDOM_SEED,
            eval_metric="logloss",
        ),
    }


def _evaluate(y_true: np.ndarray, y_pred: np.ndarray, y_proba: np.ndarray) -> Dict[str, Any]:
    cm = confusion_matrix(y_true, y_pred).tolist()
    fpr, tpr, thresholds = roc_curve(y_true, y_proba)
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_true, y_proba)),
        "confusion_matrix": cm,
        "classification_report": classification_report(y_true, y_pred, output_dict=True),
        "roc_curve": {
            "fpr": fpr.tolist(),
            "tpr": tpr.tolist(),
            "thresholds": thresholds.tolist(),
        },
    }


def _build_full_pipeline(disease: str, estimator: Any) -> Pipeline:
    """Build sklearn Pipeline (preprocessor + classifier). SMOTE omitted — class_weight used."""
    return Pipeline([
        ("preprocessor", get_preprocessor(disease)),
        ("classifier", estimator),
    ])


def generate_eda(df: pd.DataFrame, feature_cols: List[str], target: str) -> Dict[str, Any]:
    eda: Dict[str, Any] = {
        "n_samples": len(df),
        "class_balance": df[target].value_counts().to_dict(),
        "feature_stats": {},
        "outlier_flags": {},
    }
    for col in feature_cols:
        if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
            eda["feature_stats"][col] = {
                "mean": float(df[col].mean()),
                "std": float(df[col].std()),
                "min": float(df[col].min()),
                "max": float(df[col].max()),
                "median": float(df[col].median()),
            }
            flags = iqr_outlier_flags(df[col].dropna())
            eda["outlier_flags"][col] = int(flags.sum())
    return eda


def train_disease(disease: str) -> Dict[str, Any]:
    df = load_disease(disease)
    if disease == "heart":
        feature_cols, target = HEART_COLUMNS, HEART_TARGET
    else:
        feature_cols, target = DIABETES_COLUMNS, DIABETES_TARGET

    X = df[feature_cols]
    y = df[target]
    X_train, X_val, X_test, y_train, y_val, y_test = split_data(X, y)

    out_dir = MODELS_DIR / disease
    out_dir.mkdir(parents=True, exist_ok=True)
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)

    eda = generate_eda(df, feature_cols, target)
    model_results: Dict[str, Any] = {}
    best_name, best_auc, best_pipeline = None, -1.0, None

    for name, estimator in _get_estimators().items():
        pipe = _build_full_pipeline(disease, estimator)
        pipe.fit(X_train, y_train)
        y_proba = pipe.predict_proba(X_val)[:, 1]
        y_pred = (y_proba >= 0.5).astype(int)
        metrics = _evaluate(y_val.values, y_pred, y_proba)
        metrics["model_name"] = name
        model_results[name] = metrics
        if metrics["roc_auc"] > best_auc:
            best_auc = metrics["roc_auc"]
            best_name = name
            best_pipeline = pipe

    assert best_pipeline is not None and best_name is not None
    # Retrain best on train+val
    X_full = pd.concat([X_train, X_val])
    y_full = pd.concat([y_train, y_val])
    best_pipeline.fit(X_full, y_full)

    y_test_proba = best_pipeline.predict_proba(X_test)[:, 1]
    y_test_pred = (y_test_proba >= 0.5).astype(int)
    test_metrics = _evaluate(y_test.values, y_test_pred, y_test_proba)

    joblib.dump(best_pipeline, out_dir / "pipeline.joblib")

    from src.models.explain import compute_global_importance

    global_importance = compute_global_importance(
        best_pipeline, X_test, disease, y_sample=y_test,
    )

    summary = {
        "disease": disease,
        "best_model": best_name,
        "model_comparison": model_results,
        "test_metrics": test_metrics,
        "eda": eda,
        "global_importance": global_importance,
        "feature_columns": feature_cols,
        "n_train": len(X_train),
        "n_val": len(X_val),
        "n_test": len(X_test),
    }

    with open(out_dir / "metrics.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    with open(DATA_PROCESSED / f"{disease}_eda.json", "w", encoding="utf-8") as f:
        json.dump(eda, f, indent=2)

    print(f"[{disease}] Best model: {best_name} (val AUC={best_auc:.3f}, test AUC={test_metrics['roc_auc']:.3f})")
    return summary
