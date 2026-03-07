from config import FIREBASE_CONFIG, COLLECTION_NAME, FIREBASE_TEST_MODE, DATABASE_URL
import base64
import uuid
from datetime import datetime, timedelta
import json
import os
import traceback

class FirebaseManager:
    _instance = None
    # firebase_manager.py가 있는 폴더 = 프로젝트 루트 (실행 위치와 관계없이 동일한 파일 사용)
    _base_dir = os.path.dirname(os.path.abspath(__file__))
    TEST_DATA_FILE = os.path.join(_base_dir, "test_data.json")
    _initialized = False
    
    def __new__(cls, test_mode=None, credential_dict=None):
        if cls._instance is None:
            cls._instance = super(FirebaseManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self, test_mode=None, credential_dict=None):
        if self._initialized:
            return
            
        self.test_mode = test_mode if test_mode is not None else FIREBASE_TEST_MODE
        print(f"Firebase 매니저 초기화 (테스트 모드: {self.test_mode})")
        
        if self.test_mode:
            self.test_data = self.load_test_data()
            print("테스트 데이터 초기화 완료")
            self._initialized = True
            return

        # firebase_admin은 실제 Firebase 연결 시에만 로드 (미설치 시 테스트 모드로 전환)
        try:
            import firebase_admin
            from firebase_admin import credentials, firestore
        except ImportError:
            print("firebase_admin 미설치 → 테스트 모드로 진행합니다. (pip install firebase-admin 으로 설치 가능)")
            self.test_mode = True
            self.test_data = self.load_test_data()
            self._initialized = True
            return

        try:
            # Firebase 앱이 이미 초기화되어 있는지 확인
            if not firebase_admin._apps:
                # credential_dict 있으면(Streamlit Secrets 등) dict로 인증, 없으면 파일 경로 사용
                if credential_dict is not None:
                    cred = credentials.Certificate(credential_dict)
                else:
                    # 상대 경로면 프로젝트 폴더 기준으로 해석 (실행 위치와 무관하게 찾기)
                    config_path = FIREBASE_CONFIG
                    if not os.path.isabs(config_path):
                        config_path = os.path.join(self._base_dir, config_path)
                    if not os.path.exists(config_path):
                        raise FileNotFoundError(
                            f"Firebase 설정 파일을 찾을 수 없습니다: {config_path} "
                            "(프로젝트 폴더에 firebase_config.json을 넣었는지 확인하세요.)"
                        )
                    cred = credentials.Certificate(config_path)

                try:
                    firebase_admin.initialize_app(cred, {
                        'databaseURL': DATABASE_URL
                    })
                    print("Firebase 앱 초기화 성공")
                except ValueError as ve:
                    print(f"Firebase 인증 정보가 올바르지 않습니다: {str(ve)}")
                    raise
                except Exception as e:
                    print(f"Firebase 초기화 중 오류 발생: {str(e)}")
                    raise

            # Firestore 클라이언트 생성
            try:
                self.db = firestore.client()
                print("Firestore 클라이언트 생성 성공")
            except Exception as e:
                print(f"Firestore 클라이언트 생성 실패: {str(e)}")
                raise

        except Exception as e:
            print("Firebase 연결 실패, 테스트 모드로 전환합니다.")
            print(f"오류 내용: {str(e)}")
            traceback.print_exc()
            self.test_mode = True
            self.test_data = self.load_test_data()

        self._initialized = True
        
    def load_test_data(self):
        """테스트 데이터 파일에서 데이터 불러오기"""
        try:
            if os.path.exists(self.TEST_DATA_FILE):
                with open(self.TEST_DATA_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                print(f"테스트 데이터 파일 로드 완료: {len(data.get('students', []))}명의 학생 데이터")
                # 구버전 파일 호환: 없으면 기본 키 추가
                if 'matchings' not in data:
                    data['matchings'] = []
                if 'matching_attempts' not in data:
                    # { "<user_id>_<YYYY-MM-DD>": {"attempts": int, "last_updated": "..."} }
                    data['matching_attempts'] = {}
                if 'messages' not in data:
                    data['messages'] = []
                if 'instagram_share_requests' not in data:
                    data['instagram_share_requests'] = []
                if 'reports' not in data:
                    data['reports'] = []
                if 'banned_emails' not in data:
                    data['banned_emails'] = []
                return data
        except Exception as e:
            print(f"테스트 데이터 파일 로드 실패: {str(e)}")
        
        # 파일이 없거나 로드 실패 시 기본 데이터 구조 반환
        return {
            'students': [],
            'matchings': [],
            'matching_attempts': {},
            'messages': [],
            'instagram_share_requests': [],
            'reports': [],
            'banned_emails': []
        }

    def save_test_data(self):
        """테스트 데이터를 파일에 저장"""
        try:
            path = self.TEST_DATA_FILE
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(self.test_data, f, ensure_ascii=False, indent=2)
            print(f"테스트 데이터 파일 저장 완료: {path}")
            return True
        except PermissionError as e:
            print(f"테스트 데이터 저장 실패 (권한 없음): {path} - {e}")
            return False
        except OSError as e:
            print(f"테스트 데이터 저장 실패 (파일/경로 오류): {self.TEST_DATA_FILE} - {e}")
            return False
        except Exception as e:
            print(f"테스트 데이터 파일 저장 실패: {str(e)}")
            traceback.print_exc()
            return False

    def save_profile(self, profile_data):
        """프로필 저장"""
        try:
            if self.test_mode:
                user_id = str(uuid.uuid4())
                profile_data['user_id'] = user_id
                profile_data['last_active_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self.test_data['students'].append(profile_data)
                if not self.save_test_data():
                    print("테스트 데이터 파일 저장 실패 - save_test_data 반환 False")
                    return None
                print(f"테스트 모드: 프로필 저장 완료 (ID: {user_id})")
                return user_id
            else:
                # Firestore에 저장
                print("Firestore에 프로필 저장 시도...")
                print(f"저장할 데이터: {profile_data}")
                
                user_id = str(uuid.uuid4())
                doc_ref = self.db.collection('students').document(user_id)
                profile_data['user_id'] = user_id
                profile_data['last_active_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                print(f"문서 경로: students/{user_id}")
                doc_ref.set(profile_data)
                print(f"Firestore 프로필 저장 완료 (ID: {user_id})")
                return user_id
        except Exception as e:
            print(f"프로필 저장 중 오류 발생: {str(e)}")
            print("오류 상세 정보:")
            traceback.print_exc()
            return None

    def get_all_users(self):
        """모든 사용자 조회 (정지된 이메일 제외)"""
        try:
            banned = set(e.lower().strip() for e in self.get_banned_emails())
            if self.test_mode:
                return [u for u in self.test_data['students'] if (u.get('email') or '').lower().strip() not in banned]
            else:
                users = []
                docs = self.db.collection('students').stream()
                for doc in docs:
                    user_data = doc.to_dict()
                    user_data['user_id'] = doc.id
                    if (user_data.get('email') or '').lower().strip() in banned:
                        continue
                    users.append(user_data)
                return users
        except Exception as e:
            print(f"사용자 조회 오류: {str(e)}")
            return []

    def update_last_active(self, user_id):
        """마지막 활동 시각 갱신 (로그인·채팅 등). 3개월 미활동 시 매칭 제외용."""
        try:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            if self.test_mode:
                for u in self.test_data.get('students', []):
                    if u.get('user_id') == user_id:
                        u['last_active_at'] = now
                        return self.save_test_data()
                return False
            else:
                self.db.collection('students').document(user_id).update({'last_active_at': now})
                return True
        except Exception as e:
            print(f"last_active 갱신 오류: {str(e)}")
            return False

    def get_users_for_matching(self, exclude_user_id, target_grade=None, insta_me=None):
        """랜덤 매칭용: 3개월 이내 활동한 사용자만 (정지·본인 제외). target_grade: 1,2,3 또는 None."""
        try:
            cutoff = (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d %H:%M:%S")
            banned = set(e.lower().strip() for e in self.get_banned_emails())
            if self.test_mode:
                users = []
                for u in self.test_data.get('students', []):
                    if u.get('user_id') == exclude_user_id:
                        continue
                    if (u.get('email') or '').lower().strip() in banned:
                        continue
                    la = u.get('last_active_at') or ''
                    if la and la < cutoff:
                        continue
                    if target_grade is not None and str(u.get('grade', '')).replace('학년', '') != str(target_grade):
                        continue
                    if insta_me and (u.get('instagram') or '').replace('@', '').lower() == insta_me:
                        continue
                    users.append(u)
                return users
            else:
                docs = self.db.collection('students').stream()
                users = []
                for doc in docs:
                    u = doc.to_dict()
                    u['user_id'] = doc.id
                    if u['user_id'] == exclude_user_id:
                        continue
                    if (u.get('email') or '').lower().strip() in banned:
                        continue
                    la = u.get('last_active_at') or ''
                    if la and la < cutoff:
                        continue
                    if target_grade is not None and str(u.get('grade', '')).replace('학년', '') != str(target_grade):
                        continue
                    if insta_me and (u.get('instagram') or '').replace('@', '').lower() == insta_me:
                        continue
                    users.append(u)
                return users
        except Exception as e:
            print(f"매칭용 사용자 조회 오류: {str(e)}")
            return []

    def get_banned_emails(self):
        """정지된 이메일 목록"""
        try:
            if self.test_mode:
                return list(self.test_data.get('banned_emails', []))
            docs = self.db.collection('banned_emails').stream()
            return [doc.to_dict().get('email', '') for doc in docs if doc.to_dict().get('email')]
        except Exception as e:
            print(f"정지 이메일 조회 오류: {str(e)}")
            return []

    def is_email_banned(self, email):
        """이메일 정지 여부"""
        if not email or not str(email).strip():
            return False
        e = str(email).lower().strip()
        return e in set(b.lower().strip() for b in self.get_banned_emails())

    def add_banned_email(self, email, reason=""):
        """이메일 영구 정지 추가"""
        try:
            if not email or not str(email).strip():
                return False
            e = str(email).lower().strip()
            if self.test_mode:
                if 'banned_emails' not in self.test_data:
                    self.test_data['banned_emails'] = []
                if e not in [x.lower().strip() for x in self.test_data['banned_emails']]:
                    self.test_data['banned_emails'].append(e)
                return self.save_test_data()
            else:
                self.db.collection('banned_emails').document(e.replace('.', '_')).set({'email': e, 'reason': reason, 'at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
                return True
        except Exception as ex:
            print(f"정지 추가 오류: {str(ex)}")
            return False

    def save_report(self, reporter_id, reported_user_id, reported_nickname, reason, image_base64=None):
        """신고 저장 (사진은 base64 문자열로 저장)"""
        try:
            report = {
                'report_id': str(uuid.uuid4()),
                'reporter_id': reporter_id,
                'reported_user_id': reported_user_id,
                'reported_nickname': reported_nickname or '',
                'reason': reason or '',
                'image_base64': image_base64[:500000] if image_base64 else None,  # 크기 제한
                'status': 'pending',
                'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            if self.test_mode:
                self.test_data.setdefault('reports', []).append(report)
                return self.save_test_data() and report.get('report_id')
            else:
                self.db.collection('reports').document(report['report_id']).set(report)
                return report['report_id']
        except Exception as e:
            print(f"신고 저장 오류: {str(e)}")
            return None

    def get_reports(self, status=None):
        """신고 목록 (status: pending / resolved_ban / resolved_false / resolved_dismiss)"""
        try:
            if self.test_mode:
                reports = list(self.test_data.get('reports', []))
                if status:
                    reports = [r for r in reports if r.get('status') == status]
                return sorted(reports, key=lambda x: x.get('created_at', ''), reverse=True)
            else:
                q = self.db.collection('reports')
                if status:
                    q = q.where('status', '==', status)
                docs = list(q.stream())
                out = []
                for doc in docs:
                    d = doc.to_dict()
                    d['report_id'] = doc.id
                    out.append(d)
                return sorted(out, key=lambda x: x.get('created_at', ''), reverse=True)
        except Exception as e:
            print(f"신고 조회 오류: {str(e)}")
            return []

    def update_report_status(self, report_id, status, banned_email=None):
        """신고 상태 업데이트 (관리자 처리)"""
        try:
            if self.test_mode:
                for r in self.test_data.get('reports', []):
                    if r.get('report_id') == report_id:
                        r['status'] = status
                        if banned_email:
                            r['banned_email'] = banned_email
                        return self.save_test_data()
                return False
            else:
                ref = self.db.collection('reports').document(report_id)
                data = {'status': status}
                if banned_email:
                    data['banned_email'] = banned_email
                ref.update(data)
                return True
        except Exception as e:
            print(f"신고 상태 업데이트 오류: {str(e)}")
            return False

    def get_user_by_email(self, email):
        """이메일로 사용자 조회 (한 명)"""
        if not email:
            return None
        e = str(email).lower().strip()
        users = self.get_all_users()
        for u in users:
            if (u.get('email') or '').lower().strip() == e:
                return u
        if self.test_mode:
            for u in self.test_data.get('students', []):
                if (u.get('email') or '').lower().strip() == e:
                    return u
        return None

    def delete_user_by_id(self, user_id):
        """회원 삭제 (user_id 기준)"""
        try:
            if self.test_mode:
                before = len(self.test_data['students'])
                self.test_data['students'] = [s for s in self.test_data['students'] if s.get('user_id') != user_id]
                return self.save_test_data() if len(self.test_data['students']) < before else True
            else:
                self.db.collection('students').document(user_id).delete()
                return True
        except Exception as e:
            print(f"회원 삭제 오류: {str(e)}")
            return False

    def save_matching(self, matching_data):
        """매칭 정보 저장"""
        try:
            if self.test_mode:
                matching_id = str(uuid.uuid4())
                matching_data['matching_id'] = matching_id
                self.test_data['matchings'].append(matching_data)
                if not self.save_test_data():
                    return False
                return True
            else:
                # Firestore에 저장
                matching_id = str(uuid.uuid4())
                doc_ref = self.db.collection('matchings').document(matching_id)
                matching_data['matching_id'] = matching_id
                doc_ref.set(matching_data)
                return True
        except Exception as e:
            print(f"매칭 저장 오류: {str(e)}")
            return False

    def get_matchings_for_user(self, user_id):
        """사용자의 매칭 요청 조회"""
        try:
            if self.test_mode:
                return [m for m in self.test_data['matchings'] 
                       if m['sender_id'] == user_id or m['receiver_id'] == user_id]
            else:
                matchings = []
                # 보낸 매칭 요청
                sent = self.db.collection('matchings').where('sender_id', '==', user_id).stream()
                # 받은 매칭 요청
                received = self.db.collection('matchings').where('receiver_id', '==', user_id).stream()
                
                for doc in list(sent) + list(received):
                    matching_data = doc.to_dict()
                    matching_data['id'] = doc.id
                    matching_data['matching_id'] = doc.id  # update_matching에서 사용
                    matchings.append(matching_data)
                return matchings
        except Exception as e:
            print(f"매칭 조회 오류: {str(e)}")
            return []

    def update_matching(self, matching_data):
        """매칭 상태 업데이트"""
        try:
            if self.test_mode:
                for match in self.test_data['matchings']:
                    if match['matching_id'] == matching_data['matching_id']:
                        match.update(matching_data)
                        self.save_test_data()  # 파일에 저장
                        return True
                return False
            else:
                # Firestore 업데이트
                doc_ref = self.db.collection('matchings').document(matching_data['matching_id'])
                doc_ref.update(matching_data)
                return True
        except Exception as e:
            print(f"매칭 업데이트 오류: {str(e)}")
            return False
    
    def get_profile(self, user_id):
        """사용자 프로필 조회"""
        try:
            if self.test_mode:
                for student in self.test_data['students']:
                    if student.get('user_id') == user_id:
                        return student
                return None
            
            doc = self.db.collection(COLLECTION_NAME).document(user_id).get()
            if doc.exists:
                profile_data = doc.to_dict()
                profile_data['user_id'] = doc.id  # user_id 추가
                return profile_data
            return None
        except Exception as e:
            print(f"프로필 조회 중 오류 발생: {str(e)}")
            raise

    def get_profiles_batch(self, user_ids):
        """여러 사용자 프로필을 한 번에 조회 (관리자 등). 반환: dict user_id -> profile"""
        if not user_ids:
            return {}
        seen = set(user_ids)
        user_ids = list(seen)
        try:
            if self.test_mode:
                out = {}
                for uid in user_ids:
                    p = self.get_profile(uid)
                    if p:
                        out[uid] = p
                return out
            refs = [self.db.collection(COLLECTION_NAME).document(uid) for uid in user_ids]
            try:
                docs = self.db.get_all(*refs)
            except (TypeError, AttributeError):
                docs = [self.db.collection(COLLECTION_NAME).document(uid).get() for uid in user_ids]
            out = {}
            for doc in docs:
                if doc.exists:
                    d = doc.to_dict()
                    d['user_id'] = doc.id
                    out[doc.id] = d
            return out
        except Exception as e:
            print(f"배치 프로필 조회 오류: {str(e)}")
            return {}
    
    def update_profile(self, user_id, profile_data):
        """프로필 정보 업데이트"""
        try:
            if self.test_mode:
                for student in self.test_data['students']:
                    if student['id'] == user_id:
                        student.update(profile_data)
                        return True
                return False
            
            profile_data['updated_at'] = firestore.SERVER_TIMESTAMP
            self.db.collection(COLLECTION_NAME).document(user_id).update(profile_data)
            return True
        except Exception as e:
            print(f"프로필 업데이트 중 오류 발생: {str(e)}")
            raise
    
    def delete_profile(self, user_id):
        """프로필 삭제"""
        try:
            if self.test_mode:
                self.test_data['students'] = [s for s in self.test_data['students'] if s['id'] != user_id]
                return True
            
            self.db.collection(COLLECTION_NAME).document(user_id).delete()
            return True
        except Exception as e:
            print(f"프로필 삭제 중 오류 발생: {str(e)}")
            raise
    
    def get_all_profiles(self):
        """모든 프로필 조회"""
        try:
            if self.test_mode:
                return self.test_data['students']
            
            docs = self.db.collection(COLLECTION_NAME).stream()
            return [doc.to_dict() for doc in docs]
        except Exception as e:
            print(f"프로필 목록 조회 중 오류 발생: {str(e)}")
            raise
            
    def create_matching(self, from_id, to_id):
        """매칭 요청 생성"""
        try:
            # 이미 존재하는 매칭 확인
            existing_matching = self.get_existing_matching(from_id, to_id)
            if existing_matching:
                return existing_matching

            if self.test_mode:
                matching = {
                    'id': str(uuid.uuid4()),
                    'from_id': from_id,
                    'to_id': to_id,
                    'status': 'pending',
                    'created_at': datetime.now(),
                    'updated_at': datetime.now()
                }
                self.test_data['matchings'].append(matching)
                return matching
            
            matching_id = str(uuid.uuid4())
            matching_data = {
                'from_id': from_id,
                'to_id': to_id,
                'status': 'pending',
                'created_at': firestore.SERVER_TIMESTAMP,
                'updated_at': firestore.SERVER_TIMESTAMP
            }
            self.db.collection('matchings').document(matching_id).set(matching_data)
            return matching_data
        except Exception as e:
            print(f"매칭 생성 중 오류 발생: {str(e)}")
            raise
            
    def get_matchings(self, user_id):
        """사용자의 매칭 요청 목록 조회"""
        try:
            if self.test_mode:
                return [m for m in self.test_data['matchings'] 
                       if m['to_id'] == user_id or m['from_id'] == user_id]
            
            # 받은 매칭 요청과 보낸 매칭 요청 모두 조회
            received = self.db.collection('matchings').where('to_id', '==', user_id).stream()
            sent = self.db.collection('matchings').where('from_id', '==', user_id).stream()
            
            return [doc.to_dict() for doc in list(received) + list(sent)]
        except Exception as e:
            print(f"매칭 목록 조회 중 오류 발생: {str(e)}")
            raise

    def get_existing_matching(self, from_id, to_id):
        """기존 매칭 요청 확인"""
        try:
            if self.test_mode:
                for matching in self.test_data['matchings']:
                    if (matching['from_id'] == from_id and matching['to_id'] == to_id) or \
                       (matching['from_id'] == to_id and matching['to_id'] == from_id):
                        return matching
                return None
            
            # 양방향 매칭 확인
            matching1 = self.db.collection('matchings').where('from_id', '==', from_id).where('to_id', '==', to_id).limit(1).stream()
            matching2 = self.db.collection('matchings').where('from_id', '==', to_id).where('to_id', '==', from_id).limit(1).stream()
            
            matching1_list = list(matching1)
            matching2_list = list(matching2)
            
            if matching1_list:
                return matching1_list[0].to_dict()
            if matching2_list:
                return matching2_list[0].to_dict()
            return None
        except Exception as e:
            print(f"기존 매칭 확인 중 오류 발생: {str(e)}")
            raise

    def update_matching_status(self, from_id, to_id, status):
        """매칭 상태 업데이트"""
        try:
            if not status in ['pending', 'accepted', 'rejected']:
                raise ValueError("Invalid matching status")

            matching = self.get_existing_matching(from_id, to_id)
            if not matching:
                raise ValueError("Matching not found")

            if self.test_mode:
                for m in self.test_data['matchings']:
                    if (m['from_id'] == from_id and m['to_id'] == to_id) or \
                       (m['from_id'] == to_id and m['to_id'] == from_id):
                        m['status'] = status
                        m['updated_at'] = datetime.now()
                        return m
                return None

            # Firestore에서 매칭 문서 찾기
            matching_query = self.db.collection('matchings').where('from_id', '==', from_id).where('to_id', '==', to_id)
            docs = list(matching_query.stream())
            
            if not docs:
                matching_query = self.db.collection('matchings').where('from_id', '==', to_id).where('to_id', '==', from_id)
                docs = list(matching_query.stream())

            if docs:
                doc_ref = docs[0].reference
                doc_ref.update({
                    'status': status,
                    'updated_at': firestore.SERVER_TIMESTAMP
                })
                return doc_ref.get().to_dict()
            return None
        except Exception as e:
            print(f"매칭 상태 업데이트 중 오류 발생: {str(e)}")
            raise

    def check_nickname_exists(self, nickname):
        """별명 중복 체크"""
        try:
            if self.test_mode:
                return any(student.get('nickname') == nickname for student in self.test_data['students'])
            else:
                # Firestore에서 별명으로 검색
                docs = self.db.collection('students').where('nickname', '==', nickname).limit(1).stream()
                return len(list(docs)) > 0
        except Exception as e:
            print(f"별명 중복 체크 중 오류 발생: {str(e)}")
            return False

    def get_matching_attempts(self, user_id, date):
        """특정 날짜의 매칭 시도 횟수 조회"""
        try:
            if self.test_mode:
                key = f"{user_id}_{date}"
                attempts_data = (self.test_data.get('matching_attempts') or {}).get(key, {})
                return int(attempts_data.get('attempts', 0) or 0)
                
            doc = self.db.collection('matching_attempts').document(f"{user_id}_{date}").get()
            if doc.exists:
                return doc.to_dict().get('attempts', 0)
            return 0
        except Exception as e:
            print(f"매칭 시도 횟수 조회 중 오류: {str(e)}")
            return 0
            
    def increment_matching_attempts(self, user_id, date):
        """매칭 시도 횟수 증가"""
        try:
            if self.test_mode:
                key = f"{user_id}_{date}"
                if 'matching_attempts' not in self.test_data or not isinstance(self.test_data['matching_attempts'], dict):
                    self.test_data['matching_attempts'] = {}
                current = int(self.test_data['matching_attempts'].get(key, {}).get('attempts', 0) or 0)
                self.test_data['matching_attempts'][key] = {
                    'user_id': user_id,
                    'date': date,
                    'attempts': current + 1,
                    'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                }
                self.save_test_data()
                return True
                
            doc_ref = self.db.collection('matching_attempts').document(f"{user_id}_{date}")
            doc = doc_ref.get()
            
            if doc.exists:
                current_attempts = doc.to_dict().get('attempts', 0)
                doc_ref.update({
                    'attempts': current_attempts + 1,
                    'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
            else:
                doc_ref.set({
                    'user_id': user_id,
                    'date': date,
                    'attempts': 1,
                    'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
            return True
        except Exception as e:
            print(f"매칭 시도 횟수 증가 중 오류: {str(e)}")
            return False

    def reset_matching_attempts(self, user_id, date):
        """매칭 시도 횟수 리셋"""
        try:
            if self.test_mode:
                key = f"{user_id}_{date}"
                if 'matching_attempts' not in self.test_data or not isinstance(self.test_data['matching_attempts'], dict):
                    self.test_data['matching_attempts'] = {}
                self.test_data['matching_attempts'][key] = {
                    'user_id': user_id,
                    'date': date,
                    'attempts': 0,
                    'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                }
                self.save_test_data()
                return True
                
            doc_ref = self.db.collection('matching_attempts').document(f"{user_id}_{date}")
            doc = doc_ref.get()
            
            if doc.exists:
                doc_ref.update({
                    'attempts': 0,
                    'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
            else:
                doc_ref.set({
                    'user_id': user_id,
                    'date': date,
                    'attempts': 0,
                    'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
            return True
        except Exception as e:
            print(f"매칭 시도 횟수 리셋 중 오류 발생: {str(e)}")
            return False

    def get_last_reset_date(self, user_id):
        """마지막 리셋 날짜 조회"""
        try:
            if self.test_mode:
                return None
                
            doc = self.db.collection('matching_attempts').document(f"{user_id}_last_reset").get()
            if doc.exists:
                return doc.to_dict().get('last_reset_date', None)
            return None
        except Exception as e:
            print(f"마지막 리셋 날짜 조회 중 오류 발생: {str(e)}")
            return None
    
    def save_message(self, sender_id, receiver_id, message_text):
        """메시지 저장"""
        try:
            message_data = {
                'sender_id': sender_id,
                'receiver_id': receiver_id,
                'message': message_text,
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'read': False
            }
            
            if self.test_mode:
                message_id = str(uuid.uuid4())
                message_data['message_id'] = message_id
                if 'messages' not in self.test_data:
                    self.test_data['messages'] = []
                self.test_data['messages'].append(message_data)
                self.save_test_data()
                return message_id
            else:
                message_id = str(uuid.uuid4())
                message_data['message_id'] = message_id
                doc_ref = self.db.collection('messages').document(message_id)
                doc_ref.set(message_data)
                return message_id
        except Exception as e:
            print(f"메시지 저장 오류: {str(e)}")
            return None
    
    def get_messages(self, user_id, other_user_id):
        """두 사용자 간의 메시지 조회"""
        try:
            if self.test_mode:
                messages = []
                if 'messages' in self.test_data:
                    for msg in self.test_data['messages']:
                        if ((msg['sender_id'] == user_id and msg['receiver_id'] == other_user_id) or
                            (msg['sender_id'] == other_user_id and msg['receiver_id'] == user_id)):
                            messages.append(msg)
                # 시간순 정렬
                messages.sort(key=lambda x: x.get('timestamp', ''))
                return messages
            else:
                messages = []
                # 내가 보낸 메시지
                sent = self.db.collection('messages').where('sender_id', '==', user_id).where('receiver_id', '==', other_user_id).stream()
                # 내가 받은 메시지
                received = self.db.collection('messages').where('sender_id', '==', other_user_id).where('receiver_id', '==', user_id).stream()
                
                for doc in list(sent) + list(received):
                    msg_data = doc.to_dict()
                    msg_data['message_id'] = doc.id
                    messages.append(msg_data)
                
                # 시간순 정렬
                messages.sort(key=lambda x: x.get('timestamp', ''))
                return messages
        except Exception as e:
            print(f"메시지 조회 오류: {str(e)}")
            return []
    
    def get_unread_messages_count(self, user_id):
        """사용자가 받은 읽지 않은 메시지 수 조회"""
        try:
            if self.test_mode:
                if 'messages' not in self.test_data:
                    return 0
                unread_count = 0
                for msg in self.test_data['messages']:
                    if msg.get('receiver_id') == user_id and not msg.get('read', False):
                        unread_count += 1
                return unread_count
            else:
                unread_messages = self.db.collection('messages').where('receiver_id', '==', user_id).where('read', '==', False).stream()
                return len(list(unread_messages))
        except Exception as e:
            print(f"읽지 않은 메시지 수 조회 오류: {str(e)}")
            return 0
    
    def get_unread_messages_by_sender(self, user_id):
        """사용자가 받은 읽지 않은 메시지를 보낸 사람별로 그룹화"""
        try:
            if self.test_mode:
                if 'messages' not in self.test_data:
                    return {}
                unread_by_sender = {}
                for msg in self.test_data['messages']:
                    if msg.get('receiver_id') == user_id and not msg.get('read', False):
                        sender_id = msg.get('sender_id')
                        if sender_id not in unread_by_sender:
                            unread_by_sender[sender_id] = 0
                        unread_by_sender[sender_id] += 1
                return unread_by_sender
            else:
                unread_messages = self.db.collection('messages').where('receiver_id', '==', user_id).where('read', '==', False).stream()
                unread_by_sender = {}
                for doc in unread_messages:
                    msg_data = doc.to_dict()
                    sender_id = msg_data.get('sender_id')
                    if sender_id not in unread_by_sender:
                        unread_by_sender[sender_id] = 0
                    unread_by_sender[sender_id] += 1
                return unread_by_sender
        except Exception as e:
            print(f"읽지 않은 메시지 그룹화 오류: {str(e)}")
            return {}
    
    def mark_messages_as_read(self, user_id, other_user_id):
        """특정 사용자로부터 받은 메시지를 읽음으로 표시"""
        try:
            if self.test_mode:
                if 'messages' not in self.test_data:
                    return True
                for msg in self.test_data['messages']:
                    if msg.get('receiver_id') == user_id and msg.get('sender_id') == other_user_id:
                        msg['read'] = True
                self.save_test_data()
                return True
            else:
                unread_messages = self.db.collection('messages').where('receiver_id', '==', user_id).where('sender_id', '==', other_user_id).where('read', '==', False).stream()
                for doc in unread_messages:
                    doc.reference.update({'read': True})
                return True
        except Exception as e:
            print(f"메시지 읽음 표시 오류: {str(e)}")
            return False

    # ---------- 인스타 공유 요청 ----------
    def save_instagram_share_request(self, requester_id, receiver_id):
        """인스타 공유 요청 생성 (이미 pending이 있으면 생성 안 함)"""
        try:
            if self.test_mode:
                reqs = self.test_data.get('instagram_share_requests', [])
                if any(r.get('requester_id') == requester_id and r.get('receiver_id') == receiver_id and r.get('status') == 'pending' for r in reqs):
                    return None  # 이미 있음
                rid = str(uuid.uuid4())
                req = {
                    'request_id': rid,
                    'requester_id': requester_id,
                    'receiver_id': receiver_id,
                    'status': 'pending',
                    'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                reqs.append(req)
                self.test_data['instagram_share_requests'] = reqs
                self.save_test_data()
                return rid
            else:
                # 중복 pending 확인
                existing = self.db.collection('instagram_share_requests').where('requester_id', '==', requester_id).where('receiver_id', '==', receiver_id).where('status', '==', 'pending').limit(1).stream()
                if list(existing):
                    return None
                rid = str(uuid.uuid4())
                self.db.collection('instagram_share_requests').document(rid).set({
                    'request_id': rid,
                    'requester_id': requester_id,
                    'receiver_id': receiver_id,
                    'status': 'pending',
                    'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
                return rid
        except Exception as e:
            print(f"인스타 공유 요청 저장 오류: {str(e)}")
            return None

    def get_pending_instagram_share_request(self, receiver_id, requester_id):
        """받는 사람 입장에서, 특정 상대가 보낸 pending 요청 조회"""
        try:
            if self.test_mode:
                for r in self.test_data.get('instagram_share_requests', []):
                    if r.get('receiver_id') == receiver_id and r.get('requester_id') == requester_id and r.get('status') == 'pending':
                        return r
                return None
            else:
                docs = self.db.collection('instagram_share_requests').where('receiver_id', '==', receiver_id).where('requester_id', '==', requester_id).where('status', '==', 'pending').limit(1).stream()
                for doc in docs:
                    d = doc.to_dict()
                    d['request_id'] = doc.id
                    return d
                return None
        except Exception as e:
            print(f"인스타 공유 요청 조회 오류: {str(e)}")
            return None

    def get_pending_instagram_share_request_as_requester(self, requester_id, receiver_id):
        """요청자 입장에서, 내가 보낸 pending 요청 조회 (양쪽 수락창: 요청자에게 '수락 대기' 표시용)"""
        try:
            if self.test_mode:
                for r in self.test_data.get('instagram_share_requests', []):
                    if r.get('requester_id') == requester_id and r.get('receiver_id') == receiver_id and r.get('status') == 'pending':
                        return r
                return None
            else:
                docs = self.db.collection('instagram_share_requests').where('requester_id', '==', requester_id).where('receiver_id', '==', receiver_id).where('status', '==', 'pending').limit(1).stream()
                for doc in docs:
                    d = doc.to_dict()
                    d['request_id'] = doc.id
                    return d
                return None
        except Exception as e:
            print(f"인스타 공유 요청(요청자) 조회 오류: {str(e)}")
            return None

    def get_instagram_share_accepted_between(self, user_id_1, user_id_2):
        """두 사용자 간에 인스타 공유가 수락된 상태인지 (채팅창에 프로필 링크 표시용)"""
        try:
            if self.test_mode:
                reqs = self.test_data.get('instagram_share_requests', [])
                for r in reqs:
                    if r.get('status') != 'accepted':
                        continue
                    a, b = r.get('requester_id'), r.get('receiver_id')
                    if (a == user_id_1 and b == user_id_2) or (a == user_id_2 and b == user_id_1):
                        return True
                return False
            else:
                q1 = self.db.collection('instagram_share_requests').where('requester_id', '==', user_id_1).where('receiver_id', '==', user_id_2).where('status', '==', 'accepted').limit(1).stream()
                if list(q1):
                    return True
                q2 = self.db.collection('instagram_share_requests').where('requester_id', '==', user_id_2).where('receiver_id', '==', user_id_1).where('status', '==', 'accepted').limit(1).stream()
                return len(list(q2)) > 0
        except Exception as e:
            print(f"인스타 공유 수락 여부 조회 오류: {str(e)}")
            return False

    def update_instagram_share_request(self, requester_id, receiver_id, status):
        """인스타 공유 요청 수락/거절"""
        try:
            if self.test_mode:
                for r in self.test_data.get('instagram_share_requests', []):
                    if r.get('requester_id') == requester_id and r.get('receiver_id') == receiver_id and r.get('status') == 'pending':
                        r['status'] = status
                        r['responded_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        self.save_test_data()
                        return True
                return False
            else:
                docs = list(self.db.collection('instagram_share_requests').where('requester_id', '==', requester_id).where('receiver_id', '==', receiver_id).where('status', '==', 'pending').stream())
                if not docs:
                    return False
                docs[0].reference.update({
                    'status': status,
                    'responded_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
                return True
        except Exception as e:
            print(f"인스타 공유 요청 업데이트 오류: {str(e)}")
            return False

    def get_rejected_instagram_share_requests(self, requester_id):
        """요청자가 보낸 인스타 공유 요청 중 거절된 것 목록 (알림 표시용)"""
        try:
            if self.test_mode:
                return [r for r in self.test_data.get('instagram_share_requests', []) if r.get('requester_id') == requester_id and r.get('status') == 'rejected']
            else:
                docs = self.db.collection('instagram_share_requests').where('requester_id', '==', requester_id).where('status', '==', 'rejected').stream()
                return [dict(doc.to_dict(), request_id=doc.id) for doc in docs]
        except Exception as e:
            print(f"거절된 인스타 공유 요청 조회 오류: {str(e)}")
            return []

    def get_accepted_instagram_share_requests(self, requester_id):
        """요청자가 보낸 인스타 공유 요청 중 수락된 것 목록 (알림 화면에서 상대 별명·인스타 표시용)"""
        try:
            if self.test_mode:
                return [r for r in self.test_data.get('instagram_share_requests', []) if r.get('requester_id') == requester_id and r.get('status') == 'accepted']
            else:
                docs = self.db.collection('instagram_share_requests').where('requester_id', '==', requester_id).where('status', '==', 'accepted').stream()
                return [dict(doc.to_dict(), request_id=doc.id) for doc in docs]
        except Exception as e:
            print(f"수락된 인스타 공유 요청 조회 오류: {str(e)}")
            return []

    def mark_instagram_share_rejected_as_seen(self, requester_id, receiver_id):
        """거절 알림 읽음 처리 (선택: 목록에서 제거하거나 seen 플래그)"""
        try:
            if self.test_mode:
                reqs = self.test_data.get('instagram_share_requests', [])
                for r in reqs:
                    if r.get('requester_id') == requester_id and r.get('receiver_id') == receiver_id and r.get('status') == 'rejected':
                        r['seen'] = True
                self.save_test_data()
                return True
            else:
                docs = list(self.db.collection('instagram_share_requests').where('requester_id', '==', requester_id).where('receiver_id', '==', receiver_id).where('status', '==', 'rejected').stream())
                for doc in docs:
                    doc.reference.update({'seen': True})
                return True
        except Exception as e:
            return False