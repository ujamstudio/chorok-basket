"""장바구니(자취생 전용): 수량 조절·삭제·주문(결제)."""

import streamlit as st

from src import config, auth, cart, repo, nav, components


def render():
    st.markdown("## 🛒 장바구니")

    if not auth.is_logged_in():
        components.login_required_notice("장바구니는 로그인 후 이용할 수 있어요.")
        return
    if auth.has_role(config.ROLE_RESTAURANT):
        st.warning("판매자 계정에는 장바구니 기능이 없어요.")
        return

    detailed = cart.detailed()

    dropped = st.session_state.get("cart_dropped")
    if dropped:
        st.warning("품절·마감되어 장바구니에서 제외된 상품: " + ", ".join(dropped))

    if not detailed:
        st.info("장바구니가 비어 있어요. 마감 식재료를 둘러보세요! 🌱")
        if st.button("둘러보러 가기", type="primary"):
            nav.go(nav.HOME)
        return

    for item in detailed:
        p = item["product"]
        max_q = min(p["quantity"], config.MAX_QTY_PER_ITEM)
        # 재고가 담아둔 수량보다 줄었으면 안내 후 수량을 보정한다(조용한 변경 방지).
        if item["qty"] > max_q:
            nav.flash("info", f"'{p['name']}' 재고가 줄어 수량을 {max_q}개로 조정했어요.")
            cart.set_qty(p["id"], max_q)
            st.rerun()
        with st.container(border=True):
            c1, c2, c3, c4 = st.columns([3, 1.4, 1.4, 0.8])
            with c1:
                st.markdown(f"**{components.category_emoji(p['category'])} {p['name']}**")
                st.caption(f"🏪 {p['seller_name']} · 📍 {p['campus'] or '-'} · 개당 {components.won(p['sale_price'])}")
            new_qty = c2.number_input(
                "수량", min_value=1, max_value=max_q,
                value=item["qty"], step=1, key=f"cart_q_{p['id']}",
            )
            if new_qty != item["qty"]:
                cart.set_qty(p["id"], int(new_qty))
                st.rerun()
            c3.markdown(f"**{components.won(p['sale_price'] * new_qty)}**")
            if c4.button("❌", key=f"cart_del_{p['id']}", help="삭제"):
                cart.remove(p["id"])
                st.rerun()

    st.divider()

    total = sum(d["subtotal"] for d in detailed)
    original_total = sum(d["product"]["original_price"] * d["qty"] for d in detailed)
    saved = original_total - total

    left, right = st.columns([1.4, 1])
    with left:
        pickup_note = st.text_area("픽업 메모 (선택)", placeholder="예: 오후 7시쯤 방문할게요.")
    with right:
        st.metric("결제 예정 금액", components.won(total))
        st.caption(f"정가 대비 **{components.won(saved)}** 절약 💚")

    if st.button("✅ 주문하기", type="primary", use_container_width=True):
        user = auth.current_user()
        ok, result = repo.create_order(user["id"], cart.items(), pickup_note)
        if ok:
            cart.clear()
            nav.flash("success", f"주문 완료! (주문번호 #{result}) 🌱")
            nav.go(nav.ORDERS)
        else:
            st.error(result)
