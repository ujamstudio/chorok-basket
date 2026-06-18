"""내 상품 관리(식당 전용): 판매 통계 + 등록 상품 수정/품절/삭제."""

import streamlit as st

from src import config, auth, repo, nav, components


def render():
    st.markdown("## 📊 내 가게 관리")

    if not auth.is_logged_in():
        components.login_required_notice("판매자(식당) 로그인 후 이용할 수 있어요.")
        return
    if not auth.has_role(config.ROLE_RESTAURANT):
        st.warning("판매자(식당) 계정만 이용할 수 있어요.")
        return

    user = auth.current_user()

    stats = repo.seller_stats(user["id"])
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("등록 상품", f"{stats['total_products']}개")
    m2.metric("판매 수량", f"{stats['sold_qty']}개")
    m3.metric("누적 매출", components.won(stats["revenue"]))
    m4.metric("고객 절약액", components.won(stats["saved"]))

    st.divider()
    head_l, head_r = st.columns([3, 1])
    head_l.markdown("### 🧺 등록한 상품")
    if head_r.button("➕ 새 상품 등록", use_container_width=True):
        nav.go(nav.SELL)

    products = repo.list_products(seller_id=user["id"], only_available=False, sort="recent")
    if not products:
        st.info("아직 등록한 상품이 없어요. '새 상품 등록'으로 첫 상품을 올려보세요. 🌱")
        return

    for p in products:
        _product_row(p, user)


def _product_row(p, user):
    """상품 한 줄: 요약 + 수정/품절/삭제 컨트롤(확장 패널)."""
    sold = p["status"] == config.STATUS_SOLDOUT or p["quantity"] <= 0
    status_txt = "🔴 품절" if sold else "🟢 판매중"
    rate = components.discount_rate(p["original_price"], p["sale_price"])
    title = (f"{components.category_emoji(p['category'])} {p['name']}  ·  "
             f"{components.won(p['sale_price'])} ({rate}%↓)  ·  남은 {p['quantity']}개  ·  {status_txt}")

    with st.expander(title):
        with st.form(f"edit_{p['id']}"):
            c1, c2, c3 = st.columns(3)
            original_price = c1.number_input("정가(원)", min_value=0, step=100,
                                             value=int(p["original_price"]), key=f"op_{p['id']}")
            sale_price = c2.number_input("판매가(원)", min_value=0, step=100,
                                         value=int(p["sale_price"]), key=f"sp_{p['id']}")
            quantity = c3.number_input("수량", min_value=0, step=1,
                                       value=int(p["quantity"]), key=f"q_{p['id']}")
            new_status = st.selectbox(
                "상태", [config.STATUS_AVAILABLE, config.STATUS_SOLDOUT],
                index=0 if not sold else 1,
                format_func=lambda s: "판매중" if s == config.STATUS_AVAILABLE else "품절",
                key=f"st_{p['id']}",
            )
            save = st.form_submit_button("💾 저장", type="primary")

        if save:
            if sale_price >= original_price:
                st.error("판매가는 정가보다 낮아야 합니다.")
            else:
                # 수량이 0이면 자동 품절 처리
                status = config.STATUS_SOLDOUT if quantity <= 0 else new_status
                repo.update_product(
                    p["id"], user["id"], original_price=int(original_price),
                    sale_price=int(sale_price), quantity=int(quantity), status=status,
                )
                nav.flash("success", f"'{p['name']}' 수정 완료 ✅")
                nav.go(nav.MANAGE)

        b1, b2 = st.columns(2)
        toggle_label = "↩️ 판매 재개" if sold else "⛔ 품절 처리"
        if b1.button(toggle_label, key=f"toggle_{p['id']}", use_container_width=True):
            repo.set_status(
                p["id"], user["id"],
                config.STATUS_AVAILABLE if sold else config.STATUS_SOLDOUT,
            )
            nav.flash("success", "상태를 변경했어요.")
            nav.go(nav.MANAGE)

        # 삭제는 두 번 확인(체크박스 + 버튼)
        confirm = b2.checkbox("삭제 확인", key=f"delconf_{p['id']}")
        if b2.button("🗑️ 삭제", key=f"del_{p['id']}", use_container_width=True,
                     disabled=not confirm):
            repo.delete_product(p["id"], user["id"])
            nav.flash("success", f"'{p['name']}'을(를) 삭제했어요.")
            nav.go(nav.MANAGE)
