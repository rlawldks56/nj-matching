#!/usr/bin/env bash
# 테스트 모드 + 호스트 연결(0.0.0.0)로 Streamlit 실행
# 같은 네트워크의 다른 기기에서 http://<이 PC IP>:8501 로 접속 가능

cd "$(dirname "$0")"
export FIREBASE_TEST=1
echo "테스트 모드로 실행 (Firebase 대신 test_data.json 사용)"
echo "브라우저: http://localhost:8501"
echo "다른 기기: http://$(hostname -I 2>/dev/null | awk '{print $1}'):8501 또는 http://$(ipconfig getifaddr en0 2>/dev/null):8501"
exec streamlit run streamlit_app.py
