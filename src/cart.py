"""세션 기반 장바구니. {product_id: 수량}을 session_state['cart']에 보관한다."""

from datetime import date

import streamlit as st

from src import repo, config


def _cart():
    if "cart" not in st.session_state:
        st.session_state["cart"] = {}
    return st.session_state["cart"]


def add(product_id, qty=1):
    c = _cart()
    c[product_id] = c.get(product_id, 0) + int(qty)


def set_qty(product_id, qty):
    c = _cart()
    qty = int(qty)
    if qty <= 0:
        c.pop(product_id, None)
    else:
        c[product_id] = qty


def remove(product_id):
    _cart().pop(product_id, None)


def clear():
    st.session_state["cart"] = {}


def count():
    return sum(_cart().values())


def items():
    return list(_cart().items())


def _is_buyable(p):
    if p["status"] != config.STATUS_AVAILABLE or p["quantity"] <= 0:
        return False
    try:
        if date.fromisoformat(p["expiry_date"]) < date.today():
            return False
    except (ValueError, TypeError):
        pass
    return True


def detailed():
    """삭제·품절·만료 상품은 장바구니에서 빼고, 나머지에 상품 정보를 붙여 반환한다.

    제외된 상품명은 session_state['cart_dropped']에 남겨 화면에서 안내한다.
    """
    out, dropped = [], []
    for pid, qty in list(_cart().items()):
        p = repo.get_product(pid)
        if p is None or not _is_buyable(p):
            dropped.append(p["name"] if p is not None else "삭제된 상품")
            _cart().pop(pid, None)
            continue
        out.append({"product": p, "qty": qty, "subtotal": p["sale_price"] * qty})
    st.session_state["cart_dropped"] = dropped
    return out


def total():
    return sum(d["subtotal"] for d in detailed())
