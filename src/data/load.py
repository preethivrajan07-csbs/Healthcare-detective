"""Load UCI heart disease and Pima diabetes datasets."""
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import (
    DATA_RAW,
    DIABETES_COLUMNS,
    DIABETES_TARGET,
    HEART_COLUMNS,
    HEART_TARGET,
)

HEART_FILE = DATA_RAW / "heart.csv"
DIABETES_FILE = DATA_RAW / "diabetes.csv"

HEART_NAMES = HEART_COLUMNS + [HEART_TARGET]
DIABETES_NAMES = [
    "Pregnancies", "Glucose", "BloodPressure", "SkinThickness",
    "Insulin", "BMI", "DiabetesPedigreeFunction", "Age", "Outcome",
]


def _clean_heart(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [c.strip().lower() for c in df.columns]
    if HEART_TARGET not in df.columns and "num" in df.columns:
        df[HEART_TARGET] = (df["num"] > 0).astype(int)
    elif HEART_TARGET in df.columns:
        df[HEART_TARGET] = (df[HEART_TARGET] > 0).astype(int)
    for col in HEART_COLUMNS:
        if col not in df.columns:
            raise ValueError(f"Missing heart column: {col}")
    df[HEART_COLUMNS] = df[HEART_COLUMNS].replace("?", np.nan)
    for col in HEART_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=HEART_COLUMNS + [HEART_TARGET])
    return df[HEART_COLUMNS + [HEART_TARGET]]


def _clean_diabetes(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if len(df.columns) == len(DIABETES_NAMES):
        df.columns = DIABETES_NAMES
    rename = {
        "Pregnancies": "pregnancies",
        "Glucose": "glucose",
        "BloodPressure": "blood_pressure",
        "SkinThickness": "skin_thickness",
        "Insulin": "insulin",
        "BMI": "bmi",
        "DiabetesPedigreeFunction": "diabetes_pedigree",
        "Age": "age",
        "Outcome": "outcome",
    }
    df = df.rename(columns={k: v for k, v in rename.items() if k in df.columns})
    cols = DIABETES_COLUMNS + [DIABETES_TARGET]
    for col in cols:
        if col not in df.columns:
            raise ValueError(f"Missing diabetes column: {col}")
    df[cols] = df[cols].apply(pd.to_numeric, errors="coerce")
    # Replace zeros with NaN for features where 0 is invalid (except pregnancies/outcome)
    zero_invalid = ["glucose", "blood_pressure", "skin_thickness", "insulin", "bmi"]
    for col in zero_invalid:
        df.loc[df[col] == 0, col] = np.nan
    return df[cols]


def load_heart(path: Path | None = None) -> pd.DataFrame:
    path = path or HEART_FILE
    if not path.exists():
        raise FileNotFoundError(
            f"Heart dataset not found at {path}. Run: python scripts/download_data.py"
        )
    df = pd.read_csv(path)
    return _clean_heart(df)


def load_diabetes(path: Path | None = None) -> pd.DataFrame:
    path = path or DIABETES_FILE
    if not path.exists():
        raise FileNotFoundError(
            f"Diabetes dataset not found at {path}. Run: python scripts/download_data.py"
        )
    df = pd.read_csv(path)
    return _clean_diabetes(df)


def load_disease(disease: str) -> pd.DataFrame:
    if disease == "heart":
        return load_heart()
    if disease == "diabetes":
        return load_diabetes()
    raise ValueError(f"Unknown disease: {disease}")
