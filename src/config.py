"""Central configuration for Healthcare Detective."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
MODELS_DIR = ROOT / "models"

RANDOM_SEED = 42
TEST_SIZE = 0.2
VAL_SIZE = 0.15

DISEASES = ("heart", "diabetes")

HEART_COLUMNS = [
    "age", "sex", "cp", "trestbps", "chol", "fbs", "restecg",
    "thalach", "exang", "oldpeak", "slope", "ca", "thal",
]
HEART_TARGET = "target"
HEART_CATEGORICAL = ["cp", "restecg", "slope", "thal"]
HEART_NUMERIC = [
    "age", "sex", "trestbps", "chol", "fbs", "thalach", "exang", "oldpeak", "ca",
]

DIABETES_COLUMNS = [
    "pregnancies", "glucose", "blood_pressure", "skin_thickness",
    "insulin", "bmi", "diabetes_pedigree", "age",
]
DIABETES_TARGET = "outcome"
DIABETES_NUMERIC = DIABETES_COLUMNS.copy()

FEATURE_LABELS = {
    "heart": {
        "age": "Age (years)",
        "sex": "Sex (1=male, 0=female)",
        "cp": "Chest pain type (0-3)",
        "trestbps": "Resting blood pressure (mm Hg)",
        "chol": "Serum cholesterol (mg/dl)",
        "fbs": "Fasting blood sugar > 120 mg/dl (1=yes)",
        "restecg": "Resting ECG results (0-2)",
        "thalach": "Max heart rate achieved",
        "exang": "Exercise induced angina (1=yes)",
        "oldpeak": "ST depression induced by exercise",
        "slope": "Slope of peak exercise ST segment",
        "ca": "Number of major vessels (0-3)",
        "thal": "Thalassemia (3=normal, 6=fixed, 7=reversible)",
    },
    "diabetes": {
        "pregnancies": "Number of pregnancies",
        "glucose": "Plasma glucose (mg/dl)",
        "blood_pressure": "Diastolic blood pressure (mm Hg)",
        "skin_thickness": "Triceps skin fold thickness (mm)",
        "insulin": "2-Hour serum insulin (mu U/ml)",
        "bmi": "Body mass index",
        "diabetes_pedigree": "Diabetes pedigree function",
        "age": "Age (years)",
    },
}

DISCLAIMER = (
    "This tool is for research and education only. It is not medical advice, "
    "diagnosis, or treatment. Always consult a qualified healthcare professional."
)
