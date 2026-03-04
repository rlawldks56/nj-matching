@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 웹 앱 실행 중... http://localhost:8501
python -m streamlit run streamlit_app.py
pause
