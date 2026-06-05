"""Load models and run predictions."""
from pathlib import Path
from typing import Any, Dict, Optional

import joblib

from src.config import MODELS_DIR
from src.data.normalize import features_to_frame, validate_features
from src.ethics.privacy import risk_bucket

_pipelines: Dict[str, Any] = {}


def get_model_path(disease: str) -> Path:
    return MODELS_DIR / disease / "pipeline.joblib"


def load_pipeline(disease: str, force: bool = False):
    if disease not in _pipelines or force:
        path = get_model_path(disease)
        if not path.exists():
            raise FileNotFoundError(
                f"Model for '{disease}' not found. Run: python scripts/train_all.py"
            )
        _pipelines[disease] = joblib.load(path)
    return _pipelines[disease]


def predict(disease: str, features: dict) -> Dict[str, Any]:
    validate_features(disease, features)
    pipeline = load_pipeline(disease)
    frame = features_to_frame(disease, features)
    proba = float(pipeline.predict_proba(frame)[0, 1])
    return {
        "risk_score": proba,
        "risk_level": risk_bucket(proba),
        "risk_percent": round(proba * 100, 1),
        "model_version": disease,
    }
