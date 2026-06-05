import type { Disease } from "../api";

export const HEART_DEFAULTS: Record<string, number> = {
  age: 54, sex: 1, cp: 2, trestbps: 130, chol: 246,
  fbs: 0, restecg: 1, thalach: 150, exang: 0,
  oldpeak: 1.0, slope: 1, ca: 0, thal: 3,
};

export const DIABETES_DEFAULTS: Record<string, number> = {
  pregnancies: 2, glucose: 120, blood_pressure: 70,
  skin_thickness: 20, insulin: 80, bmi: 28.5,
  diabetes_pedigree: 0.35, age: 35,
};

export const FEATURE_LABELS: Record<Disease, Record<string, string>> = {
  heart: {
    age: "Age (years)",
    sex: "Sex (1=male, 0=female)",
    cp: "Chest pain type (0-3)",
    trestbps: "Resting blood pressure (mm Hg)",
    chol: "Serum cholesterol (mg/dl)",
    fbs: "Fasting blood sugar > 120 mg/dl",
    restecg: "Resting ECG results (0-2)",
    thalach: "Max heart rate achieved",
    exang: "Exercise induced angina",
    oldpeak: "ST depression (exercise)",
    slope: "Slope of peak exercise ST segment",
    ca: "Major vessels colored by fluoroscopy",
    thal: "Thalassemia",
  },
  diabetes: {
    pregnancies: "Number of pregnancies",
    glucose: "Plasma glucose (mg/dl)",
    blood_pressure: "Diastolic blood pressure (mm Hg)",
    skin_thickness: "Triceps skin fold (mm)",
    insulin: "2-Hour serum insulin",
    bmi: "Body mass index",
    diabetes_pedigree: "Diabetes pedigree function",
    age: "Age (years)",
  },
};

export function getDefaults(disease: Disease): Record<string, number> {
  return disease === "heart" ? { ...HEART_DEFAULTS } : { ...DIABETES_DEFAULTS };
}
