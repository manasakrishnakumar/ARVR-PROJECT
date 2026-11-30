@echo off
rem One-click start for the demo: backend (port 8000), web app (port 5173) and the browser.
rem Then open unity-client in Unity Hub, open the RehabRoom scene and press Play.
cd /d "%~dp0"
if not exist "backend\.venv\Scripts\python.exe" (
  echo The backend environment is missing. See docs\installation.md, or run scripts\setup.ps1 first.
  pause
  exit /b 1
)
if not exist "frontend\node_modules" (
  echo The web packages are missing. Run "npm install" inside the frontend folder first.
  pause
  exit /b 1
)
start "ARVR backend (keep open)" cmd /k "backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --port 8000"
start "ARVR web app (keep open)" cmd /k "cd frontend && npm run dev -- --port 5173"
echo Waiting for the servers...
timeout /t 10 /nobreak >nul
start "" http://localhost:5173
echo.
echo Web app: http://localhost:5173
echo Unity: open unity-client, open Assets\Scenes\RehabRoom.unity and press Play.
echo Close the two server windows to stop.
pause
