# 능친 만들기

학교 친구 매칭·채팅 웹 앱 (Streamlit)

## 로컬 실행

```bash
# 의존성 설치
pip install -r requirements.txt

# 실제 Firebase 사용 (firebase_config.json 또는 Secrets 설정 필요)
streamlit run streamlit_app.py

# 테스트 모드 (로컬 test_data.json 사용)
# Windows PowerShell:
$env:FIREBASE_TEST="1"; streamlit run streamlit_app.py
# macOS/Linux:
FIREBASE_TEST=1 streamlit run streamlit_app.py
```

- **run_web.bat** / **run_web.sh**: 웹 앱 실행 (기본 포트 8501)
- **run_test.sh**: 테스트 모드로 실행 (FIREBASE_TEST=1)

## 배포

Streamlit Cloud 등에 배포 시 Firebase 키는 Secrets에 `firebase` 키로 저장합니다.
