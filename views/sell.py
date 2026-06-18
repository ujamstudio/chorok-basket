"""판매하기(식당 전용): 마감 식재료 상품 등록."""

from datetime import date, timedelta

import streamlit as st

from src import config, auth, repo, nav, components


def render():
    st.markdown("## 🧺 마감 식재료 등록하기")

    if not auth.is_logged_in():
        components.login_required_notice("상품 등록은 판매자(식당) 로그인 후 가능해요.")
        return
    if not auth.has_role(config.ROLE_RESTAURANT):
        st.warning("판매자(식당) 계정만 상품을 등록할 수 있어요. 자취생 계정은 구매만 가능합니다.")
        return

    user = auth.current_user()
    st.caption(f"판매자: **{user['display_name']}**")

    with st.form("sell_form", clear_on_submit=False):
        name = st.text_input("상품명", placeholder="예: 유기농 깐 당근 1kg")
        c1, c2 = st.columns(2)
        category = c1.selectbox("카테고리", config.CATEGORIES)
        default_campus = user["campus"] if user["campus"] in config.CAMPUSES else config.CAMPUSES[0]
        campus = c2.selectbox("픽업 위치", config.CAMPUSES,
                              index=config.CAMPUSES.index(default_campus))

        c3, c4, c5 = st.columns(3)
        original_price = c3.number_input("정가(원)", min_value=0, step=100, value=4000)
        sale_price = c4.number_input("마감 할인가(원)", min_value=0, step=100, value=1500)
        quantity = c5.number_input("수량", min_value=1, step=1, value=5)

        expiry = st.date_input(
            "소비기한",
            value=date.today() + timedelta(days=1),
            min_value=date.today(),
        )
        description = st.text_area("상세 설명", placeholder="상품 상태, 보관법, 픽업 안내 등")
        image_file = st.file_uploader("상품 사진 (선택)", type=["png", "jpg", "jpeg", "webp"])

        submitted = st.form_submit_button("등록하기", type="primary", use_container_width=True)

    if not submitted:
        return

    if not name.strip():
        st.error("상품명을 입력해주세요.")
        return
    if sale_price <= 0:
        st.error("판매가는 1원 이상이어야 합니다.")
        return
    if sale_price >= original_price:
        st.error("마감 할인가는 정가보다 낮아야 합니다.")
        return

    image_bytes, image_mime = None, None
    if image_file is not None:
        image_bytes, result = components.validate_image_upload(image_file)
        if image_bytes is None:
            st.error(result)
            return
        image_mime = result

    pid = repo.create_product(
        seller_id=user["id"],
        name=name,
        category=category,
        description=description,
        original_price=int(original_price),
        sale_price=int(sale_price),
        quantity=int(quantity),
        expiry_date=expiry.isoformat(),
        image=image_bytes,
        image_mime=image_mime,
        campus=campus,
    )
    rate = components.discount_rate(int(original_price), int(sale_price))
    nav.flash("success", f"'{name}' 등록 완료! ({rate}% 할인) 🌱")
    nav.go(nav.MANAGE, pid)
