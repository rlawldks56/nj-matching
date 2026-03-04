#!/usr/bin/env bash
# 웹 앱 실행 (Streamlit) — Firebase 연결 시 실제 DB 사용
cd "$(dirname "$0")"
echo "웹 앱 실행 중... http://localhost:8501"
exec streamlit run streamlit_app.py
