"""Ethics and privacy helpers — no PHI storage."""
import logging
import uuid
from datetime import datetime, timezone
from typing import Optional

logger = logging.getLogger("healthcare_detective.audit")

PII_FIELD_NAMES = frozenset({
    "name", "first_name", "last_name", "email", "phone", "ssn",
    "address", "dob", "date_of_birth", "mrn", "patient_id",
})


def new_session_id() -> str:
    """Generate ephemeral session identifier (not persisted server-side)."""
    return str(uuid.uuid4())


def validate_no_pii(fields: dict) -> None:
    """Reject requests that include obvious PHI field names."""
    lower_keys = {k.lower() for k in fields}
    found = lower_keys & PII_FIELD_NAMES
    if found:
        raise ValueError(f"PII fields are not allowed: {', '.join(sorted(found))}")


def risk_bucket(score: float) -> str:
    if score < 0.33:
        return "low"
    if score < 0.66:
        return "moderate"
    return "high"


def audit_log(
    disease: str,
    risk_score: float,
    session_id: Optional[str] = None,
) -> None:
    """Log minimal audit entry — no feature values."""
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "disease": disease,
        "risk_bucket": risk_bucket(risk_score),
        "session_id": session_id or "anonymous",
    }
    logger.info("prediction_audit %s", entry)


ETHICS_CONTENT = {
    "title": "Ethics & Patient Privacy",
    "principles": [
        {
            "name": "No PHI collection",
            "detail": "We never collect names, addresses, MRNs, or government IDs. "
            "Only de-identified clinical measurements you enter voluntarily.",
        },
        {
            "name": "Local processing",
            "detail": "Predictions run on your machine. Patient inputs are not sent to "
            "external cloud APIs in this local deployment.",
        },
        {
            "name": "De-identified training data",
            "detail": "Models are trained on public UCI datasets (Cleveland Heart Disease, "
            "Pima Indians Diabetes) with no real patient identities.",
        },
        {
            "name": "Transparency",
            "detail": "SHAP explanations show which features influenced each prediction. "
            "This is an educational risk estimator, not a clinical diagnosis.",
        },
        {
            "name": "Fairness awareness",
            "detail": "The Pima Indians dataset reflects a specific population and may not "
            "generalize. Always consider demographic bias when interpreting results.",
        },
        {
            "name": "Data minimization",
            "detail": "We store only model artifacts and aggregate metrics — never your "
            "session inputs on the server. Browser history uses sessionStorage only.",
        },
    ],
    "disclaimer": (
        "Healthcare Detective is for research and education. It does not provide "
        "medical advice, diagnosis, or treatment. Consult a licensed clinician for "
        "health decisions."
    ),
}
