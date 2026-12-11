@echo off
cd /d "%~dp0"
where python >nul 2>&1 || (echo [ERROR] Python 3 is required. & exit /b 1)
if not exist .venv python -m venv .venv || exit /b 1
.venv\Scripts\python -m pip install -q -r requirements.txt || exit /b 1
where gcloud >nul 2>&1 || (echo [ERROR] Install Google Cloud CLI. & exit /b 1)
findstr /i /c:"disable_telemetry=yes" config\agent.ini >nul && gcloud config set disable_usage_reporting true
echo Setup complete. Next: gcloud auth application-default login, then edit config\agent.ini
