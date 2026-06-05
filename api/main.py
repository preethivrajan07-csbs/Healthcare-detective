"""FastAPI backend for Healthcare Detective."""
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional

from fastapi import Body, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.config import DISEASES, FEATURE_LABELS, MODELS_DIR, DISCLAIMER
from src.ethics.privacy import (
    ETHICS_CONTENT,
    audit_log,
    new_session_id,
    validate_no_pii,
)
from src.models.explain import explain_prediction
from src.models.predict import load_pipeline, predict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Healthcare Detective API",
    description="Disease risk prediction with explainability. Research/education only.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class HeartFeatures(BaseModel):
    age: float = Field(..., ge=1, le=120)
    sex: float = Field(..., ge=0, le=1)
    cp: float = Field(..., ge=0, le=3)
    trestbps: float = Field(..., ge=80, le=250)
    chol: float = Field(..., ge=100, le=600)
    fbs: float = Field(..., ge=0, le=1)
    restecg: float = Field(..., ge=0, le=2)
    thalach: float = Field(..., ge=60, le=220)
    exang: float = Field(..., ge=0, le=1)
    oldpeak: float = Field(..., ge=0, le=10)
    slope: float = Field(..., ge=0, le=2)
    ca: float = Field(..., ge=0, le=3)
    thal: float = Field(..., ge=0, le=7)


class DiabetesFeatures(BaseModel):
    pregnancies: float = Field(..., ge=0, le=20)
    glucose: float = Field(..., ge=0, le=300)
    blood_pressure: float = Field(..., ge=0, le=150)
    skin_thickness: float = Field(..., ge=0, le=100)
    insulin: float = Field(..., ge=0, le=900)
    bmi: float = Field(..., ge=10, le=70)
    diabetes_pedigree: float = Field(..., ge=0, le=2.5)
    age: float = Field(..., ge=1, le=120)


DiseaseType = Literal["heart", "diabetes"]


@app.on_event("startup")
def load_models() -> None:
    for disease in DISEASES:
        path = MODELS_DIR / disease / "pipeline.joblib"
        if path.exists():
            try:
                load_pipeline(disease)
                logger.info("Loaded model for %s", disease)
            except Exception as e:
                logger.warning("Could not load %s: %s", disease, e)


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok", "disclaimer": DISCLAIMER}


@app.get("/ethics")
def ethics() -> Dict[str, Any]:
    return ETHICS_CONTENT


@app.get("/models")
def list_models() -> List[Dict[str, Any]]:
    result = []
    for disease in DISEASES:
        metrics_path = MODELS_DIR / disease / "metrics.json"
        if metrics_path.exists():
            with open(metrics_path, encoding="utf-8") as f:
                m = json.load(f)
            result.append({
                "disease": disease,
                "best_model": m.get("best_model"),
                "test_roc_auc": m.get("test_metrics", {}).get("roc_auc"),
                "n_samples": m.get("eda", {}).get("n_samples"),
            })
        else:
            result.append({"disease": disease, "status": "not_trained"})
    return result


@app.get("/features/{disease}")
def feature_schema(disease: DiseaseType) -> Dict[str, Any]:
    if disease not in DISEASES:
        raise HTTPException(404, "Unknown disease")
    return {"disease": disease, "labels": FEATURE_LABELS.get(disease, {})}


@app.get("/metrics/{disease}")
def get_metrics(disease: DiseaseType) -> Dict[str, Any]:
    path = MODELS_DIR / disease / "metrics.json"
    if not path.exists():
        raise HTTPException(404, f"Metrics not found for {disease}. Run training first.")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _parse_body(disease: DiseaseType, body: Dict[str, Any]) -> dict:
    validate_no_pii(body)
    if disease == "heart":
        return HeartFeatures(**body).model_dump()
    return DiabetesFeatures(**body).model_dump()


@app.post("/predict/{disease}")
def predict_risk(
    disease: DiseaseType,
    body: Dict[str, Any] = Body(...),
    x_session_id: Optional[str] = Header(None),
) -> Dict[str, Any]:
    try:
        features = _parse_body(disease, body)
        result = predict(disease, features)
        session = x_session_id or new_session_id()
        audit_log(disease, result["risk_score"], session)
        result["session_id"] = session
        result["disclaimer"] = DISCLAIMER
        return result
    except FileNotFoundError as e:
        raise HTTPException(503, str(e)) from e
    except ValueError as e:
        raise HTTPException(400, str(e)) from e


@app.post("/explain/{disease}")
def explain_risk(
    disease: DiseaseType,
    body: Dict[str, Any] = Body(...),
) -> Dict[str, Any]:
    try:
        features = _parse_body(disease, body)
        pipeline = load_pipeline(disease)
        explanation = explain_prediction(pipeline, disease, features)
        explanation["disclaimer"] = DISCLAIMER
        return explanation
    except FileNotFoundError as e:
        raise HTTPException(503, str(e)) from e
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
