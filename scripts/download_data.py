#!/usr/bin/env python
"""Download UCI heart disease and Pima diabetes datasets."""
import sys
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.config import DATA_RAW  # noqa: E402

DATA_RAW.mkdir(parents=True, exist_ok=True)

HEART_URL = (
    "https://archive.ics.uci.edu/ml/machine-learning-databases/"
    "heart-disease/processed.cleveland.data"
)
DIABETES_URL = (
    "https://raw.githubusercontent.com/plotly/datasets/master/diabetes.csv"
)

HEART_NAMES = [
    "age", "sex", "cp", "trestbps", "chol", "fbs", "restecg",
    "thalach", "exang", "oldpeak", "slope", "ca", "thal", "num",
]


def download_heart() -> Path:
    out = DATA_RAW / "heart.csv"
    print(f"Downloading heart disease data to {out}...")
    resp = requests.get(HEART_URL, timeout=60)
    resp.raise_for_status()
    lines = [ln.strip() for ln in resp.text.strip().split("\n") if ln.strip()]
    rows = [ln.split(",") for ln in lines]
    df = pd.DataFrame(rows, columns=HEART_NAMES)
    df = df.rename(columns={"num": "target"})
    df.to_csv(out, index=False)
    print(f"  Saved {len(df)} rows.")
    return out


def download_diabetes() -> Path:
    out = DATA_RAW / "diabetes.csv"
    print(f"Downloading diabetes data to {out}...")
    resp = requests.get(DIABETES_URL, timeout=60)
    resp.raise_for_status()
    df = pd.read_csv(pd.io.common.StringIO(resp.text))
    df.to_csv(out, index=False)
    print(f"  Saved {len(df)} rows.")
    return out


def main() -> None:
    download_heart()
    download_diabetes()
    print("Done. Datasets ready in data/raw/")


if __name__ == "__main__":
    main()
