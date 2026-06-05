# Healthcare Detective — start API, React, and optional Streamlit locally
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

Write-Host "Healthcare Detective — local startup" -ForegroundColor Cyan

if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment..."
    python -m venv .venv
}

& ".\.venv\Scripts\Activate.ps1"

$modelsOk = (Test-Path "models\heart\pipeline.joblib") -and (Test-Path "models\diabetes\pipeline.joblib")
if (-not $modelsOk) {
    Write-Host "Models not found. Downloading data and training..."
    python scripts/download_data.py
    python scripts/train_all.py
}

Write-Host "Starting FastAPI on http://127.0.0.1:8000"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$Root'; .\.venv\Scripts\Activate.ps1; uvicorn api.main:app --reload --port 8000"

Start-Sleep -Seconds 2

Write-Host "Starting React on http://localhost:5173"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$Root\frontend'; npm run dev"

$streamlit = Read-Host "Start Streamlit companion? (y/N)"
if ($streamlit -eq "y") {
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$Root'; .\.venv\Scripts\Activate.ps1; streamlit run streamlit_app/app.py"
}

Write-Host "`nReady:" -ForegroundColor Green
Write-Host "  Dashboard: http://localhost:5173"
Write-Host "  API docs:  http://127.0.0.1:8000/docs"
Write-Host "  Streamlit: http://localhost:8501 (if started)"
