"""주문 내역(자취생 전용)."""

import streamlit as st

from src import config, auth, repo, nav, components


def render():
    st.markdown("## 🧾 주문 내역")

    if not auth.is_logged_in():
        components.login_required_notice("주문 내역은 로그인 후 확인할 수 있어요.")
        return
    if auth.has_role(config.ROLE_RESTAURANT):
        st.warning("판매자 계정에는 구매 주문 내역이 없어요.")
        return

    user = auth.current_user()
    orders = repo.list_orders(user["id"])

    if not orders:
        st.info("아직 주문 내역이 없어요. 마감 식재료로 알뜰하게 장을 봐보세요! 🌱")
        if st.button("둘러보러 가기", type="primary"):
            nav.go(nav.HOME)
        return

    for entry in orders:
        o = entry["order"]
        items = entry["items"]
        created = (o["created_at"] or "").replace("T", " ")
        with st.expander(
            f"주문 #{o['id']}  ·  {created}  ·  합계 {components.won(o['total_price'])}",
            expanded=False,
        ):
            for it in items:
                rate = components.discount_rate(it["original_price"], it["unit_price"])
                st.markdown(
                    f"- **{components.esc(it['product_name'])}** × {it['quantity']}개 — "
                    f"{components.won(it['subtotal'])} "
                    f"<span class='badge badge-discount'>{rate}%↓</span>",
                    unsafe_allow_html=True,
                )
            if o["pickup_note"]:
                st.caption(f"📝 픽업 메모: {o['pickup_note']}")

            saved = sum((it["original_price"] - it["unit_price"]) * it["quantity"] for it in items)
            st.success(f"이 주문으로 **{components.won(saved)}** 절약했어요 💚")
