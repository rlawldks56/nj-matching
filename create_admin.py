# -*- coding: utf-8 -*-
"""
관리자 계정을 회원가입 없이 미리 생성하는 스크립트.
- 테스트 모드(FIREBASE_TEST=1): test_data.json에 관리자 추가
- 실제 DB: Firestore에 관리자 프로필 추가 (firebase_config.json 필요)

실행 후 로그인 시 사용할 값이 출력됩니다.
"""
import os
import sys
import json
import uuid
from datetime import datetime

# 프로젝트 루트
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 관리자 기본 프로필 (config.ADMIN_EMAILS 기준)
ADMIN_DEFAULT_NAME = "관리자"
ADMIN_DEFAULT_NICKNAME = "admin"
ADMIN_DEFAULT_INSTAGRAM = "admin"  # 로그인 시 @admin 입력
ADMIN_DEFAULT_GRADE = "1"
ADMIN_DEFAULT_GENDER = "남자"
ADMIN_DEFAULT_MBTI = "ENFP"


def get_admin_emails():
    try:
        from config import ADMIN_EMAILS
        return [e.strip() for e in (ADMIN_EMAILS or []) if e and str(e).strip()]
    except Exception:
        return []


def create_admin_in_test_data():
    """test_data.json에 관리자 추가 (FIREBASE_TEST=1)"""
    from firebase_manager import FirebaseManager
    base_dir = os.path.dirname(os.path.abspath(__file__))
    test_file = os.path.join(base_dir, "test_data.json")

    admins = get_admin_emails()
    if not admins:
        print("config.ADMIN_EMAILS가 비어 있습니다.")
        return False

    # 기존 파일 로드 또는 기본 구조
    if os.path.exists(test_file):
        with open(test_file, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = {
            "students": [],
            "matchings": [],
            "matching_attempts": {},
            "messages": [],
            "instagram_share_requests": [],
            "reports": [],
            "banned_emails": [],
        }

    students = data.get("students", [])
    existing_emails = {(s.get("email") or "").strip().lower() for s in students}
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    added = 0

    for email in admins:
        email_clean = email.strip().lower()
        if not email_clean:
            continue
        if email_clean in existing_emails:
            print(f"이미 존재함 (테스트 데이터): {email}")
            continue
        profile = {
            "user_id": str(uuid.uuid4()),
            "email": email.strip(),
            "name": ADMIN_DEFAULT_NAME,
            "nickname": ADMIN_DEFAULT_NICKNAME,
            "instagram": ADMIN_DEFAULT_INSTAGRAM,
            "grade": ADMIN_DEFAULT_GRADE,
            "gender": ADMIN_DEFAULT_GENDER,
            "mbti": ADMIN_DEFAULT_MBTI,
            "created_at": now,
            "last_active_at": now,
        }
        students.append(profile)
        existing_emails.add(email_clean)
        added += 1
        print(f"추가함 (테스트 데이터): {email}")

    if added == 0:
        return True

    data["students"] = students
    with open(test_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"test_data.json 저장 완료. 관리자 {added}명 추가.")
    return True


def create_admin_in_firebase():
    """Firestore에 관리자 프로필 추가"""
    try:
        from firebase_manager import FirebaseManager
        from config import FIREBASE_TEST_MODE
    except ImportError as e:
        print(f"import 오류: {e}")
        return False

    if FIREBASE_TEST_MODE:
        return create_admin_in_test_data()

    admins = get_admin_emails()
    if not admins:
        print("config.ADMIN_EMAILS가 비어 있습니다.")
        return False

    try:
        fb = FirebaseManager(test_mode=False)
        if getattr(fb, "test_mode", True):
            print("Firebase 연결 실패로 테스트 모드로 동작 중. FIREBASE_TEST=1 로 실행하면 test_data.json에 추가됩니다.")
            return create_admin_in_test_data()
    except Exception as e:
        print(f"Firebase 연결 실패: {e}")
        print("FIREBASE_TEST=1 로 실행하면 test_data.json에 관리자를 추가합니다.")
        return False

    users = fb.get_all_users()
    existing_emails = {(u.get("email") or "").strip().lower() for u in users}
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    added = 0

    for email in admins:
        email_clean = email.strip().lower()
        if not email_clean:
            continue
        if email_clean in existing_emails:
            print(f"이미 존재함 (Firestore): {email}")
            continue
        profile = {
            "email": email.strip(),
            "name": ADMIN_DEFAULT_NAME,
            "nickname": ADMIN_DEFAULT_NICKNAME,
            "instagram": ADMIN_DEFAULT_INSTAGRAM,
            "grade": ADMIN_DEFAULT_GRADE,
            "gender": ADMIN_DEFAULT_GENDER,
            "mbti": ADMIN_DEFAULT_MBTI,
            "created_at": now,
        }
        uid = fb.save_profile(profile)
        if uid:
            existing_emails.add(email_clean)
            added += 1
            print(f"추가함 (Firestore): {email}")

    if added:
        print(f"Firestore에 관리자 {added}명 추가 완료.")
    return True


def main():
    print("=== 관리자 계정 사전 생성 ===\n")
    test_mode = os.environ.get("FIREBASE_TEST", "").strip() == "1"
    if test_mode:
        print("FIREBASE_TEST=1 → test_data.json에 추가합니다.\n")
        ok = create_admin_in_test_data()
    else:
        print("Firestore에 추가합니다. (firebase_config.json 필요)\n")
        ok = create_admin_in_firebase()

    if ok:
        print("\n--- 로그인 시 아래 정보를 그대로 입력하세요 ---")
        print("  이메일:", get_admin_emails()[0] if get_admin_emails() else "(config 확인)")
        print("  이름:", ADMIN_DEFAULT_NAME)
        print("  별명:", ADMIN_DEFAULT_NICKNAME)
        print("  인스타그램 아이디: @" + ADMIN_DEFAULT_INSTAGRAM)
        print("--------------------------------------------\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
