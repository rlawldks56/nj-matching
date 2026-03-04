# 능친 만들기

친구 매칭·채팅 **웹 앱**(Streamlit)입니다.

---

## 실행 방법

### 1. 환경 준비 (최초 1회)

```bash
cd JIAN
pip install -r requirements.txt
```

### 2. 웹 앱 실행

| 방법 | 명령 |
|------|------|
| **실제 Firebase 사용** | `./run_web.sh` 또는 `streamlit run streamlit_app.py` |
| **테스트 모드** (로컬 `test_data.json` 사용) | `./run_test.sh` 또는 `FIREBASE_TEST=1 streamlit run streamlit_app.py` |

- 접속: **http://localhost:8501** (같은 Wi‑Fi의 휴대폰: **http://PC IP:8501**)

### 3. Cursor / VS Code에서

- **Cmd+Shift+P** → **Tasks: Run Task** → **웹 앱 실행 (Streamlit)** 또는 **웹 앱 테스트 모드** 선택

---

## 프로젝트 구조

```
JIAN/
├── streamlit_app.py    # 웹 앱 진입점
├── config.py           # 앱 설정 (Firebase 경로 등)
├── firebase_manager.py # Firebase / 테스트 데이터 처리
├── test_data.json      # 테스트 모드용 로컬 데이터
├── run_web.sh   # 웹 앱 실행
├── run_test.sh  # 웹 앱 테스트 모드 실행
├── .streamlit/config.toml
├── requirements.txt
├── FIREBASE_연결_안내.md
└── README.md
```

---

## Firebase 연결

- **테스트 모드**: `FIREBASE_TEST=1` 로 실행하면 `test_data.json`만 사용합니다.
- **실제 DB**: 프로젝트 폴더에 `firebase_config.json`을 두고 실행합니다.  
  자세한 설정: **FIREBASE_연결_안내.md** 참고.

---

## 웹 배포 (Streamlit Cloud)

1. 이 프로젝트를 GitHub에 푸시
2. [share.streamlit.io](https://share.streamlit.io) → **New app** → 저장소·`streamlit_app.py` 지정 후 Deploy
3. **Settings → Secrets** 에 Firebase 서비스 계정 키 입력 (`FIREBASE_연결_안내.md` 참고)
