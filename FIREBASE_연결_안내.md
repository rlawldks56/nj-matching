# Firebase 연결 방법

이 프로젝트는 **Firestore**를 사용합니다. 아래 순서대로 하면 연결할 수 있어요.

---

## 1. Firebase 콘솔에서 프로젝트 준비

1. **https://console.firebase.google.com** 접속 후 로그인
2. 기존 프로젝트 선택 또는 **새 프로젝트 만들기**
3. (선택) **Firestore Database** 생성  
   - 왼쪽 메뉴 **Build → Firestore Database**  
   - **데이터베이스 만들기** → 테스트 모드 또는 본인 규칙 설정

---

## 2. 서비스 계정 키 받기

1. Firebase 콘솔에서 **⚙️ 프로젝트 설정** (휴지통 옆 톱니바퀴) 클릭
2. **서비스 계정** 탭 이동
3. **Firebase Admin SDK** 섹션에서 **새 비공개 키 생성** 클릭  
   → JSON 파일이 다운로드됩니다 (예: `neungchin-ae05a-firebase-adminsdk-xxxxx.json`)

---

## 3. 로컬에서 연결 (내 컴퓨터 / Cursor)

### 방법 A: JSON 파일 그대로 쓰기

1. 다운로드한 JSON 파일 이름을 **`firebase_config.json`** 으로 바꿉니다.
2. 이 파일을 **프로젝트 폴더(JIAN)** 안에 넣습니다.  
   (streamlit_app.py, config.py가 있는 곳과 같은 폴더)
3. **테스트 모드 끄고** 실행합니다.  
   - 터미널에서:
   ```bash
   # FIREBASE_TEST 설정 없이 실행 (또는 FIREBASE_TEST=0)
   streamlit run streamlit_app.py
   ```
   - 데스크톱 앱(main.py)도 같은 폴더에서 실행하면 `firebase_config.json`을 찾습니다.

### 방법 B: config.py에서 경로 지정

`config.py`에서 서비스 계정 파일 경로를 바꿀 수 있습니다.

```python
# config.py
FIREBASE_CONFIG = "firebase_config.json"   # 기본값
# 또는 절대 경로 예:
# FIREBASE_CONFIG = "/Users/내이름/Downloads/내프로젝트-firebase-adminsdk-xxxxx.json"
```

---

## 4. Streamlit Cloud(웹 배포)에서 연결

웹에 배포한 앱에서 실제 Firebase를 쓰려면 **Secrets**에 키를 넣어야 합니다.

1. **https://share.streamlit.io** → 본인 앱 선택 → **Settings** → **Secrets**
2. 다운로드한 **서비스 계정 JSON**을 열어서, 아래 항목을 **TOML** 형식으로 옮깁니다.

```toml
[firebase]
type = "service_account"
project_id = "여기에_JSON의_project_id_값"
private_key_id = "여기에_private_key_id_값"
private_key = "-----BEGIN PRIVATE KEY-----\n여기에_한줄씩_넣되_줄바꿈은_\\n으로\n-----END PRIVATE KEY-----\n"
client_email = "여기에_client_email_값"
client_id = "여기에_client_id_값"
auth_uri = "https://accounts.google.com/o/oauth2/auth"
token_uri = "https://oauth2.googleapis.com/token"
auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
client_x509_cert_url = "여기에_client_x509_cert_url_값"
```

3. **Save** 후 앱 **재실행(Rerun)** 또는 새로고침

이렇게 하면 `streamlit_app.py`가 `st.secrets["firebase"]`로 이 설정을 읽어서 Firebase에 연결합니다.

---

## 5. config.py 확인

`config.py`에 **데이터베이스 URL**이 맞는지 확인하세요.

```python
# config.py
DATABASE_URL = "https://neungchin-ae05a.firebaseio.com"  # 본인 프로젝트 ID에 맞게
```

- **Firestore**만 쓸 때도 Admin SDK 초기화에 `databaseURL`이 필요할 수 있어서,  
  **Realtime Database** URL 형식(`https://프로젝트ID.firebaseio.com`)을 그대로 두면 됩니다.  
- 프로젝트 ID가 다르면 `https://본인프로젝트ID.firebaseio.com` 로 바꾸세요.

---

## 6. 자주 나오는 오류와 해결

| 오류 메시지 | 원인 | 해결 |
|-------------|------|------|
| **Firebase 설정 파일을 찾을 수 없습니다** | `firebase_config.json`이 프로젝트 폴더에 없거나 이름/경로가 다름 | `streamlit_app.py`, `config.py`가 있는 **같은 폴더**에 `firebase_config.json` 두기. 파일 이름 정확히 확인. |
| **Firebase 인증 정보가 올바르지 않습니다** / **Invalid PEM** | JSON 내용이 잘못됨. `private_key` 줄바꿈이 깨졌거나 따옴표 누락 | JSON 파일을 **다시 다운로드**해서 덮어쓰기. 메모장 등으로 수정했다면 `\n`을 실제 줄바꿈으로 바꾸지 말고 그대로 두기. |
| **project_id / credential** 관련 오류 | 서비스 계정 JSON의 프로젝트와 config.py의 DATABASE_URL 불일치 | `config.py`의 `DATABASE_URL`을 `https://본인프로젝트ID.firebaseio.com` 형식으로 수정. JSON의 `project_id`와 동일한 ID 사용. |
| **Permission denied** / **403** | Firestore 규칙 또는 서비스 계정 권한 부족 | Firebase 콘솔 → Firestore → 규칙에서 테스트 모드 또는 적절한 규칙 설정. 서비스 계정에 편집 권한 있는지 확인. |

연결 실패 시 앱은 **테스트 모드**로 돌아가며 로컬 `test_data.json`만 사용합니다. 터미널에서 실행하면 상세 오류(stack trace)가 출력되므로, 오류 원인 확인 시 `streamlit run streamlit_app.py`를 터미널에서 실행해 보세요.

---

## 7. 연결 여부 확인

- **연결 성공 시**: 터미널에 `Firebase 앱 초기화 성공`, `Firestore 클라이언트 생성 성공` 로그가 뜹니다.  
  앱에서 프로필 저장·매칭·채팅이 동작합니다.
- **연결 실패 시**:  
  - `Firebase 설정 파일을 찾을 수 없습니다` → `firebase_config.json` 경로와 파일 이름 확인  
  - `Firebase 인증 정보가 올바르지 않습니다` → JSON 내용(키, 따옴표, 줄바꿈) 확인  
  - 그 외 오류 시 **테스트 모드**로 자동 전환되며, 로컬 `test_data.json`만 사용됩니다.

---

## 요약

| 사용처           | 필요한 것 |
|------------------|-----------|
| 로컬 / Cursor    | 프로젝트 폴더에 `firebase_config.json` (서비스 계정 JSON), 테스트 모드 끄기 |
| Streamlit Cloud  | Settings → Secrets에 `[firebase]` 서비스 계정 항목 TOML로 입력 |

**보안**: `firebase_config.json`은 `.gitignore`에 있으므로 Git에 올라가지 않습니다. 절대 GitHub 등에 JSON 파일을 올리지 마세요.
