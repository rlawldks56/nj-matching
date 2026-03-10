# -*- coding: utf-8 -*-
"""
능친 만들기 - Streamlit 웹 버전
인터넷 주소로 접속해서 사용할 수 있습니다.
"""

import streamlit as st
import random
import uuid
from datetime import datetime
import sys
import os
from urllib.parse import quote

# 프로젝트 루트를 path에 추가
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 페이지 설정 — Streamlit 규칙상 맨 먼저 호출
st.set_page_config(
    page_title="능친 만들기",
    page_icon="💝",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Streamlit Cloud: Secrets에 firebase 키가 있으면 실데이터, 없으면 테스트 모드
try:
    from firebase_manager import FirebaseManager
    from config import FIREBASE_TEST_MODE
    _cred_dict = None
    try:
        if hasattr(st, "secrets") and st.secrets.get("firebase"):
            _cred_dict = dict(st.secrets["firebase"])
    except Exception:
        pass
    _fm = FirebaseManager(test_mode=FIREBASE_TEST_MODE, credential_dict=_cred_dict)
except Exception as e:
    st.warning("Firebase 연결에 실패했습니다. 테스트 모드로 진행합니다.")
    st.caption("오류 해결: FIREBASE_연결_안내.md 참고. 파일 경로·JSON 형식·project_id·DATABASE_URL 확인.")
    try:
        _fm = FirebaseManager(test_mode=True)
    except Exception:
        _fm = None

# ---------- 첨부 이미지 색상 팔레트: 미색·파스텔 핑크 톤 (따뜻하고 아늑한 분위기) ----------
# 팔레트: 크림(#FDF8F5) → 연한 파스텔 핑크(#FAF0F0, #F2DDDF) → 더스티 로즈(#D4A5A5)
APP_CSS = """
<style>
    /* Streamlit 상단 툴바(Deploy 버튼 등) 제거 */
    header[data-testid="stHeader"] { display: none !important; }
    .stAppToolbar, [class*="stAppToolbar"], [class*="e3g0k5y2"] { display: none !important; }
    .stAppHeader, [class*="stAppHeader"] { display: none !important; }
    div[data-testid="stAppViewContainer"] > header { display: none !important; }
    
    /* 배경: 이미지 팔레트 그라데이션 (크림 → 연한 핑크) */
    .stApp {
        background: linear-gradient(180deg, #FDF8F5 0%, #FAF0F0 35%, #F2DDDF 70%, #E8CFD3 100%);
        min-height: 100vh;
    }
    
    /* 상단 헤더: 밝은 미색 배경 + 검정 텍스트 */
    .hola-header {
        background: #FDF8F5;
        border-radius: 0 0 24px 24px;
        padding: 1.5rem 1.25rem;
        margin: -1rem -1rem 1.5rem -1rem;
        box-shadow: 0 2px 12px rgba(212, 165, 165, 0.15);
        color: #1a1a1a;
        text-align: center;
        border-bottom: 1px solid rgba(212, 165, 165, 0.2);
    }
    .hola-header h1 { font-size: 1.75rem; font-weight: 700; margin: 0; letter-spacing: -0.02em; color: #1a1a1a; }
    .hola-header p { font-size: 0.9rem; margin: 0.35rem 0 0 0; color: #4a4a4a; }
    
    /* 카드: 밝은 미색/연한 핑크 톤 + 부드러운 그림자 */
    .hola-card {
        background: rgba(253, 248, 245, 0.95);
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 10px rgba(212, 165, 165, 0.1);
        border: 1px solid rgba(212, 165, 165, 0.15);
    }
    .hola-card-highlight {
        background: rgba(250, 240, 240, 0.98);
        border: 1px solid rgba(212, 165, 165, 0.2);
        box-shadow: 0 2px 12px rgba(212, 165, 165, 0.12);
    }
    
    .nav-spacer { height: 72px; }
    
    /* Primary 버튼: 더스티 로즈(따뜻한 핑크) 배경 */
    .stButton > button[kind="primary"] { 
        background: #D4A5A5 !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.6rem 1.5rem !important;
        font-weight: 600 !important;
        box-shadow: 0 2px 8px rgba(212, 165, 165, 0.35) !important;
    }
    .stButton > button[kind="primary"]:hover {
        background: #C99B9B !important;
        box-shadow: 0 4px 12px rgba(212, 165, 165, 0.4) !important;
    }
    
    /* Secondary: 밝은 미색 배경 + 더스티 로즈 테두리, 한 줄 표시 */
    .stButton > button {
        border-radius: 12px !important;
        font-weight: 500 !important;
        transition: all 0.2s ease !important;
        background: #FDF8F5 !important;
        color: #1a1a1a !important;
        border: 1.5px solid #D4A5A5 !important;
        padding: 0.4rem 0.9rem !important;
        min-height: 40px !important;
        font-size: 0.9rem !important;
        white-space: nowrap !important;
    }
    .stButton > button:hover {
        background: #FAF0F0 !important;
        border-color: #C99B9B !important;
    }
    
    .stButton > button[kind="primary"] { border: none !important; padding: 0.6rem 1.5rem !important; min-height: auto !important; }
    
    /* 입력 필드: 밝은 배경 + 핑크 톤 테두리 */
    .stTextInput > div > div > input { 
        border-radius: 12px !important; 
        border: 1px solid rgba(212, 165, 165, 0.3) !important; 
        background: #FDF8F5 !important;
    }
    .stSelectbox > div { border-radius: 12px !important; }
    
    hr { border: none; height: 1px; background: rgba(212, 165, 165, 0.2); margin: 1.25rem 0 !important; }
    
    /* 섹션 제목: 검정 (가독성 유지) */
    .hola-section-title { font-size: 1.1rem; font-weight: 700; color: #1a1a1a; margin-bottom: 0.75rem; }
    
    /* 프로모션/강조: 팔레트의 더스티 로즈 */
    .promo-badge { background: #D4A5A5; color: white; padding: 0.25rem 0.6rem; border-radius: 8px; font-size: 0.85rem; font-weight: 600; }
    
    [data-testid="stChatMessage"] { 
        border-radius: 16px !important; 
        padding: 0.75rem 1rem !important;
        box-shadow: 0 2px 8px rgba(212, 165, 165, 0.12) !important;
    }
    
    .block-container { max-width: 480px; margin: 0 auto; padding: 1rem 1.25rem 5rem 1.25rem !important; }
</style>
"""
HOLA_CSS = APP_CSS
st.markdown(HOLA_CSS, unsafe_allow_html=True)

# 세션 상태 초기화 (한 번만)
_defaults = {
    "page": "start",
    "profile_data": None,
    "mbti_answers": [],
    "mbti_step": 0,
    "saved_login_name": "",
    "saved_login_nickname": "",
    "saved_login_insta": "@",
    "saved_login_email": "",
    "chat_messages_cache": {},
    "chat_other_cache": {},
    "delete_friend_confirm": None,
    "show_report_form": False,
}
for k, v in _defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

MBTI_QUESTIONS = [
    {"q": "시험이 끝난 후 귀사하였다. 기숙사에 왔을 때 나는?", "a": ["시험도 끝났는데 놀아야지!! 애들 방으로 놀러가야지~~", "애들이랑 노는 것도 좋지만 오늘은 혼자 쉬어야지 침대와 몰아일체!"], "t": ["E", "I"]},
    {"q": "기숙사 방을 옮기고 새로 세팅을 할 때 나는?", "a": ["있는 그대로 사용한다. 필요한 거만 쓰면 되지", "나만의 취향과 생활습관에 맞춰서 효율적으로 세팅해야지."], "t": ["S", "N"]},
    {"q": "친구가 시험을 망쳤다고 울고 있다. 이때 나는?", "a": ["속상했겠다ㅠㅠ 다음엔 더 잘할 수 있을거야!!", "너가 더 노력하면 다음에 더 잘되겠지 일단 에쏠부터 가자"], "t": ["F", "T"]},
    {"q": "시험 일주일 전!! 이때 나의 상태는?", "a": ["한건 많은 것 같은데 플래너는 텅 비었음..", "내일 플래너까지 세워져 있고 앞으로의 계획이 완벽!!"], "t": ["P", "J"]},
]
MBTI_DESC = {
    "ENFP": "능주 핵인싸, 기숙사 복도만 걸어도 친구생김", "ENTP": "공부하다가 창업 아이템 생각해냄",
    "ESFP": "쉬는 시간 = 복도 런웨이", "ESTP": "공부? 일단 이것만 보고",
    "INFP": "계획은 잘 세움, 실천은 내일", "INFJ": "조용한데 친해지면 투머치토커",
    "ISFP": "방 꾸미기에 진심, 자기 혼자 인스타 감성", "ISTP": "무심한 해결사, 기숙사 맥가이버",
    "INTP": "단어 외우다가 존재 이유에 대해 고민함", "INTJ": "시험계획은 3주 전에 완성, 실천도 함",
    "ISTJ": "매일 같은 루틴으로 삶, 루틴 깨지면 멘붕", "ESTJ": "자습 때 말하는 애들이 세상에서 제일 싫음",
    "ENFJ": "기숙사 엄마상, 찾았다 우리엄마", "ESFJ": "우리 반 분위기는 내가 책임진다.",
    "ISFJ": "쟤 청소 진짜 열심히 한다. 에서 쟤", "ENTJ": "실행력 10000%"
}

def firebase():
    return _fm

# ---------- 캐시: 같은 세션 내 반복 호출 감소 ----------
def _get_cached_users():
    """세션 캐시된 사용자 목록 (없으면 조회 후 저장). 무효화는 _invalidate_caches() 호출 시."""
    if not firebase():
        return {}
    cache = getattr(st.session_state, "_cache_users", None)
    if cache is not None:
        return cache
    users = firebase().get_all_users()
    st.session_state._cache_users = {u.get("user_id"): u for u in users}
    return st.session_state._cache_users

def _get_cached_matchings(user_id):
    """해당 user_id의 매칭 목록 캐시."""
    if not firebase() or not user_id:
        return []
    cache = getattr(st.session_state, "_cache_matchings", None)
    uid = getattr(st.session_state, "_cache_matchings_uid", None)
    if cache is not None and uid == user_id:
        return cache
    matchings = firebase().get_matchings_for_user(user_id)
    st.session_state._cache_matchings = matchings
    st.session_state._cache_matchings_uid = user_id
    return matchings

def _invalidate_caches():
    """매칭/사용자 변경 시 캐시 무효화 (수락·거절·삭제·요청 전송 등)."""
    for key in ("_cache_users", "_cache_matchings", "_cache_matchings_uid"):
        if key in st.session_state:
            del st.session_state[key]

# ---------- 보안: XSS·URL 인젝션 방지 ----------
def _escape_html(text, max_len=200):
    """HTML/마크다운에 넣을 사용자·DB 입력 이스케이프"""
    if text is None:
        return ""
    s = str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&#39;")
    return s[:max_len] if len(s) > max_len else s

def _sanitize_instagram_id(value):
    """인스타 URL 경로용: 영숫자·밑줄·점만 허용 (javascript: 등 차단)"""
    if not value:
        return ""
    s = (value or "").strip().lstrip("@")
    return "".join(c for c in s if c.isalnum() or c in "._")[:80]

def render_hola_header(title, subtitle=""):
    """Hola 스타일 상단 그라데이션 헤더 (title/subtitle 이스케이프)"""
    safe_title = _escape_html(title, 100)
    safe_sub = _escape_html(subtitle, 150)
    sub = f'<p>{safe_sub}</p>' if safe_sub else ''
    st.markdown(f'<div class="hola-header"><h1>{safe_title}</h1>{sub}</div>', unsafe_allow_html=True)

def render_bottom_nav(current_page):
    """하단 네비게이션 - 홈/찾기/알림/채팅/친구 (알림 있으면 숫자 배지)"""
    st.markdown('<div class="nav-spacer"></div>', unsafe_allow_html=True)
    # 미확인 알림 개수 (친구 요청 pending)
    noti_count = 0
    pd = st.session_state.get("profile_data")
    if pd:
        try:
            matchings = _get_cached_matchings(pd.get("user_id"))
            noti_count = len([m for m in matchings if m.get("receiver_id") == pd.get("user_id") and m.get("status") == "pending"])
        except Exception:
            pass
    noti_label = f"💌 ({noti_count})" if noti_count > 0 else "💌"
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        if st.button("💝", key="nav_home", use_container_width=True, type="primary" if current_page == "home" else "secondary"):
            st.session_state.page = "home"; st.rerun()
    with c2:
        if st.button("🔍", key="nav_match", use_container_width=True, type="primary" if current_page == "matching" else "secondary"):
            st.session_state.page = "matching"; st.rerun()
    with c3:
        if st.button(noti_label, key="nav_noti", use_container_width=True, type="primary" if current_page == "notifications" else "secondary"):
            st.session_state.page = "notifications"; st.rerun()
    with c4:
        if st.button("💬", key="nav_chat", use_container_width=True, type="primary" if current_page == "chat_list" else "secondary"):
            st.session_state.page = "chat_list"; st.rerun()
    with c5:
        if st.button("💕", key="nav_friends", use_container_width=True, type="primary" if current_page == "matched_friends" else "secondary"):
            st.session_state.page = "matched_friends"; st.rerun()

def render_start():
    render_hola_header("💝 능친 만들기", "당신의 특별한 인연을 찾아보세요")
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("START", use_container_width=True, type="primary"):
            st.session_state.page = "login_options"
            st.rerun()

def render_login_options():
    render_hola_header("💝 능친 만들기", "로그인 또는 새 프로필")
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("기존 프로필로 로그인", use_container_width=True, type="primary"):
            st.session_state.page = "login"
            st.rerun()
    with col_b:
        if st.button("새 프로필 만들기", use_container_width=True):
            st.session_state.page = "privacy"
            st.rerun()

def render_login():
    render_hola_header("로그인", "학교 계정 이메일·이름·인스타로 로그인")
    
    st.info("📧 **학교에서 부여한 구글 이메일**(예: neungju@h.jne.go.kr) 계정으로 이용하실 수 있습니다. 이름·별명·인스타는 가입 시 입력한 정보와 **동일하게** 입력해 주세요.")
    st.warning("⚠️ **주의**: 이메일·이름·인스타가 일치하지 않으면 **관리자에 의해 계정이 자동 삭제**될 수 있습니다.")
    
    saved_email = st.session_state.get("saved_login_email", "")
    saved_name = st.session_state.get("saved_login_name", "")
    saved_nickname = st.session_state.get("saved_login_nickname", "")
    saved_insta = st.session_state.get("saved_login_insta", "@")
    
    if saved_email or saved_name or saved_nickname or (saved_insta and saved_insta != "@"):
        st.info("💾 저장된 로그인 정보를 불러왔습니다. 수정하거나 그대로 사용하세요.")
    
    email = st.text_input("이메일 (학교 구글 계정)", placeholder="예: neungju@h.jne.go.kr", value=saved_email)
    name = st.text_input("이름", placeholder="본인 이름", value=saved_name)
    nickname = st.text_input("별명", placeholder="기존 별명", value=saved_nickname)
    insta = st.text_input("인스타그램 아이디", placeholder="@아이디", value=saved_insta if saved_insta else "@")
    
    if insta and not insta.startswith("@"):
        insta = "@" + insta
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("로그인", type="primary", use_container_width=True):
            if not (email and name and nickname and insta and insta != "@"):
                st.error("이메일, 이름, 별명, 인스타 아이디를 모두 입력해주세요.")
            else:
                fb = firebase()
                if not fb:
                    st.error("데이터베이스 연결이 없습니다.")
                else:
                    if hasattr(fb, "is_email_banned") and fb.is_email_banned(email.strip()):
                        st.error("정지된 계정입니다. 이용이 제한됩니다.")
                    else:
                        users_dict = _get_cached_users()
                        users_list = list(users_dict.values())
                        insta_clean = insta.replace("@", "").lower()
                        email_clean = email.strip().lower()
                        match = next((u for u in users_list if (u.get("email") or "").lower().strip() == email_clean and (u.get("nickname") or "").lower() == nickname.lower() and (u.get("instagram") or "").lower() == insta_clean and (u.get("name") or "").lower() == name.lower()), None)
                        # 관리자 이메일: 이메일만 맞으면 로그인 허용 (이름·별명·인스타 무시)
                        if not match and _is_admin_email(email_clean):
                            match = next((u for u in users_list if (u.get("email") or "").lower().strip() == email_clean), None)
                        if match:
                            uid = match.get("user_id")
                            if hasattr(fb, "update_last_active") and uid:
                                fb.update_last_active(uid)
                            st.session_state.saved_login_email = email.strip()
                            st.session_state.saved_login_name = name
                            st.session_state.saved_login_nickname = nickname
                            st.session_state.saved_login_insta = insta
                            st.session_state.profile_data = {
                                "user_id": match.get("user_id"), "email": match.get("email"), "nickname": match.get("nickname"), "instagram": match.get("instagram", ""),
                                "grade": match.get("grade"), "gender": match.get("gender"), "mbti": match.get("mbti"), "name": match.get("name")
                            }
                            _invalidate_caches()
                            # 관리자이고 URL에 ?admin=1 있으면 바로 관리자 페이지로
                            if _get_query_param("admin") == "1" and _is_admin(st.session_state.profile_data):
                                st.session_state.page = "admin"
                            else:
                                st.session_state.page = "home"
                            st.success("로그인되었습니다!")
                            st.rerun()
                        elif _is_admin_email(email_clean):
                            # 관리자 이메일인데 프로필이 없음 → 입력한 정보로 프로필 생성 후 로그인
                            new_profile = {
                                "gender": "남자",
                                "grade": "1",
                                "email": email.strip(),
                                "name": name.strip(),
                                "nickname": nickname.strip(),
                                "instagram": insta_clean,
                                "mbti": "ENFP",
                                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            }
                            uid = fb.save_profile(new_profile)
                            if uid:
                                _invalidate_caches()
                                st.session_state.saved_login_email = email.strip()
                                st.session_state.saved_login_name = name.strip()
                                st.session_state.saved_login_nickname = nickname.strip()
                                st.session_state.saved_login_insta = insta
                                st.session_state.profile_data = {
                                    "user_id": uid, "email": new_profile["email"], "nickname": new_profile["nickname"],
                                    "instagram": new_profile["instagram"], "grade": new_profile["grade"],
                                    "gender": new_profile["gender"], "mbti": new_profile["mbti"], "name": new_profile["name"]
                                }
                                if _get_query_param("admin") == "1":
                                    st.session_state.page = "admin"
                                else:
                                    st.session_state.page = "home"
                                st.success("관리자 계정이 생성되었습니다. 로그인되었습니다!")
                                st.rerun()
                            else:
                                st.error("관리자 프로필 생성에 실패했습니다. 데이터베이스 연결과 권한을 확인해 주세요.")
                        else:
                            st.error("이메일·이름·별명·인스타가 일치하는 프로필이 없습니다. 일치하지 않으면 계정이 삭제될 수 있다는 점을 유의해 주세요.")
    with col2:
        if st.button("💾 저장된 정보 삭제", use_container_width=True):
            st.session_state.saved_login_email = ""
            st.session_state.saved_login_name = ""
            st.session_state.saved_login_nickname = ""
            st.session_state.saved_login_insta = "@"
            st.info("저장된 로그인 정보를 삭제했습니다.")
            st.rerun()
    
    if st.button("← 뒤로"):
        st.session_state.page = "login_options"
        st.rerun()

def render_privacy():
    render_hola_header("개인정보 이용 동의", "서비스 이용을 위한 동의")
    st.info("""
    귀하의 소중한 개인정보를 수집·이용하고자 개인정보보호법에 따라 동의를 받습니다.
    본인의 개인정보 제공에 동의하시겠습니까?
    개인정보는 친구 매칭 목적으로만 사용됩니다.
    """)
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("동의", type="primary", use_container_width=True):
            st.session_state.page = "signup"
            st.rerun()
    with col_b:
        if st.button("비동의", use_container_width=True):
            st.warning("서비스 이용이 불가합니다.")
    if st.button("← 뒤로가기"):
        st.session_state.page = "login_options"
        st.rerun()

def _is_allowed_email(email):
    """가입 허용 이메일인지 (학교 도메인 등)"""
    try:
        from config import ALLOWED_EMAIL_SUFFIXES
        e = (email or "").strip().lower()
        return any(e.endswith(s.lower()) for s in ALLOWED_EMAIL_SUFFIXES)
    except Exception:
        return True  # 설정 없으면 허용

def render_signup():
    render_hola_header("프로필 입력", "새 계정 만들기 (학교 구글 계정 이메일 사용)")
    gender = st.radio("성별", ["남자", "여자"], horizontal=True)
    grade = st.radio("학년", ["1학년", "2학년", "3학년"], horizontal=True)
    email = st.text_input("이메일 (학교 구글 계정)", placeholder="예: neungju@h.jne.go.kr")
    name = st.text_input("이름", placeholder="본인 이름")
    nickname = st.text_input("별명", placeholder="별명")
    insta = st.text_input("인스타그램 아이디", placeholder="@아이디", value="@")
    if insta and not insta.startswith("@"):
        insta = "@" + insta
    if st.button("별명 중복 확인", use_container_width=True) and nickname:
        fb = firebase()
        if fb and fb.check_nickname_exists(nickname):
            st.error("이미 사용 중인 별명입니다.")
        else:
            st.success("사용 가능한 별명입니다.")
    if st.button("다음 (MBTI 테스트)", type="primary", use_container_width=True):
        if not (email and name and nickname and insta and insta != "@"):
            st.error("이메일, 이름, 별명, 인스타 아이디를 모두 입력해주세요.")
        else:
            fb = firebase()
            if fb and hasattr(fb, "is_email_banned") and fb.is_email_banned(email.strip()):
                st.error("해당 이메일은 이용이 정지된 계정입니다. 더 이상 가입할 수 없습니다.")
            elif not _is_allowed_email(email):
                st.error("가입 가능한 이메일이 아닙니다. 학교 구글 계정(@h.jne.go.kr 등)을 사용해 주세요.")
            else:
                st.session_state.temp_profile = {"gender": gender, "grade": grade, "email": email.strip(), "name": name, "nickname": nickname, "instagram": insta}
                st.session_state.mbti_answers = []
                st.session_state.mbti_step = 0
                st.session_state.page = "mbti"
                st.rerun()
    if st.button("← 뒤로"):
        st.session_state.page = "privacy"
        st.rerun()

def render_mbti():
    step = st.session_state.mbti_step
    if step >= len(MBTI_QUESTIONS):
        mbti = "".join(st.session_state.mbti_answers)
        desc = MBTI_DESC.get(mbti, "알 수 없는 유형")
        render_hola_header("MBTI 결과", f"당신의 유형: {mbti}")
        st.success(f"**{mbti}**")
        st.info(desc)
        if st.button("확인하고 프로필 저장", type="primary", use_container_width=True):
            tp = st.session_state.temp_profile
            tp["mbti"] = mbti
            fb = firebase()
            if fb:
                pd = {
                    "gender": tp["gender"], "grade": tp["grade"].replace("학년", ""),
                    "email": (tp.get("email") or "").strip(), "nickname": tp["nickname"], "instagram": tp["instagram"].replace("@", ""),
                    "mbti": mbti, "name": tp["name"], "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                uid = fb.save_profile(pd)
                if uid:
                    _invalidate_caches()
                    st.session_state.profile_data = {**pd, "user_id": uid, "instagram": pd["instagram"], "grade": pd["grade"]}
                    st.session_state.saved_login_email = pd.get("email", "")
                    st.session_state.saved_login_name = pd.get("name", "")
                    st.session_state.saved_login_nickname = pd.get("nickname", "")
                    insta_saved = pd.get("instagram", "")
                    st.session_state.saved_login_insta = ("@" + insta_saved) if insta_saved and not insta_saved.startswith("@") else (insta_saved or "@")
                    st.session_state.page = "home"
                    st.rerun()
                else:
                    st.error("저장 실패. 테스트 모드에서는 프로젝트 폴더의 test_data.json 쓰기 권한을 확인하세요. 실제 Firebase 사용 시에는 인터넷 연결과 설정을 확인하세요.")
            else:
                st.error("저장 실패. 데이터베이스에 연결되지 않았습니다.")
        return
    q = MBTI_QUESTIONS[step]
    render_hola_header(f"MBTI {step+1}/{len(MBTI_QUESTIONS)}", "선택해 주세요")
    idx = st.radio("선택", range(2), format_func=lambda i: q["a"][i], key=f"mbti_{step}")
    if st.button("다음", type="primary", use_container_width=True):
        st.session_state.mbti_answers.append(q["t"][idx])
        st.session_state.mbti_step += 1
        st.rerun()

def _is_admin(profile_data):
    """관리자 이메일 목록에 포함된 경우에만 True. config 없거나 비어 있으면 False."""
    if not profile_data:
        return False
    try:
        from config import ADMIN_EMAILS
        if not ADMIN_EMAILS:
            return False
        email = (profile_data.get("email") or "").strip().lower()
        if not email:
            return False
        return email in [e.strip().lower() for e in ADMIN_EMAILS]
    except Exception:
        return False

def _is_admin_email(email):
    """이메일이 관리자 목록에 있는지 (로그인 시 관리자 자동 생성용)."""
    if not email or not str(email).strip():
        return False
    try:
        from config import ADMIN_EMAILS
        if not ADMIN_EMAILS:
            return False
        return str(email).strip().lower() in [e.strip().lower() for e in ADMIN_EMAILS]
    except Exception:
        return False

def _get_query_param(key, default=None):
    """URL 쿼리 파라미 읽기 (Streamlit 버전 호환)."""
    try:
        if hasattr(st, "query_params") and st.query_params is not None:
            v = st.query_params.get(key)
            return v if v is not None else default
    except Exception:
        pass
    try:
        q = st.experimental_get_query_params()
        if key in q and q[key]:
            return q[key][0] if isinstance(q[key], list) else q[key]
    except Exception:
        pass
    return default

def render_home():
    pd = st.session_state.profile_data
    if not pd:
        st.session_state.page = "start"
        st.rerun()
        return
    render_hola_header(f"안녕하세요, {pd.get('nickname','')}님", f"🎭 {pd.get('mbti','')} · {pd.get('grade','')}학년")
    
    fb = firebase()
    notification_count = 0
    if fb:
        try:
            matchings = _get_cached_matchings(pd.get("user_id"))
            notification_count = len([m for m in matchings if m.get("receiver_id") == pd.get("user_id") and m.get("status") == "pending"])
        except Exception:
            pass
    
    # 관리자: 맨 위에 바로가기 배치 (접속 쉽게)
    if _is_admin(pd):
        if _get_query_param("admin") == "1":
            st.session_state.page = "admin"
            st.rerun()
        if st.button("⚙️ 관리자 (신고 검토)", use_container_width=True, type="primary"):
            st.session_state.page = "admin"
            st.rerun()
        st.markdown("---")
    
    # 메인 액션 카드
    st.markdown('<p class="hola-section-title">메뉴</p>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        if st.button("💝 친구 찾기", use_container_width=True, type="primary"):
            st.session_state.page = "matching"
            st.rerun()
    with col2:
        label = f"💌 알림 ({notification_count})" if notification_count > 0 else "💌 나에게 온 알림"
        if st.button(label, use_container_width=True, type="primary" if notification_count > 0 else "secondary"):
            st.session_state.page = "notifications"
            st.rerun()
    
    col3, col4 = st.columns(2)
    with col3:
        if st.button("💕 매칭된 친구", use_container_width=True):
            st.session_state.page = "matched_friends"
            st.rerun()
    with col4:
        if st.button("💬 채팅창", use_container_width=True):
            st.session_state.page = "chat_list"
            st.rerun()
    
    st.markdown("---")
    # 관리자 메뉴는 상단에 이미 배치됨 (중복 제거)
    if st.button("로그아웃", use_container_width=True):
        st.session_state.profile_data = None
        st.session_state.page = "start"
        st.rerun()
    
    render_bottom_nav("home")

def render_matching():
    pd = st.session_state.profile_data
    fb = firebase()
    if not fb:
        st.error("데이터베이스 연결이 없습니다.")
        if st.button("홈으로"):
            st.session_state.page = "home"
            st.rerun()
        return
    uid = pd.get("user_id")
    today = datetime.now().strftime("%Y-%m-%d")
    attempts = fb.get_matching_attempts(uid, today)
    remaining = max(0, 5 - attempts)
    render_hola_header("친구 찾기", f"남은 횟수 {remaining}회")
    
    st.caption("⏱ 3개월 이상 활동하지 않은 계정은 랜덤 매칭에서 제외됩니다.")
    
    if attempts >= 5:
        st.warning("오늘의 매칭 5회를 모두 사용했어요. 자정이 되면 다시 5회로 채워져요.")
    grade_opt = st.selectbox("매칭 학년", ["전체", "1학년", "2학년", "3학년"])
    
    if "matched_user" not in st.session_state:
        st.session_state.matched_user = None
    
    if st.button("랜덤 매칭 시작", disabled=(attempts >= 5), type="primary", use_container_width=True) and attempts < 5:
        target_grade = None if grade_opt == "전체" else int(grade_opt[0])
        insta_me = (pd.get("instagram") or "").replace("@", "").lower()
        cand = fb.get_users_for_matching(uid, target_grade=target_grade, insta_me=insta_me) if hasattr(fb, "get_users_for_matching") else []
        if not hasattr(fb, "get_users_for_matching"):
            users_list = list(_get_cached_users().values())
            cand = [u for u in users_list if u.get("user_id") != uid and (u.get("instagram") or "").replace("@", "").lower() != insta_me]
            if target_grade is not None:
                cand = [u for u in cand if str(u.get("grade", "")).replace("학년", "") == str(target_grade)]
        if not cand:
            st.warning("매칭 가능한 친구가 없습니다.")
            st.session_state.matched_user = None
        else:
            if hasattr(fb, "update_last_active"):
                fb.update_last_active(uid)
            other = random.choice(cand)
            st.session_state.matched_user = other
            st.rerun()
    
    if st.session_state.matched_user:
        other = st.session_state.matched_user
        st.success(f"매칭된 친구: **{other.get('nickname','')}** | {other.get('grade','')}학년")
        if st.button("친구 요청 보내기", type="primary", use_container_width=True):
            try:
                md = {
                    "sender_id": uid,
                    "sender_instagram": (pd.get("instagram") or "").replace("@", ""),
                    "receiver_id": other.get("user_id"),
                    "receiver_instagram": (other.get("instagram") or "").replace("@", ""),
                    "status": "pending",
                    "matched_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                if "matching_id" not in md:
                    md["matching_id"] = str(uuid.uuid4())
                existing = fb.get_matchings_for_user(uid)
                duplicate = any(
                    (m.get("sender_id") == uid and m.get("receiver_id") == other.get("user_id") and m.get("status") == "pending") or
                    (m.get("receiver_id") == uid and m.get("sender_id") == other.get("user_id") and m.get("status") == "pending")
                    for m in existing
                )
                if duplicate:
                    st.warning("이미 보낸 요청이 있거나 받은 요청이 있습니다.")
                else:
                    fb.save_matching(md)
                    fb.increment_matching_attempts(uid, today)
                    _invalidate_caches()
                    st.success(f"✅ '{other.get('nickname','알 수 없음')}'에게 친구 요청을 보냈습니다!")
                    st.info("💡 상대방은 '나에게 온 알림'에서 확인할 수 있어요.")
                    st.session_state.matched_user = None
                    st.rerun()
            except Exception as e:
                st.error(f"요청 보내기 실패: {e}")
    
    if st.button("← 홈으로"):
        st.session_state.matched_user = None
        st.session_state.page = "home"
        st.rerun()
    
    render_bottom_nav("matching")

def render_notifications():
    pd = st.session_state.profile_data
    fb = firebase()
    render_hola_header("나에게 온 알림", "친구 요청을 확인하세요")

    # 새로고침: 안내 문구 + 버튼 (버튼 폭 넉하게 해서 "🔄 새로고침" 한 줄로 표시)
    col_hint, col_btn = st.columns([2, 1])
    with col_hint:
        st.caption("목록이 갱신되지 않으면 새로고침을 눌러 주세요.")
    with col_btn:
        if st.button("🔄 새로고침", use_container_width=True, key="noti_refresh"):
            _invalidate_caches()
            st.rerun()
    st.markdown("")  # 여백

    if fb:
        try:
            uid = pd.get("user_id")
            users = _get_cached_users()

            if hasattr(fb, "get_rejected_instagram_share_requests"):
                rejected = fb.get_rejected_instagram_share_requests(uid)
                for r in rejected:
                    receiver_id = r.get("receiver_id")
                    other_nick = _escape_html(users.get(receiver_id, {}).get("nickname", "상대방"))
                    st.warning(f"📷 **{other_nick}**님이 인스타 아이디 공유를 거절했습니다.")
                if rejected:
                    st.markdown("---")

            # 인스타 공유 수락 알림: 상대 별명 + 인스타 아이디(클릭 시 프로필 이동)
            if hasattr(fb, "get_accepted_instagram_share_requests"):
                accepted_insta = fb.get_accepted_instagram_share_requests(uid)
                for r in accepted_insta:
                    receiver_id = r.get("receiver_id")
                    other = users.get(receiver_id, {})
                    other_nick = other.get("nickname", "상대방")
                    other_insta_raw = (other.get("instagram") or "").strip().lstrip("@") or ""
                    other_insta = _sanitize_instagram_id(other_insta_raw)
                    other_nick_safe = _escape_html(other_nick)
                    if other_insta:
                        insta_url = f"https://instagram.com/{other_insta}"
                        with st.container(border=True):
                            st.markdown(f"📷 **{other_nick_safe}**님이 인스타를 공유했어요: [**@{other_insta}**]({insta_url})")
                    else:
                        with st.container(border=True):
                            st.markdown(f"📷 **{other_nick_safe}**님이 인스타를 공유했어요.")
                if accepted_insta:
                    st.markdown("---")

            matchings = _get_cached_matchings(uid)
            recv = [m for m in matchings if m.get("receiver_id") == uid and m.get("status") == "pending"]
            
            if recv:
                st.success(f"📬 새로운 알림 {len(recv)}개가 있습니다!")
                for m in recv:
                    matched_time = m.get('matched_at', '')
                    sender = users.get(m.get("sender_id"), {})
                    sender_nickname = _escape_html(sender.get("nickname", "알 수 없음"))
                    with st.expander(f"💝 '{sender_nickname}'님의 친구 요청" + (f" ({_escape_html(matched_time)})" if matched_time else "")):
                        st.write(f"**별명**: {sender.get('nickname', '알 수 없음')}")
                        st.write(f"**MBTI**: {sender.get('mbti', '알 수 없음')}")
                        st.write("---")
                        c1, c2 = st.columns(2)
                        with c1:
                            if st.button("✅ 수락", key=f"accept_{m.get('matching_id', '')}", type="primary", use_container_width=True):
                                m["status"] = "accepted"
                                m["matched_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                fb.update_matching(m)
                                _invalidate_caches()
                                st.success("✅ 수락했습니다! 이제 채팅할 수 있어요.")
                                st.rerun()
                        with c2:
                            if st.button("❌ 거절", key=f"reject_{m.get('matching_id', '')}", use_container_width=True):
                                m["status"] = "rejected"
                                fb.update_matching(m)
                                _invalidate_caches()
                                st.info("거절했습니다.")
                                st.rerun()
            else:
                st.info("새로운 알림이 없어요. 친구 요청이 오면 여기에 표시됩니다.")
        except Exception as e:
            st.error(f"알림을 불러오는 중 오류가 발생했습니다: {e}")
    else:
        st.warning("데이터베이스 연결이 없습니다. 테스트 모드로 실행 중입니다.")
    
    st.markdown("---")
    if st.button("← 홈으로"):
        st.session_state.page = "home"
        st.rerun()
    
    render_bottom_nav("notifications")

def render_matched_friends():
    pd = st.session_state.profile_data
    fb = firebase()
    render_hola_header("매칭된 친구", "함께 대화해 보세요")
    
    if fb:
        matchings = _get_cached_matchings(pd.get("user_id"))
        accepted = [m for m in matchings if m.get("status") == "accepted"]
        users = _get_cached_users()
        for m in accepted:
            oid = m.get("receiver_id") if m.get("sender_id") == pd.get("user_id") else m.get("sender_id")
            u = users.get(oid, {})
            nick = _escape_html(u.get('nickname',''))
            c1, c2 = st.columns([3, 1])
            with c1:
                st.write(f"💝 **{nick}** | {_escape_html(u.get('grade',''))}학년 | {_escape_html(u.get('mbti',''))}")
            with c2:
                if st.button("🗑 삭제", key=f"delfriend_{oid}", use_container_width=True):
                    st.session_state.delete_friend_confirm = oid
                    st.rerun()
            if st.session_state.get("delete_friend_confirm") == oid:
                st.warning("⚠️ **삭제 시** 해당 친구와의 **채팅 목록·프로필 노출이 제거**되며, 다시 매칭하지 않으면 대화 내역을 볼 수 없습니다. 삭제하시겠습니까?")
                d1, d2 = st.columns(2)
                with d1:
                    if st.button("예, 삭제합니다", key=f"del_yes_{oid}", type="primary"):
                        m["status"] = "deleted"
                        fb.update_matching(m)
                        _invalidate_caches()
                        if oid in st.session_state.get("chat_messages_cache", {}):
                            del st.session_state.chat_messages_cache[oid]
                        if oid in st.session_state.get("chat_other_cache", {}):
                            del st.session_state.chat_other_cache[oid]
                        st.session_state.delete_friend_confirm = None
                        st.success("삭제되었습니다.")
                        st.rerun()
                with d2:
                    if st.button("취소", key=f"del_no_{oid}"):
                        st.session_state.delete_friend_confirm = None
                        st.rerun()
        if not accepted:
            st.info("아직 매칭된 친구가 없어요. 친구 찾기에서 인연을 찾아보세요.")
    if st.button("← 홈으로"):
        st.session_state.page = "home"
        st.rerun()
    
    render_bottom_nav("matched_friends")

def render_chat_list():
    pd = st.session_state.profile_data
    fb = firebase()
    render_hola_header("채팅 목록", "매칭된 친구와 대화하세요")
    
    if fb:
        matchings = _get_cached_matchings(pd.get("user_id"))
        accepted = [m for m in matchings if m.get("status") == "accepted"]
        users = _get_cached_users()
        for m in accepted:
            oid = m.get("receiver_id") if m.get("sender_id") == pd.get("user_id") else m.get("sender_id")
            u = users.get(oid, {})
            if st.button(f"💬 {_escape_html(u.get('nickname',''))}님과 채팅하기", key=oid, use_container_width=True):
                st.session_state.chat_with = oid
                st.session_state.chat_other_cache[oid] = u  # 채팅방 진입 시 상대 정보 캐시
                st.session_state.page = "chat_room"
                st.rerun()
        if not accepted:
            st.info("매칭된 친구가 없어요. 친구 찾기에서 매칭해 보세요.")
    if st.button("← 홈으로"):
        st.session_state.page = "home"
        st.rerun()
    
    render_bottom_nav("chat_list")

def render_chat_room():
    pd = st.session_state.profile_data
    oid = st.session_state.get("chat_with")
    fb = firebase()
    if not oid or not fb:
        st.session_state.page = "chat_list"
        st.rerun()
        return
    uid = pd.get("user_id")
    # 보안: 수락된 매칭만 채팅 가능 (권한 검증)
    matchings = _get_cached_matchings(uid)
    accepted_with_oid = any(
        m.get("status") == "accepted" and (m.get("sender_id") == oid or m.get("receiver_id") == oid)
        for m in matchings
    )
    if not accepted_with_oid:
        st.session_state.page = "chat_list"
        st.rerun()
        return
    cache_other = st.session_state.chat_other_cache
    cache_msgs = st.session_state.chat_messages_cache

    # 상대 정보: 캐시 없을 때만 Firebase 조회
    if oid not in cache_other:
        users = _get_cached_users()
        cache_other[oid] = users.get(oid, {})
    other = cache_other[oid]

    render_hola_header(f"{other.get('nickname','')}님과의 채팅", "인스타 공유는 버튼으로 요청하세요")

    # 채팅창 규칙 (채팅 시작 전 필독)
    with st.expander("📌 채팅창 이용 규칙 (필독)", expanded=True):
        st.markdown("""
        1. **욕설·성희롱** 등 부적절한 메시지를 사용할 경우 **계정 영구 정지**되며, **새 계정 생성이 불가**합니다.  
        2. **허위 신고**를 할 경우 **더 이상 이 프로그램에 참여하실 수 없습니다.**  
        3. 신고 시 **정확한 사유**, **상대방 닉네임**을 기재하고, **채팅방 화면 캡처**를 첨부해 주세요. 관리자 검토 후 조치합니다.
        """)

    top_col1, top_col2, top_col3 = st.columns([1, 1, 2])
    with top_col1:
        if st.button("📷 인스타 공유", key="insta_share_btn", use_container_width=True):
            if hasattr(fb, "save_instagram_share_request"):
                rid = fb.save_instagram_share_request(uid, oid)
                if rid:
                    st.success("상대방에게 인스타 공유 요청을 보냈어요.")
                else:
                    st.info("이미 보낸 요청이 있거나 이미 공유된 상태예요.")
            st.rerun()
    with top_col2:
        if st.button("🚩 신고하기", key="report_btn", use_container_width=True):
            st.session_state.show_report_form = True
        if st.button("🚪 채팅방 나가기", key="back_chat_list", use_container_width=True):
            st.session_state.show_report_form = False
            st.session_state.page = "chat_list"
            st.rerun()

    # 신고하기 폼 (상대 닉네임, 사유, 사진 첨부)
    if st.session_state.get("show_report_form"):
        with st.container(border=True):
            st.markdown("**🚩 신고하기**")
            report_nick = st.text_input("상대방 닉네임", value=other.get("nickname", ""), key="report_nick")
            report_reason = st.text_area("신고 사유 (정확한 사유를 적어 주세요)", key="report_reason", height=100)
            report_photo = st.file_uploader("채팅방 캡처 사진 첨부", type=["png", "jpg", "jpeg"], key="report_photo")
            r1, r2 = st.columns(2)
            with r1:
                if st.button("제출", type="primary", key="report_submit"):
                    if not (report_nick and report_reason.strip()):
                        st.error("상대방 닉네임과 신고 사유를 입력해 주세요.")
                    else:
                        img_b64 = None
                        if report_photo:
                            import base64
                            img_b64 = base64.b64encode(report_photo.read()).decode("utf-8")
                        if hasattr(fb, "save_report"):
                            rid = fb.save_report(uid, oid, report_nick.strip(), report_reason.strip(), img_b64)
                            if rid:
                                st.success("신고가 접수되었습니다. 검토 후 조치하겠습니다.")
                                try:
                                    from config import REPORT_TO_EMAIL
                                    st.caption(f"관리자 이메일: {REPORT_TO_EMAIL}")
                                    subject = quote("채팅 신고 접수")
                                    body = quote(f"상대방 닉네임: {report_nick}\n신고 사유: {report_reason}\n\n(캡처 사진을 첨부해 보내 주세요)")
                                    st.markdown(f"[📧 관리자에게 이메일 보내기 (캡처 첨부)](mailto:{REPORT_TO_EMAIL}?subject={subject}&body={body})")
                                except Exception:
                                    pass
                                st.session_state.show_report_form = False
                                st.rerun()
                            else:
                                st.error("신고 접수에 실패했습니다.")
                        else:
                            st.info("신고 기능이 비활성화되어 있습니다.")
            with r2:
                if st.button("취소", key="report_cancel"):
                    st.session_state.show_report_form = False
                    st.rerun()

    # ----- 수락창 1: 상대가 나에게 인스타 공유를 요청한 경우 (내가 수락/거절) -----
    if hasattr(fb, "get_pending_instagram_share_request"):
        pending_received = fb.get_pending_instagram_share_request(receiver_id=uid, requester_id=oid)
        if pending_received:
            with st.container(border=True):
                st.markdown(f"**{_escape_html(other.get('nickname',''))}**님이 인스타 아이디 공유를 요청했어요. 공유할까요?")
                col_a, col_b = st.columns(2)
                with col_a:
                    if st.button("✅ 수락", key="insta_accept", type="primary", use_container_width=True):
                        if hasattr(fb, "update_instagram_share_request"):
                            fb.update_instagram_share_request(oid, uid, "accepted")
                        st.success("서로 인스타가 공유되었어요. 아래 프로필을 클릭해 이동할 수 있어요.")
                        st.rerun()
                with col_b:
                    if st.button("❌ 거절", key="insta_reject", use_container_width=True):
                        if hasattr(fb, "update_instagram_share_request"):
                            fb.update_instagram_share_request(oid, uid, "rejected")
                        st.info("거절했어요. 상대방에게 알림이 전달돼요.")
                        st.rerun()

    # ----- 수락창 2: 내가 상대에게 인스타 공유를 요청한 경우 (양쪽 모두 수락창 표시) -----
    if hasattr(fb, "get_pending_instagram_share_request_as_requester"):
        pending_sent = fb.get_pending_instagram_share_request_as_requester(requester_id=uid, receiver_id=oid)
        if pending_sent:
            with st.container(border=True):
                st.info(f"📷 **{_escape_html(other.get('nickname',''))}**님에게 인스타 공유를 요청했어요. 상대방이 수락하면 채팅창에 서로의 인스타 프로필이 공유돼요.")

    # ----- 수락 완료: 채팅창에 인스타 프로필 공유 (클릭 시 프로필로 이동) -----
    if hasattr(fb, "get_instagram_share_accepted_between") and fb.get_instagram_share_accepted_between(uid, oid):
        my_insta = _sanitize_instagram_id(pd.get("instagram") or "")
        other_insta = _sanitize_instagram_id(other.get("instagram") or "")
        other_nick_safe = _escape_html(other.get("nickname", ""))
        with st.container(border=True):
            st.markdown("📷 **인스타가 공유되었어요** — 클릭하면 프로필로 이동해요")
            c1, c2 = st.columns(2)
            with c1:
                if my_insta:
                    st.markdown(f"**내 인스타**: [@{my_insta}](https://instagram.com/{my_insta})")
                else:
                    st.markdown("**내 인스타**: —")
            with c2:
                if other_insta:
                    st.markdown(f"**{other_nick_safe}님**: [@{other_insta}](https://instagram.com/{other_insta})")
                else:
                    st.markdown(f"**{other_nick_safe}님**: —")

    # 초기 로딩 시 한 번 캐시 채우기
    if oid not in cache_msgs:
        cache_msgs[oid] = list(fb.get_messages(uid, oid)) if hasattr(fb, "get_messages") else []

    # 실시간 채팅: 주기적으로 최신 메시지 반영 (2초 간격으로 Firebase 읽기 부하 완화)
    _CHAT_POLL_SEC = 2
    @st.fragment(run_every=_CHAT_POLL_SEC)
    def chat_messages_and_input():
        if hasattr(fb, "get_messages"):
            st.session_state.chat_messages_cache[oid] = list(fb.get_messages(uid, oid))
        msgs = st.session_state.chat_messages_cache.get(oid, [])
        for m in (msgs or []):
            who = "나" if m.get("sender_id") == uid else _escape_html(other.get("nickname", ""))
            msg_text = _escape_html(m.get("message", ""), max_len=2000)
            st.chat_message("user" if m.get("sender_id") == uid else "assistant").write(f"**{who}**: {msg_text}")
        msg = st.chat_input("메시지를 입력하세요...")
        if msg:
            new_row = {
                "sender_id": uid,
                "receiver_id": oid,
                "message": msg,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            st.session_state.chat_messages_cache[oid] = st.session_state.chat_messages_cache.get(oid, []) + [new_row]
            if hasattr(fb, "save_message"):
                fb.save_message(uid, oid, msg)
            # 전송 후 fragment만 리런되어 곧바로 반영됨

    chat_messages_and_input()


def render_admin():
    """관리자: 신고 목록 검토 및 계정 처리"""
    pd = st.session_state.profile_data
    if not pd:
        st.session_state.page = "start"
        st.rerun()
        return
    if not _is_admin(pd):
        st.warning("관리자만 접근할 수 있습니다.")
        if st.button("← 홈으로"):
            st.session_state.page = "home"
            st.rerun()
        return

    fb = firebase()
    render_hola_header("⚙️ 관리자 — 신고 검토", "검토 후 피신고자 또는 신고자 계정을 처리할 수 있습니다.")

    if not hasattr(fb, "get_reports"):
        st.info("신고 기능이 비활성화되어 있습니다.")
        if st.button("← 홈으로"):
            st.session_state.page = "home"
            st.rerun()
        return

    reports = fb.get_reports()

    if not reports:
        st.info("접수된 신고가 없습니다.")
    else:
        # 신고 목록에 나오는 reporter_id, reported_user_id 한 번에 조회
        all_ids = []
        for r in reports:
            if r.get("reporter_id"):
                all_ids.append(r["reporter_id"])
            if r.get("reported_user_id"):
                all_ids.append(r["reported_user_id"])
        profiles_map = fb.get_profiles_batch(all_ids) if hasattr(fb, "get_profiles_batch") else {}

        for r in reports:
            status = r.get("status", "pending")
            with st.container(border=True):
                st.markdown(f"**신고 ID**: `{r.get('report_id', '')}` · **상태**: {status}")
                st.caption(f"접수 시각: {r.get('created_at', '')}")
                st.write(f"**피신고자 닉네임**: {_escape_html(r.get('reported_nickname', ''))}")
                st.write(f"**신고 사유**: {_escape_html(r.get('reason', ''))}")
                reporter = profiles_map.get(r.get("reporter_id")) or {}
                reported_user = profiles_map.get(r.get("reported_user_id")) or {}
                reporter_email = (reporter.get("email") or "").strip()
                reported_email = (reported_user.get("email") or "").strip()
                st.write(f"신고자: {_escape_html(reporter.get('nickname', ''))} ({reporter_email or '(이메일 없음)'})")
                st.write(f"피신고자 이메일: {reported_email or '(이메일 없음)'}")
                if r.get("image_base64"):
                    try:
                        import base64
                        from io import BytesIO
                        img_data = base64.b64decode(r["image_base64"])
                        st.image(BytesIO(img_data), caption="첨부 사진", use_container_width=True)
                    except Exception:
                        st.caption("(첨부 사진 로드 실패)")
                if status == "pending":
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        if st.button("피신고자 영구정지", key=f"ban_{r.get('report_id')}", use_container_width=True):
                            if reported_email and fb.add_banned_email(reported_email, "신고 검토 후 영구정지"):
                                fb.update_report_status(r.get("report_id"), "resolved_ban", reported_email)
                                st.success("피신고자 계정을 영구 정지했습니다.")
                                st.rerun()
                            else:
                                st.error("피신고자 이메일을 찾을 수 없거나 정지 처리에 실패했습니다.")
                    with c2:
                        if st.button("허위신고 (신고자 제재)", key=f"false_{r.get('report_id')}", use_container_width=True):
                            if reporter_email and fb.add_banned_email(reporter_email, "허위 신고"):
                                fb.update_report_status(r.get("report_id"), "resolved_false")
                                st.success("신고자를 제재했습니다. 더 이상 참여할 수 없습니다.")
                                st.rerun()
                            else:
                                st.error("신고자 이메일을 찾을 수 없거나 처리에 실패했습니다.")
                    with c3:
                        if st.button("무혐의", key=f"dismiss_{r.get('report_id')}", use_container_width=True):
                            fb.update_report_status(r.get("report_id"), "resolved_dismiss")
                            st.info("무혐의로 처리했습니다.")
                            st.rerun()

    if st.button("← 홈으로"):
        st.session_state.page = "home"
        st.rerun()


def main():
    page = st.session_state.page
    if page == "start":
        render_start()
    elif page == "login_options":
        render_login_options()
    elif page == "login":
        render_login()
    elif page == "privacy":
        render_privacy()
    elif page == "signup":
        render_signup()
    elif page == "mbti":
        render_mbti()
    elif page == "home":
        render_home()
    elif page == "matching":
        render_matching()
    elif page == "notifications":
        render_notifications()
    elif page == "matched_friends":
        render_matched_friends()
    elif page == "chat_list":
        render_chat_list()
    elif page == "chat_room":
        render_chat_room()
    elif page == "admin":
        render_admin()
    else:
        st.session_state.page = "start"
        st.rerun()

if __name__ == "__main__":
    main()
