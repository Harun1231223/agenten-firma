@echo off
rem Startet das Dashboard der Agenten-Firma (falls es noch nicht laeuft) und oeffnet es im Browser.
cd /d "%~dp0"
set URL=http://localhost:3000

call :laeuft
if %errorlevel%==0 goto oeffnen

echo Dashboard wird gestartet ...
start "Firma-Dashboard (Fenster offen lassen, schliessen = beenden)" /min cmd /c "npm run dashboard"

for /l %%i in (1,1,90) do (
  call :laeuft
  if not errorlevel 1 goto oeffnen
  timeout /t 1 /nobreak >nul
)
echo Das Dashboard startet nicht. Bitte "npm run dashboard" im Ordner agenten-firma ausfuehren und die Meldung ansehen.
pause
exit /b 1

:oeffnen
start "" %URL%
exit /b 0

:laeuft
powershell -NoProfile -Command "try { Invoke-WebRequest -Uri 'http://127.0.0.1:3000' -UseBasicParsing -TimeoutSec 3 | Out-Null; exit 0 } catch { exit 1 }"
exit /b %errorlevel%
