@echo off
setlocal

REM ──────────────────────────────────────────────
REM  Kurexa – Restart both servers (Windows)
REM  Run from the project root: start.bat
REM ──────────────────────────────────────────────

cd /d "%~dp0"

echo Stopping existing Kurexa services...

for %%P in (8080 8501) do (
    powershell -NoProfile -ExecutionPolicy Bypass -Command "$port=%%P; $connections=Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue; foreach($connection in $connections){ $processId=$connection.OwningProcess; if($processId){ Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue } }"
)

timeout /t 2 /nobreak >nul

echo Starting Kurexa API (FastAPI) on port 8080...
start "Kurexa-API" cmd /k "cd /d "%~dp0" && ".venv\Scripts\python.exe" -m uvicorn api.main:app --host 127.0.0.1 --port 8080 --reload"

timeout /t 3 /nobreak >nul

echo Starting Kurexa UI (Streamlit) on port 8501...
start "Kurexa-UI" cmd /k "cd /d "%~dp0" && ".venv\Scripts\python.exe" -m streamlit run ui/app.py --server.port 8501 --server.address 127.0.0.1"

echo.
echo ✅  Kurexa is starting up!
echo    API:  http://127.0.0.1:8080
echo    Docs: http://127.0.0.1:8080/docs
echo    UI:   http://127.0.0.1:8501
echo.
pause
