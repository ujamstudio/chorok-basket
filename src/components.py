"""재사용 UI 컴포넌트(상품 카드·배지·이미지)와 표시용 헬퍼."""

import base64
import html as _html
from datetime import date

import streamlit as st

from src import config
from src import auth
from src import cart
from src import nav


def won(amount):
    return f"{int(amount):,}원"


def discount_rate(original, sale):
    if not original or original <= 0:
        return 0
    return round((original - sale) / original * 100)


def days_left(expiry_date):
    """소비기한까지 남은 일수(과거면 음수)."""
    try:
        d = date.fromisoformat(expiry_date)
    except (ValueError, TypeError):
        return 0
    return (d - date.today()).days


def category_emoji(category):
    return config.CATEGORY_EMOJI.get(category, "🛒")


def dday_text(expiry_date):
    """마감까지 남은 일수를 짧은 텍스트로(지도 툴팁 등 평문용)."""
    d = days_left(expiry_date)
    if d < 0:
        return "마감 지남"
    if d == 0:
        return "오늘 마감"
    return f"D-{d}"


def campus_latlon(campus):
    """대학가 이름 → (위도, 경도). 미등록이면 '기타' 좌표."""
    return config.CAMPUS_COORDS.get(campus, config.CAMPUS_COORDS["기타"])


def product_latlon(product):
    """상품의 지도 좌표(가게 좌표 우선, 없으면 대학가 좌표). id로 소폭 분산해 겹침 방지."""
    pid = int(product["id"])
    seller = product["seller_name"] if "seller_name" in product.keys() else None
    if seller and seller in config.SELLER_COORDS:
        lat, lon = config.SELLER_COORDS[seller]
        lat += ((pid * 53) % 100 - 50) / 40000.0   # 가게 주변 ~±0.1km
        lon += ((pid * 97) % 100 - 50) / 40000.0
        return lat, lon
    lat, lon = campus_latlon(product["campus"])
    lat += ((pid * 53) % 100 - 50) / 7000.0         # 대학가 주변 ~±0.7km
    lon += ((pid * 97) % 100 - 50) / 7000.0
    return lat, lon


def esc(text):
    """HTML 특수문자 이스케이프(주입 방지)."""
    return _html.escape(str(text if text is not None else ""))


def discount_badge_html(original, sale):
    r = discount_rate(original, sale)
    if r <= 0:
        return ""
    return f"<span class='badge badge-discount'>{r}% 할인</span>"


def dday_badge_html(expiry_date):
    d = days_left(expiry_date)
    if d < 0:
        label, cls = "마감 지남", "badge-expired"
    elif d == 0:
        label, cls = "오늘 마감", "badge-soon"
    elif d <= config.IMMINENT_DAYS:
        label, cls = f"D-{d} 마감임박", "badge-soon"
    else:
        label, cls = f"D-{d}", "badge-dday"
    return f"<span class='badge {cls}'>{label}</span>"


@st.cache_data(show_spinner=False)
def _img_data_uri(blob, mime):
    return f"data:{mime};base64,{base64.b64encode(blob).decode()}"


def image_html(product, cls="card-img"):
    """상품 이미지를 base64 data URI로, 없으면 카테고리 이모지 플레이스홀더."""
    img = product["image"] if "image" in product.keys() else None
    if img:
        # 화이트리스트 외 MIME은 image/png로 강제 → 속성 탈출/저장형 XSS 차단
        mime = product["image_mime"]
        if mime not in config.ALLOWED_IMAGE_MIME:
            mime = "image/png"
        return f"<img class='{cls}' src='{_img_data_uri(bytes(img), mime)}'/>"
    emoji = category_emoji(product["category"])
    return f"<div class='{cls} placeholder'>{emoji}</div>"


def validate_image_upload(image_file):
    """업로드 이미지를 검증해 (bytes, mime) 또는 (None, 오류메시지)를 반환한다.

    클라이언트가 보낸 MIME은 믿지 않고 파일 매직바이트로 실제 형식을 판별한다.
    """
    data = image_file.getvalue()
    if len(data) > config.MAX_IMAGE_BYTES:
        limit_mb = config.MAX_IMAGE_BYTES // (1024 * 1024)
        return None, f"이미지는 {limit_mb}MB 이하만 업로드할 수 있어요."
    mime = None
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        mime = "image/png"
    elif data[:3] == b"\xff\xd8\xff":
        mime = "image/jpeg"
    elif data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        mime = "image/webp"
    if mime is None:
        return None, "지원하지 않는 이미지 형식입니다(PNG/JPEG/WEBP만 가능)."
    return data, mime


