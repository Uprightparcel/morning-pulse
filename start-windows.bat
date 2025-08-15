@echo off
REM Start Morning Pulse (Streamlit) - Windows
setlocal
cd /d "%~dp0"
REM If using a virtualenv called "venv", try to activate it; ignore errors.
IF EXIST "venv\Scripts\activate.bat" (
    call "venv\Scripts\activate.bat"
)
python -m streamlit run app.py
endlocal
