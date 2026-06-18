"""초록바구니 — 대학가 자취생을 위한 마감 식재료 마켓. 실행: streamlit run app.py"""

import streamlit as st

from src import config, db, auth, nav, cart, theme, repo
from views import (home, map_view, product_detail, auth_view, sell, manage,
                   cart_view, orders)

theme.setup_page()
theme.inject_css()
db.init_db()

st.session_state.setdefault("page", nav.HOME)
st.session_state.setdefault("cart", {})


def render_sidebar(impact):
    with st.sidebar:
        st.markdown(
            f"<div class='brand'>{config.APP_ICON} {config.APP_NAME}</div>"
            f"<div class='brand-sub'>대학가 마감 식재료 마켓</div>",
            unsafe_allow_html=True,
        )

        user = auth.current_user()
        if user:
            role_label = config.ROLE_LABELS.get(user["role"], "")
            st.success(f"👤 **{user['display_name']}**\n\n({role_label})")
        else:
            st.info("로그인하면 구매·판매를 시작할 수 있어요.")

        st.divider()

        if st.button("🏠 홈", use_container_width=True):
            nav.go(nav.HOME)
        if st.button("🗺️ 둘러보기", use_container_width=True):
            nav.go(nav.MAP)

        if user is None:
            if st.button("🔑 로그인 / 회원가입", use_container_width=True, type="primary"):
                nav.go(nav.AUTH)
        elif user["role"] == config.ROLE_STUDENT:
            if st.button(f"🛒 장바구니 ({cart.count()})", use_container_width=True):
                nav.go(nav.CART)
            if st.button("🧾 주문 내역", use_container_width=True):
                nav.go(nav.ORDERS)
            if st.button("로그아웃", use_container_width=True):
                auth.logout()
                nav.flash("info", "로그아웃 되었습니다.")
                nav.go(nav.HOME)
        else:
            if st.button("🧺 판매하기", use_container_width=True):
                nav.go(nav.SELL)
            if st.button("📊 내 가게 관리", use_container_width=True):
                nav.go(nav.MANAGE)
            if st.button("로그아웃", use_container_width=True):
                auth.logout()
                nav.flash("info", "로그아웃 되었습니다.")
                nav.go(nav.HOME)

        st.divider()
        st.caption("🌍 우리의 음식 구출 임팩트")
        st.metric("구출한 식재료", f"{impact['rescued']:,}개")
        st.metric("절약한 금액", f"{impact['saved']:,}원")
        st.caption("폐기될 뻔한 식재료를 함께 살렸어요 💚")


_ROUTES = {
    nav.HOME: home.render,
    nav.MAP: map_view.render,
    nav.DETAIL: product_detail.render,
    nav.AUTH: auth_view.render,
    nav.SELL: sell.render,
    nav.MANAGE: manage.render,
    nav.CART: cart_view.render,
    nav.ORDERS: orders.render,
}


def main():
    nav.show_flash()
    impact = repo.platform_impact()   # 렌더당 1회만 조회해 사이드바/홈에서 공유
    st.session_state["_impact"] = impact
    render_sidebar(impact)
    page = nav.current_page()
    render = _ROUTES.get(page, home.render)
    render()


main()
