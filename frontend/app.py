import streamlit as st
import requests

API = "http://localhost:8000"

st.set_page_config(page_title="AI 체형 스타일리스트", page_icon="👗")


def api_post(path: str, body: dict, token: str | None = None) -> requests.Response:
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    return requests.post(f"{API}{path}", json=body, headers=headers, timeout=10)


def api_get(path: str, token: str) -> requests.Response:
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(f"{API}{path}", headers=headers, timeout=10)


# ── 로그인된 상태 ──────────────────────────────────────────────
if st.session_state.get("token"):
    st.title("AI 체형 스타일리스트 👗")
    st.success(f"로그인 중: {st.session_state.get('email', '')}")

    if st.button("로그아웃"):
        try:
            api_post("/auth/logout", {}, token=st.session_state["token"])
        except Exception:
            pass
        st.session_state.clear()
        st.rerun()

    st.divider()
    st.info("분석 기능은 곧 추가됩니다.")

# ── 비로그인 상태 ─────────────────────────────────────────────
else:
    st.title("AI 체형 스타일리스트 👗")
    tab_login, tab_signup = st.tabs(["로그인", "회원가입"])

    with tab_login:
        st.subheader("로그인")
        email = st.text_input("이메일", key="login_email")
        password = st.text_input("비밀번호", type="password", key="login_pw")

        if st.button("로그인", key="btn_login"):
            if not email or not password:
                st.error("이메일과 비밀번호를 입력해주세요")
            else:
                try:
                    r = api_post("/auth/login", {"email": email, "password": password})
                    if r.status_code == 200:
                        st.session_state["token"] = r.json()["access_token"]
                        st.session_state["email"] = email
                        st.rerun()
                    else:
                        detail = r.json().get("detail", "로그인 실패")
                        st.error(detail)
                except Exception as e:
                    st.error(f"서버 연결 오류: {e}")

    with tab_signup:
        st.subheader("회원가입")
        s_email = st.text_input("이메일", key="signup_email")
        s_pw = st.text_input("비밀번호 (6자 이상)", type="password", key="signup_pw")

        if st.button("회원가입", key="btn_signup"):
            if not s_email or not s_pw:
                st.error("이메일과 비밀번호를 입력해주세요")
            elif len(s_pw) < 6:
                st.error("비밀번호는 6자 이상이어야 합니다")
            else:
                try:
                    r = api_post("/auth/signup", {"email": s_email, "password": s_pw})
                    if r.status_code == 201:
                        st.session_state["token"] = r.json()["access_token"]
                        st.session_state["email"] = s_email
                        st.success("회원가입 완료! 자동으로 로그인됩니다.")
                        st.rerun()
                    else:
                        detail = r.json().get("detail", "회원가입 실패")
                        st.error(detail)
                except Exception as e:
                    st.error(f"서버 연결 오류: {e}")
