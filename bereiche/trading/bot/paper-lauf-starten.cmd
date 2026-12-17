@echo off
rem Paper-Probelauf S04 und S05 (Spielgeld). Doppelklick = taeglicher Lauf. Fenster bleibt offen, bis eine Taste gedrueckt wird.
rem Zaehlt NICHT als T2. Keine Orders an einen Broker.
cd /d "%~dp0"
"D:\Programme\python312\python.exe" paper_lauf.py %*
echo.
pause
