"""로그인 / 회원가입 페이지."""

import streamlit as st

from src import config, auth, nav


def render():
    st.markdown(f"## {config.APP_ICON} {config.APP_NAME} 로그인 / 회원가입")
    login_tab, signup_tab = st.tabs(["🔑 로그인", "✏️ 회원가입"])

    with login_tab:
        _render_login()
    with signup_tab:
        _render_signup()


def _render_login():
    st.caption("데모 계정 — 자취생: `student1` / `1234`,  판매자: `greenmart` / `1234`")
    with st.form("login_form"):
        username = st.text_input("아이디")
        password = st.text_input("비밀번호", type="password")
        submitted = st.form_submit_button("로그인", type="primary", use_container_width=True)

    if submitted:
        user = auth.login(username, password)
        if user is None:
            st.error("아이디 또는 비밀번호가 올바르지 않습니다.")
        else:
            auth.login_session(user)
            nav.flash("success", f"{user['display_name']}님, 환영합니다! 🌱")
            nav.go(nav.HOME)


def _render_signup():
    # 역할 선택은 폼 밖에 두어, 선택을 바꾸면 입력 라벨이 즉시 바뀌도록 한다.
    role_label = st.radio(
        "가입 유형",
        [config.ROLE_LABELS[config.ROLE_STUDENT], config.ROLE_LABELS[config.ROLE_RESTAURANT]],
        horizontal=True,
        key="signup_role",
    )
    is_restaurant = role_label == config.ROLE_LABELS[config.ROLE_RESTAURANT]
    role = config.ROLE_RESTAURANT if is_restaurant else config.ROLE_STUDENT
    name_label = "상호명(가게 이름)" if is_restaurant else "닉네임"
    campus_label = "주요 픽업 위치" if is_restaurant else "주 활동 대학가"

    with st.form("signup_form"):
        c1, c2 = st.columns(2)
        username = c1.text_input("아이디 (3자 이상)")
        display_name = c2.text_input(name_label)
        c3, c4 = st.columns(2)
        password = c3.text_input("비밀번호 (8자 이상)", type="password")
        password2 = c4.text_input("비밀번호 확인", type="password")
        c5, c6 = st.columns(2)
        campus = c5.selectbox(campus_label, config.CAMPUSES)
        phone = c6.text_input("연락처 (선택)")
        submitted = st.form_submit_button("회원가입", type="primary", use_container_width=True)

    if submitted:
        ok, result = auth.register_user(
            username, password, password2, role, display_name, campus, phone
        )
        if not ok:
            st.error(result)
        else:
            # 가입 직후 자동 로그인 (성공 여부에 따라 메시지/이동을 일치시킨다)
            user = auth.login(username, password)
            if user:
                auth.login_session(user)
                nav.flash("success", "회원가입 완료! 바로 로그인했어요. 🌱")
                nav.go(nav.HOME)
            else:
                nav.flash("success", "회원가입 완료! 로그인해 주세요.")
                nav.go(nav.AUTH)
