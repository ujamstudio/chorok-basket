"""페이지 라우팅 헬퍼. 현재 페이지를 session_state에 저장하고 go()로 전환한다."""

import streamlit as st

HOME = "home"
MAP = "map"
DETAIL = "detail"
AUTH = "auth"
SELL = "sell"
MANAGE = "manage"
CART = "cart"
ORDERS = "orders"


def current_page():
    return st.session_state.get("page", HOME)


def go(page, product_id=None):
    st.session_state["page"] = page
    if product_id is not None:
        st.session_state["selected_product"] = product_id
    st.rerun()


def flash(kind, message):
    """다음 렌더링에서 토스트로 한 번 보여줄 알림 예약 (kind: success|error|info)."""
    st.session_state["flash"] = (kind, message)


def show_flash():
    item = st.session_state.pop("flash", None)
    if not item:
        return
    kind, message = item
    icon = {"success": "✅", "error": "⚠️", "info": "ℹ️"}.get(kind, "ℹ️")
    st.toast(message, icon=icon)
