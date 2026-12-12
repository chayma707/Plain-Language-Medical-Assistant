@echo off
REM Double-click to start the Plain-Language Medical Assistant
cd /d "%~dp0"
python -m pip install -r requirements.txt
python -m streamlit run app.py
pause
