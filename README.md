# Healthcare Detective

**Healthcare Predictive Analytics — Disease Risk Detection**

A portfolio-grade application that estimates **heart disease** and **diabetes** risk from clinical features using UCI datasets, normalized ML pipelines, classification with feature importance (SHAP), and a privacy-first ethical design.

> **Disclaimer:** This project is for **research and education only**. It is not medical advice, diagnosis, or treatment. Always consult a qualified healthcare professional.

## Features

- **Dual-disease models** — Heart (Cleveland UCI) and Diabetes (Pima Indians UCI)
- **Normalized pipelines** — Median imputation, standard scaling, one-hot encoding (heart)
- **Model comparison** — Logistic Regression, Random Forest, XGBoost (best selected by ROC-AUC)
- **Explainability** — SHAP per-prediction drivers + permutation importance globally
- **React dashboard** — Risk gauge, what-if simulator, model insights, data explorer, dark mode
- **Streamlit companion** — Quick ML exploration without Node.js
- **Ethics built-in** — No PHI fields, local processing, audit logging without feature values

## Architecture

```mermaid
flowchart LR
  UCI[UCI datasets] --> Norm[Normalize]
  Norm --> Train[Train models]
  Train --> Models[joblib pipelines]
  Models --> API[FastAPI]
  API --> React[React UI]
  Models --> Streamlit[Streamlit]
```

## Quick start (Windows)

```powershell
cd "c:\healthcare detective"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python scripts/download_data.py
python scripts/train_all.py

# Terminal 1 — API
uvicorn api.main:app --reload --port 8000

# Terminal 2 — React
cd frontend
npm install
npm run dev

# Optional — Streamlit
streamlit run streamlit_app/app.py
```

Or use the helper script (after `pip install` and `npm install` in frontend):

```powershell
.\scripts\run_local.ps1
```

| Service    | URL |
|-----------|-----|
| Dashboard | http://localhost:5173 |
| API docs  | http://127.0.0.1:8000/docs |
| Streamlit | http://localhost:8501 |

## Datasets

| Disease | Dataset | Source |
|---------|---------|--------|
| Heart | Cleveland Heart Disease | [UCI](https://archive.ics.uci.edu/dataset/45/heart+disease) |
| Diabetes | Pima Indians Diabetes | [UCI](https://archive.ics.uci.edu/dataset/228/pima+indians+diabetes) |

Run `python scripts/download_data.py` to fetch data into `data/raw/`.

## Ethics & privacy

- No collection of names, MRNs, addresses, or government IDs
- Predictions run locally; inputs are not sent to external APIs
- Training uses de-identified public UCI data only
- API audit logs record only disease, risk bucket, and session ID — not feature values
- Browser case history stored in `sessionStorage` only

See the **Ethics & Privacy** page in the dashboard or `GET /ethics` on the API.

## Project structure

```
├── api/                 # FastAPI backend
├── frontend/            # React + Vite + Tailwind
├── streamlit_app/       # Streamlit ML explorer
├── src/                 # Data, training, explainability
├── scripts/             # Download, train, run_local
├── data/raw/            # UCI CSVs (gitignored)
└── models/              # Trained pipelines + metrics.json
```

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/models` | Model summary |
| GET | `/metrics/{disease}` | Full metrics + EDA |
| POST | `/predict/{disease}` | Risk prediction |
| POST | `/explain/{disease}` | SHAP explanation |
| GET | `/ethics` | Ethics content |

## Future work

- Docker Compose packaging
- FHIR-based record normalization
- Federated learning for multi-site training

## License

MIT — use responsibly in educational contexts.
