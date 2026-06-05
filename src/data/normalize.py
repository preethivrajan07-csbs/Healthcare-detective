"""Normalization and sklearn preprocessing pipelines."""
from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.config import (
    DIABETES_COLUMNS,
    DIABETES_NUMERIC,
    HEART_CATEGORICAL,
    HEART_COLUMNS,
    HEART_NUMERIC,
)


def build_heart_preprocessor() -> ColumnTransformer:
    numeric_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipe, HEART_NUMERIC),
            ("cat", categorical_pipe, HEART_CATEGORICAL),
        ],
        remainder="drop",
    )


def build_diabetes_preprocessor() -> Pipeline:
    return Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])


def get_preprocessor(disease: str) -> Any:
    if disease == "heart":
        return build_heart_preprocessor()
    if disease == "diabetes":
        return build_diabetes_preprocessor()
    raise ValueError(f"Unknown disease: {disease}")


def validate_features(disease: str, features: dict) -> dict:
    """Validate and coerce feature dict for API input."""
    if disease == "heart":
        expected = HEART_COLUMNS
    elif disease == "diabetes":
        expected = DIABETES_COLUMNS
    else:
        raise ValueError(f"Unknown disease: {disease}")

    extra = set(features) - set(expected)
    if extra:
        raise ValueError(f"Unknown features: {extra}")

    missing = set(expected) - set(features)
    if missing:
        raise ValueError(f"Missing features: {missing}")

    return {k: float(features[k]) for k in expected}


def features_to_frame(disease: str, features: dict) -> pd.DataFrame:
    validated = validate_features(disease, features)
    if disease == "heart":
        return pd.DataFrame([validated], columns=HEART_COLUMNS)
    return pd.DataFrame([validated], columns=DIABETES_COLUMNS)


def iqr_outlier_flags(series: pd.Series, k: float = 1.5) -> pd.Series:
    q1, q3 = series.quantile(0.25), series.quantile(0.75)
    iqr = q3 - q1
    lower, upper = q1 - k * iqr, q3 + k * iqr
    return (series < lower) | (series > upper)
