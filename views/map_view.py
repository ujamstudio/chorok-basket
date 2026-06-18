"""둘러보기: 왼쪽 대형 지도 + 오른쪽 세로 스크롤 상품 목록."""

import streamlit as st

from src import config, repo, components, maps

MAP_H = 640    # 지도 높이(px)
LIST_H = 600   # 오른쪽 스크롤 목록 높이(px)


def render():
    st.markdown("### 🗺️ 둘러보기 · 지도에서 마감 식재료 찾기")

    c1, c2, c3, c4 = st.columns([2, 1.3, 1.3, 1.3])
    search = c1.text_input("검색", placeholder="예: 당근, 두부, 우유 …", key="browse_search")
    # browse_cat 은 홈 카테고리 칩에서 미리 설정될 수 있다(세션 상태로 자동 반영)
    category = c2.selectbox("카테고리", ["전체"] + config.CATEGORIES, key="browse_cat")
    campus = c3.selectbox("픽업 위치", ["전체"] + config.CAMPUSES, key="browse_campus")
    sort_label = c4.selectbox("정렬", list(config.SORT_OPTIONS.keys()), key="browse_sort")

    products = repo.list_products(
        search=search or None,
        category=None if category == "전체" else category,
        campus=None if campus == "전체" else campus,
        sort=config.SORT_OPTIONS[sort_label],
        only_available=True,
    )

    left, right = st.columns([2.3, 1], gap="medium")

    with left:
        if products:
            zoom = 13 if campus != "전체" else 11
            st.pydeck_chart(
                maps.products_deck(products, zoom=zoom, height=MAP_H),
                use_container_width=True,
            )
            st.caption("초록 마커에 마우스를 올리면 상품 정보가 보여요. 오른쪽 목록에서 담기/상세를 누르세요. 🌱")
        else:
            st.info("조건에 맞는 상품이 없어요. 필터를 바꿔보세요. 🌱")

    with right:
        st.markdown(f"**🧺 마감 식재료 {len(products)}개**")
        panel = st.container(height=LIST_H)
        with panel:
            if not products:
                st.caption("표시할 상품이 없어요.")
            for p in products:
                components.product_list_item(p)
