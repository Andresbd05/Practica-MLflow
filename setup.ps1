# Entorno del ejercicio de homicidios por zona (Windows PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Write-Host "Listo. Desde esta carpeta:"
Write-Host "  `$env:MLFLOW_TRACKING_URI='sqlite:///mlflow.db'"
Write-Host "  python src/train.py"
Write-Host "  python src/register.py"
Write-Host "  mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5000"
