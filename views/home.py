"""메인(홈): 토스풍 랜딩. 둘러보기(지도+목록)는 map_view 페이지로 연결한다."""

import streamlit as st

from src import config, repo, components, auth, nav

_QUICK_CATEGORIES = ["채소", "과일", "정육/계란", "유제품", "베이커리", "반찬/조리식품"]


def render():
    impact = st.session_state.get("_impact") or repo.platform_impact()
    products = repo.list_products(sort="imminent")
    n_products = len(products)
    n_sellers = len({p["seller_name"] for p in products})

    st.markdown(
        "<div class='lp-hero'>"
        "<div class='lp-eyebrow'>🌱 대학가 마감 식재료 마켓</div>"
        "<div class='lp-h1'>버려질 뻔한 신선한 식재료,<br/>자취생의 식탁으로.</div>"
        "<div class='lp-sub'>못난이·소비기한 임박 식재료를 낱개로, 최대 70% 더 싸게.<br/>"
        "지도에서 우리 동네 가게를 찾아보세요.</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    _, m1, m2, _ = st.columns([1, 1.4, 1.4, 1])
    if m1.button("🗺️ 지도에서 찾기", type="primary", use_container_width=True):
        nav.go(nav.MAP)
    if not auth.is_logged_in():
        if m2.button("로그인하고 시작하기", use_container_width=True):
            nav.go(nav.AUTH)
    else:
        if m2.button("🧺 마감 식재료 둘러보기", use_container_width=True):
            nav.go(nav.MAP)

    st.markdown(
        "<div class='lp-stats'>"
        f"<div class='lp-stat'><div class='lp-num'>{impact['rescued']:,}<span>개</span></div>"
        "<div class='lp-lab'>구출한 식재료</div></div>"
        f"<div class='lp-stat'><div class='lp-num'>{impact['saved']:,}<span>원</span></div>"
        "<div class='lp-lab'>함께 절약한 금액</div></div>"
        f"<div class='lp-stat'><div class='lp-num'>{n_sellers}<span>곳</span></div>"
        "<div class='lp-lab'>참여 가게</div></div>"
        f"<div class='lp-stat'><div class='lp-num'>{n_products}<span>개</span></div>"
        "<div class='lp-lab'>지금 판매 중</div></div>"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown("<div class='lp-section-title'>왜 초록바구니인가요?</div>", unsafe_allow_html=True)
    st.markdown(
        "<div class='lp-feat-grid'>"
        "<div class='lp-feat'><div class='lp-feat-ico'>🧺</div>"
        "<div class='lp-feat-title'>딱 필요한 만큼, 낱개로</div>"
        "<div class='lp-feat-desc'>당근 1개, 두부 1모처럼 자취생에게 맞는 소량 단위로 구매해요. 남기지 않으니 더 알뜰해요.</div></div>"
        "<div class='lp-feat'><div class='lp-feat-ico'>🏷️</div>"
        "<div class='lp-feat-title'>최대 70% 마감 할인</div>"
        "<div class='lp-feat-desc'>소비기한 임박·못난이 식재료를 정가보다 훨씬 싸게. 맛과 신선함은 그대로예요.</div></div>"
        "<div class='lp-feat'><div class='lp-feat-ico'>🗺️</div>"
        "<div class='lp-feat-title'>우리 동네 지도에서 바로</div>"
        "<div class='lp-feat-desc'>캠퍼스 근처 가게를 지도에서 찾고, 가까운 곳에서 픽업해요.</div></div>"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown("<div class='lp-section-title'>무엇을 찾고 있나요?</div>", unsafe_allow_html=True)
    chip_cols = st.columns(len(_QUICK_CATEGORIES))
    for col, cat in zip(chip_cols, _QUICK_CATEGORIES):
        label = f"{components.category_emoji(cat)} {cat}"
        if col.button(label, key=f"lp_cat_{cat}", use_container_width=True):
            st.session_state["browse_cat"] = cat   # 둘러보기 카테고리 필터 미리 선택
            nav.go(nav.MAP)

    if products:
        st.markdown("<div class='lp-section-title'>🔥 지금 마감 임박</div>", unsafe_allow_html=True)
        st.markdown(
            "<div class='lp-section-sub'>소비기한이 가장 임박한 식재료예요. 서두르세요!</div>",
            unsafe_allow_html=True,
        )
        cols = st.columns(4)
        for col, p in zip(cols, products[:4]):
            with col:
                components.product_card(p)
        if st.button("더 많은 마감 식재료 보기 →", use_container_width=True):
            nav.go(nav.MAP)

    st.markdown(
        "<div class='lp-cta'>"
        "<div class='lp-cta-title'>지금 우리 동네 마감 식재료를 확인해보세요</div>"
        "<div class='lp-cta-sub'>버리면 쓰레기, 나누면 한 끼. 자취생도 지구도 웃어요 🌱</div>"
        "</div>",
        unsafe_allow_html=True,
    )
    _, c, _ = st.columns([1, 1.6, 1])
    if c.button("🗺️ 지도에서 마감 식재료 찾기", type="primary", use_container_width=True, key="lp_cta_btn"):
        nav.go(nav.MAP)
