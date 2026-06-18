"""회원가입 / 로그인 / 세션 관리. 로그인 사용자는 session_state['user']에 둔다."""

import streamlit as st

from src import db
from src import security
from src import config


def current_user():
    return st.session_state.get("user")


def is_logged_in():
    return current_user() is not None


def has_role(role):
    u = current_user()
    return bool(u and u["role"] == role)


def login_session(user_row):
    st.session_state["user"] = {
        "id": user_row["id"],
        "username": user_row["username"],
        "role": user_row["role"],
        "display_name": user_row["display_name"],
        "campus": user_row["campus"],
    }


def logout():
    st.session_state.pop("user", None)
    st.session_state["cart"] = {}  # 장바구니도 비워 다른 사용자에게 남지 않게


def register_user(username, password, password2, role, display_name, campus, phone=None):
    """새 사용자를 등록. (성공여부, user_id 또는 오류 메시지)를 반환한다."""
    username = (username or "").strip()
    display_name = (display_name or "").strip()

    if len(username) < 3:
        return False, "아이디는 3자 이상이어야 합니다."
    if " " in username:
        return False, "아이디에는 공백을 사용할 수 없습니다."
    if len(password) < config.MIN_PASSWORD_LEN:
        return False, f"비밀번호는 {config.MIN_PASSWORD_LEN}자 이상이어야 합니다."
    if password != password2:
        return False, "비밀번호 확인이 일치하지 않습니다."
    if role not in (config.ROLE_RESTAURANT, config.ROLE_STUDENT):
        return False, "올바르지 않은 역할입니다."
    if not display_name:
        return False, "이름/상호명을 입력해주세요."

    conn = db.get_conn()
    try:
        exists = conn.execute(
            "SELECT 1 FROM users WHERE username = ?", (username,)
        ).fetchone()
        if exists:
            return False, "이미 사용 중인 아이디입니다."

        h, s = security.hash_password(password)
        cur = conn.execute(
            """INSERT INTO users (username, password_hash, salt, role, display_name, campus, phone, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (username, h, s, role, display_name, campus,
             (phone or "").strip() or None, db.now_iso()),
        )
        conn.commit()
        return True, cur.lastrowid
    finally:
        conn.close()


def login(username, password):
    conn = db.get_conn()
    try:
        u = conn.execute(
            "SELECT * FROM users WHERE username = ?", ((username or "").strip(),)
        ).fetchone()
    finally:
        conn.close()

    if not u:
        return None
    if security.verify_password(password, u["password_hash"], u["salt"]):
        return u
    return None
