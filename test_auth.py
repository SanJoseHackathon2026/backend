"""
Step 6 통합 테스트 스크립트.
서버 실행 후: python3 test_auth.py
"""
import requests
import sys

BASE = "http://localhost:8000"
TEST_EMAIL = "test_abts_temp@example.com"
TEST_PW = "Test1234!"


def check(label, resp, expected_status):
    ok = resp.status_code == expected_status
    mark = "PASS" if ok else "FAIL"
    print(f"[{mark}] {label} → {resp.status_code}")
    if not ok:
        print(f"       응답: {resp.text}")
    return ok


passed = 0
failed = 0

# 1. 회원가입
r = requests.post(f"{BASE}/auth/signup", json={"email": TEST_EMAIL, "password": TEST_PW})
if check("POST /auth/signup (신규)", r, 201):
    token = r.json()["access_token"]
    passed += 1
else:
    token = None
    failed += 1

# 2. 동일 이메일 재가입 → 400
r = requests.post(f"{BASE}/auth/signup", json={"email": TEST_EMAIL, "password": TEST_PW})
if check("POST /auth/signup (중복)", r, 400):
    passed += 1
else:
    failed += 1

# 3. 로그인 성공 → 200
r = requests.post(f"{BASE}/auth/login", json={"email": TEST_EMAIL, "password": TEST_PW})
if check("POST /auth/login (정상)", r, 200):
    token = r.json()["access_token"]
    passed += 1
else:
    failed += 1

# 4. 로그인 실패 → 401
r = requests.post(f"{BASE}/auth/login", json={"email": TEST_EMAIL, "password": "wrong!"})
if check("POST /auth/login (틀린 비밀번호)", r, 401):
    passed += 1
else:
    failed += 1

# 5. /me 토큰 있음 → 200
if token:
    r = requests.get(f"{BASE}/auth/me", headers={"Authorization": f"Bearer {token}"})
    if check("GET /auth/me (유효 토큰)", r, 200):
        passed += 1
    else:
        failed += 1

# 6. /me 토큰 없음 → 401
r = requests.get(f"{BASE}/auth/me")
if check("GET /auth/me (토큰 없음)", r, 401):
    passed += 1
else:
    failed += 1

# 7. /me 잘못된 토큰 → 401
r = requests.get(f"{BASE}/auth/me", headers={"Authorization": "Bearer invalid.token.here"})
if check("GET /auth/me (잘못된 토큰)", r, 401):
    passed += 1
else:
    failed += 1

# 8. 로그아웃 → 200
if token:
    r = requests.post(f"{BASE}/auth/logout", headers={"Authorization": f"Bearer {token}"})
    if check("POST /auth/logout", r, 200):
        passed += 1
    else:
        failed += 1

print(f"\n결과: {passed}개 통과 / {failed}개 실패")
sys.exit(0 if failed == 0 else 1)
