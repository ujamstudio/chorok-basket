"""상품 상세 페이지: 큰 이미지 + 정보 + 수량 선택 + 담기."""

import streamlit as st

from src import config, repo, components, nav, auth, maps


def render():
    pid = st.session_state.get("selected_product")
    product = repo.get_product(pid) if pid is not None else None

    if product is None:
        st.error("상품을 찾을 수 없습니다.")
        if st.button("← 둘러보기로 돌아가기"):
            nav.go(nav.HOME)
        return

    if st.button("← 둘러보기로 돌아가기"):
        nav.go(nav.HOME)

    left, right = st.columns([1, 1.1])

    with left:
        st.markdown(components.image_html(product, cls="detail-img"),
                    unsafe_allow_html=True)

    with right:
        st.markdown(
            f"<div class='badges'>"
            f"{components.discount_badge_html(product['original_price'], product['sale_price'])}"
            f"{components.dday_badge_html(product['expiry_date'])}</div>",
            unsafe_allow_html=True,
        )
        st.markdown(f"## {product['name']}")
        st.markdown(f"🏪 **{product['seller_name']}**")

        dr = components.discount_badge_html(product["original_price"], product["sale_price"])
        st.markdown(
            f"<span class='price-old'>{components.won(product['original_price'])}</span>"
            f"<span class='price-new'>{components.won(product['sale_price'])}</span>"
            + (f"&nbsp;{dr}" if dr else ""),
            unsafe_allow_html=True,
        )

        d = components.days_left(product["expiry_date"])
        dday_txt = "오늘 마감" if d == 0 else (f"{abs(d)}일 지남" if d < 0 else f"{d}일 남음")
        st.markdown(
            f"- 📅 **소비기한:** {product['expiry_date']} ({dday_txt})\n"
            f"- 📍 **픽업 위치:** {product['campus'] or '-'}\n"
            f"- {components.category_emoji(product['category'])} **카테고리:** {product['category']}\n"
            f"- 📦 **남은 수량:** {product['quantity']}개"
        )

        if product["description"]:
            st.markdown("#### 상세 설명")
            st.write(product["description"])

        st.markdown("#### 📍 픽업 위치")
        st.pydeck_chart(maps.single_deck(product), use_container_width=True)

        st.divider()

        if components.days_left(product["expiry_date"]) < 0:
            st.error("소비기한이 지나 더 이상 구매할 수 없습니다.")
            return
        if product["quantity"] <= 0 or product["status"] != config.STATUS_AVAILABLE:
            st.error("이 상품은 품절되었습니다.")
            return

        if auth.has_role(config.ROLE_RESTAURANT):
            st.info("판매자 계정으로는 구매할 수 없어요.")
            return

        max_q = min(product["quantity"], config.MAX_QTY_PER_ITEM)
        qty = st.number_input("수량", min_value=1, max_value=max_q, value=1, step=1)
        st.caption(f"합계: **{components.won(product['sale_price'] * qty)}**")
        if st.button("🛒 장바구니에 담기", type="primary", use_container_width=True):
            components.add_to_cart_action(product, int(qty))