def product_card(product):
    """그리드용 상품 카드(이미지+정보+버튼)를 현재 컬럼에 렌더링한다."""
    with st.container(border=True):
        st.markdown(
            f"""
            {image_html(product)}
            <div class='pinfo'>
              <div class='badges'>{discount_badge_html(product['original_price'], product['sale_price'])}{dday_badge_html(product['expiry_date'])}</div>
              <div class='pname'>{esc(product['name'])}</div>
              <div class='pstore'>🏪 {esc(product['seller_name'])}</div>
              <div class='prices'><span class='price-old'>{won(product['original_price'])}</span><span class='price-new'>{won(product['sale_price'])}</span></div>
              <div class='meta'><span class='chip'>📍 {esc(product['campus'] or '-')}</span><span class='chip'>{category_emoji(product['category'])} {esc(product['category'])}</span></div>
              <div class='stock'>남은 수량 {product['quantity']}개</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2)
        if c1.button("상세보기", key=f"detail_{product['id']}", use_container_width=True):
            nav.go(nav.DETAIL, product["id"])
        if c2.button("🛒 담기", key=f"add_{product['id']}", type="primary",
                     use_container_width=True):
            add_to_cart_action(product)


def product_list_item(product):
    """오른쪽 세로 스크롤 패널용 컴팩트 상품 아이템(썸네일+정보+버튼)."""
    with st.container(border=True):
        c1, c2 = st.columns([1, 2.4])
        with c1:
            st.markdown(image_html(product, cls="list-img"), unsafe_allow_html=True)
        with c2:
            st.markdown(
                f"<div class='li-badges'>{discount_badge_html(product['original_price'], product['sale_price'])}{dday_badge_html(product['expiry_date'])}</div>"
                f"<div class='li-name'>{esc(product['name'])}</div>"
                f"<div class='li-store'>🏪 {esc(product['seller_name'])} · 📍 {esc(product['campus'] or '-')}</div>"
                f"<div class='li-price'><span class='price-old'>{won(product['original_price'])}</span><span class='price-new'>{won(product['sale_price'])}</span></div>",
                unsafe_allow_html=True,
            )
        b1, b2 = st.columns(2)
        if b1.button("상세", key=f"li_d_{product['id']}", use_container_width=True):
            nav.go(nav.DETAIL, product["id"])
        if b2.button("🛒 담기", key=f"li_a_{product['id']}", type="primary", use_container_width=True):
            add_to_cart_action(product)


def add_to_cart_action(product, qty=1):
    """장바구니 담기 공통 처리(권한 확인 포함). 담은 뒤 화면을 갱신한다."""
    if not auth.is_logged_in():
        nav.flash("info", "로그인 후 담을 수 있어요.")
        nav.go(nav.AUTH)
    elif auth.has_role(config.ROLE_RESTAURANT):
        nav.flash("error", "판매자 계정으로는 구매할 수 없어요.")
        st.rerun()
    else:
        pid = product["id"]
        allowed = min(product["quantity"], config.MAX_QTY_PER_ITEM)
        current = dict(cart.items()).get(pid, 0)
        if product["quantity"] <= 0 or product["status"] != config.STATUS_AVAILABLE:
            nav.flash("error", f"'{product['name']}'은(는) 품절되었어요.")
            st.rerun()
        elif current >= allowed:
            nav.flash("error", f"이미 최대 수량({allowed}개)을 담았어요.")
            st.rerun()
        else:
            add_qty = min(qty, allowed - current)
            cart.add(pid, add_qty)
            if add_qty < qty:
                nav.flash("info", f"재고/구매 상한 때문에 {add_qty}개만 담았어요(최대 {allowed}개).")
            else:
                nav.flash("success", f"'{product['name']}' {add_qty}개를 장바구니에 담았어요 🛒")
            st.rerun()


def login_required_notice(message="이 기능은 로그인 후 이용할 수 있어요."):
    """로그인/권한이 없을 때 안내 + 로그인 버튼."""
    st.warning(message)
    if st.button("로그인 / 회원가입 하러 가기", type="primary"):
        nav.go(nav.AUTH)
