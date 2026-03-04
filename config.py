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