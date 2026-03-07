# 앱 설정
import os

APP_WIDTH = 800
APP_HEIGHT = 800

# 폰트 설정
FONT_FAMILY = "Pretendard"
TITLE_FONT_SIZE = 24
CONTENT_FONT_SIZE = 14

# Firebase 설정
FIREBASE_CONFIG = "firebase_config.json"  # 서비스 계정 키 파일 경로
COLLECTION_NAME = "students"  # Firestore 컬렉션 이름
# 테스트 모드: 환경변수 FIREBASE_TEST=1 이면 테스트 모드(로컬 test_data.json 사용)
FIREBASE_TEST_MODE = os.environ.get("FIREBASE_TEST", "").strip() == "1"

# 데이터베이스 설정
DATABASE_URL = "https://neungchin-ae05a.firebaseio.com"

# 관리자(신고 검토·계정 처리): 이 이메일 목록에 있는 사용자만 관리자 페이지 접근
ADMIN_EMAILS = ["neungju@h.jne.go.kr"]  # 필요 시 추가
# 신고 접수 시 안내용 관리자 이메일 (mailto 링크 등)
REPORT_TO_EMAIL = ADMIN_EMAILS[0] if ADMIN_EMAILS else "neungju@h.jne.go.kr"

# 가입 허용 이메일: 학교 구글 계정 등 (이 suffix로 끝나는 이메일만 가입 가능)
ALLOWED_EMAIL_SUFFIXES = ["@h.jne.go.kr", "@jne.go.kr"]