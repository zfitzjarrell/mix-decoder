@echo off
REM Change directory to the project location (hardcoded to allow moving this script)
cd /d "C:\Users\zfitz\.gemini\antigravity\scratch\audio_analysis_app"

REM Check if venv exists
if not exist venv\Scripts\pythonw.exe (
    echo Virtual environment not found. Please ensure instructions were followed.
    pause
    exit /b
)

REM Run the GUI using pythonw (no console window)
start "" venv\Scripts\pythonw.exe gui.py
