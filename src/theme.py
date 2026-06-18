"""그린 테마 + 토스풍 모던 UI. Pretendard 폰트와 커스텀 CSS를 주입한다."""

import streamlit as st

from src import config


def setup_page():
    st.set_page_config(
        page_title=f"{config.APP_NAME} · 대학가 마감 식재료 마켓",
        page_icon=config.APP_ICON,
        layout="wide",
        initial_sidebar_state="expanded",
    )


def inject_css():
    # config 팔레트를 CSS 변수로 노출하고, 본문 CSS는 var()로 참조한다.
    root = (
        ":root {"
        f"--green:{config.GREEN};"
        f"--green-dark:{config.GREEN_DARK};"
        f"--green-med:{config.GREEN_MED};"
        f"--green-light:{config.GREEN_LIGHT};"
        f"--green-pale:{config.GREEN_PALE};"
        f"--green-bg:{config.GREEN_BG};"
        f"--ink:{config.INK};"
        f"--sub:{config.SUBTEXT};"
        f"--gray-bg:{config.GRAY_BG};"
        f"--border:{config.BORDER};"
        f"--amber:{config.AMBER};"
        f"--red:{config.RED};"
        "}"
    )

    body_css = """
    @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.css');

    /* ── 글꼴/기본 ───────────────────────────────── */
    html, body, .stApp, [class*="css"], button, input, textarea, select,
    [data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"] {
      font-family: 'Pretendard', -apple-system, BlinkMacSystemFont,
                   'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif;
    }
    .stApp { background: #ffffff; color: var(--ink); }
    .block-container { padding-top: 2.2rem; max-width: 1180px; }

    h1, h2, h3, h4 { color: var(--ink); letter-spacing: -0.02em; font-weight: 800; }
    p, span, label, li, div { letter-spacing: -0.01em; }

    /* Streamlit 기본 메뉴/푸터 숨김 */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    [data-testid="stToolbar"] { display: none; }
    [data-testid="stDecoration"] { display: none; }

    /* ── 히어로 배너 ─────────────────────────────── */
    .hero {
      background: linear-gradient(135deg, var(--green) 0%, var(--green-med) 55%, var(--green-light) 100%);
      color: #fff;
      padding: 38px 36px;
      border-radius: 24px;
      margin: 2px 0 22px;
      box-shadow: 0 14px 34px rgba(8, 166, 107, 0.26);
    }
    .hero h1 { color: #fff; margin: 0; font-size: 2.1rem; font-weight: 800; letter-spacing: -0.03em; }
    .hero p { color: rgba(255,255,255,0.92); margin: 10px 0 0; font-size: 1.02rem; font-weight: 500; }

    /* ── 카드(테두리 컨테이너) ───────────────────── */
    div[data-testid="stVerticalBlockBorderWrapper"] {
      border: 1px solid var(--border) !important;
      border-radius: 20px !important;
      background: #fff;
      box-shadow: 0 1px 2px rgba(0,0,0,0.04);
      transition: box-shadow .18s ease, transform .18s ease;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
      box-shadow: 0 12px 30px rgba(17, 24, 39, 0.10);
      transform: translateY(-3px);
    }

    /* 카드 이미지 / 플레이스홀더 */
    .card-img { width: 100%; height: 172px; object-fit: cover; border-radius: 16px; display: block; }
    .card-img.placeholder {
      display: flex; align-items: center; justify-content: center; font-size: 3.4rem;
      background: var(--green-bg); border: none;
    }
    .detail-img { width: 100%; max-height: 380px; object-fit: cover; border-radius: 20px; }
    .detail-img.placeholder {
      height: 320px; display: flex; align-items: center; justify-content: center;
      font-size: 6rem; background: var(--green-bg); border-radius: 20px;
    }

    /* 카드 텍스트 */
    .pinfo { margin-top: 12px; }
    .pname { font-weight: 700; font-size: 1.06rem; color: var(--ink); margin: 6px 0 2px; letter-spacing: -0.01em; }
    .pstore { color: var(--sub); font-size: .85rem; margin-bottom: 8px; }

    /* 가격 */
    .prices { margin: 6px 0; display: flex; align-items: baseline; gap: 6px; }
    .price-old { color: #B0B8C1; text-decoration: line-through; font-size: .84rem; }
    .price-new { color: var(--ink); font-weight: 800; font-size: 1.34rem; letter-spacing: -0.02em; }

    /* 배지(pill) */
    .badges { margin-bottom: 8px; min-height: 26px; }
    .badge {
      display: inline-block; padding: 4px 10px; border-radius: 999px;
      font-size: .74rem; font-weight: 700; margin-right: 6px;
    }
    .badge-discount { background: var(--green-bg); color: var(--green-dark); }
    .badge-dday { background: #EEF2F6; color: #4E5968; }
    .badge-soon { background: #FFF3E5; color: #E07B00; }
    .badge-expired { background: #FDECEE; color: #E03E4C; }

    /* 칩(위치/카테고리) */
    .meta { margin: 8px 0 2px; }
    .chip {
      display: inline-block; background: var(--gray-bg); color: #4E5968;
      border-radius: 8px; padding: 3px 9px; font-size: .76rem; margin-right: 6px;
    }
    .stock { color: #8B95A1; font-size: .8rem; margin-top: 2px; }

    /* ── 오른쪽 스크롤 패널 컴팩트 아이템 ─────────── */
    .list-img { width: 100%; height: 76px; object-fit: cover; border-radius: 12px; display: block; }
    .list-img.placeholder {
      display: flex; align-items: center; justify-content: center;
      font-size: 1.9rem; background: var(--green-bg);
    }
    .li-badges { min-height: 18px; margin-bottom: 3px; }
    .li-name { font-weight: 700; font-size: .96rem; color: var(--ink); line-height: 1.25; letter-spacing: -0.01em; }
    .li-store { color: var(--sub); font-size: .76rem; margin: 2px 0; }
    .li-price { display: flex; align-items: baseline; gap: 5px; margin-top: 1px; }
    .li-price .price-old { font-size: .74rem; }
    .li-price .price-new { font-size: 1.06rem; }

    /* ── 랜딩(메인) 페이지 — 토스풍 ─────────────── */
    .lp-hero {
      background: linear-gradient(135deg, var(--green) 0%, var(--green-med) 55%, var(--green-light) 100%);
      color: #fff; border-radius: 28px; padding: 70px 40px; text-align: center;
      box-shadow: 0 18px 44px rgba(8,166,107,0.28); margin: 2px 0 16px;
    }
    .lp-eyebrow {
      display: inline-block; font-size: .92rem; font-weight: 700; margin-bottom: 16px;
      background: rgba(255,255,255,0.18); padding: 7px 15px; border-radius: 999px;
    }
    .lp-h1 { font-size: 3rem; font-weight: 800; line-height: 1.18; letter-spacing: -0.04em; color: #fff; margin: 4px 0 18px; }
    .lp-sub { font-size: 1.18rem; line-height: 1.6; color: rgba(255,255,255,0.95); font-weight: 500; }

    .lp-stats { display: flex; gap: 14px; margin: 16px 0 6px; flex-wrap: wrap; }
    .lp-stat { flex: 1; min-width: 150px; background: var(--gray-bg); border-radius: 20px; padding: 22px 18px; text-align: center; }
    .lp-num { font-size: 2rem; font-weight: 800; color: var(--green-dark); letter-spacing: -0.03em; }
    .lp-num span { font-size: 1rem; font-weight: 700; margin-left: 2px; }
    .lp-lab { color: var(--sub); font-size: .92rem; font-weight: 600; margin-top: 4px; }

    .lp-section-title { font-size: 1.6rem; font-weight: 800; letter-spacing: -0.03em; margin: 36px 0 4px; color: var(--ink); }
    .lp-section-sub { color: var(--sub); margin-bottom: 16px; }

    .lp-feat-grid { display: flex; gap: 16px; flex-wrap: wrap; }
    .lp-feat {
      flex: 1; min-width: 220px; background: #fff; border: 1px solid var(--border);
      border-radius: 20px; padding: 26px 22px; box-shadow: 0 1px 2px rgba(0,0,0,0.04); transition: .18s;
    }
    .lp-feat:hover { box-shadow: 0 12px 30px rgba(17,24,39,0.10); transform: translateY(-3px); }
    .lp-feat-ico { font-size: 2.4rem; }
    .lp-feat-title { font-size: 1.15rem; font-weight: 800; margin: 10px 0 6px; color: var(--ink); letter-spacing: -0.02em; }
    .lp-feat-desc { color: var(--sub); font-size: .95rem; line-height: 1.55; }

    .lp-cta {
      background: linear-gradient(135deg, var(--green-dark), var(--green));
      color: #fff; border-radius: 24px; padding: 42px; text-align: center;
      margin: 36px 0 6px; box-shadow: 0 14px 34px rgba(8,166,107,0.24);
    }
    .lp-cta-title { font-size: 1.7rem; font-weight: 800; letter-spacing: -0.03em; margin-bottom: 8px; color: #fff; }
    .lp-cta-sub { color: rgba(255,255,255,0.92); }

    /* ── 버튼 ───────────────────────────────────── */
    .stButton > button {
      border-radius: 12px; font-weight: 700; border: none;
      padding: .58rem 1rem; background: var(--gray-bg); color: #333D4B;
      transition: background .15s ease, color .15s ease, transform .05s ease;
    }
    .stButton > button:hover { background: #E5E8EB; color: var(--ink); }
    .stButton > button:active { transform: scale(0.99); }
    .stButton > button[kind="primary"] { background: var(--green); color: #fff; }
    .stButton > button[kind="primary"]:hover { background: var(--green-dark); color: #fff; }
    .stButton > button[kind="primary"]:disabled { background: var(--green-pale); color: #fff; }
    .stDownloadButton > button { border-radius: 12px; font-weight: 700; }

    /* ── 입력 위젯 ─────────────────────────────── */
    [data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="textarea"] {
      border-radius: 12px !important;
    }
    .stTextInput input, .stNumberInput input, .stTextArea textarea, .stDateInput input {
      border-radius: 12px !important;
    }
    [data-testid="stWidgetLabel"] p { font-weight: 600; color: #4E5968; }

    /* 파일 업로더 */
    [data-testid="stFileUploaderDropzone"] { border-radius: 16px; background: var(--gray-bg); border: 1px dashed var(--border); }

    /* ── 지표(metric) 카드 ─────────────────────── */
    [data-testid="stMetric"] {
      background: var(--gray-bg); border-radius: 16px; padding: 16px 18px;
    }
    [data-testid="stMetricLabel"] p { color: var(--sub); font-weight: 600; }
    [data-testid="stMetricValue"] { color: var(--ink); font-weight: 800; letter-spacing: -0.02em; }

    /* ── 알림/탭/확장 ──────────────────────────── */
    [data-testid="stAlert"] { border-radius: 14px; }
    .stTabs [data-baseweb="tab-list"] { gap: 4px; }
    .stTabs [data-baseweb="tab"] { border-radius: 10px 10px 0 0; font-weight: 700; }
    [data-testid="stExpander"] details {
      border-radius: 16px !important; border: 1px solid var(--border) !important; background: #fff;
    }
    [data-testid="stExpander"] summary:hover { color: var(--green-dark); }

    /* 구분선 살짝 옅게 */
    hr { border-color: var(--border); }

    /* ── 사이드바 ──────────────────────────────── */
    [data-testid="stSidebar"] { background: #fff; border-right: 1px solid var(--border); }
    [data-testid="stSidebar"] .stButton > button { text-align: left; }
    .brand { font-size: 1.45rem; font-weight: 800; color: var(--green-dark); letter-spacing: -0.02em; }
    .brand-sub { font-size: .8rem; color: #8B95A1; margin-bottom: 8px; }

    /* ── 애니메이션 ───────────────────────────────── */
    @keyframes fadeUp { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: translateY(0); } }
    @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
    @keyframes gradientShift { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }
    @keyframes popIn { 0% { opacity: 0; transform: scale(.96) translateY(10px); } 100% { opacity: 1; transform: scale(1) translateY(0); } }

    /* 히어로: 은은하게 흐르는 그라데이션 + 텍스트 순차 등장 */
    .lp-hero { background-size: 200% 200%; animation: fadeIn .5s ease both, gradientShift 14s ease-in-out infinite; }
    .lp-hero .lp-eyebrow { animation: fadeUp .6s ease both .05s; }
    .lp-hero .lp-h1 { animation: fadeUp .6s ease both .16s; }
    .lp-hero .lp-sub { animation: fadeUp .6s ease both .30s; }

    /* 통계 카드: 순차 등장 */
    .lp-stats .lp-stat { animation: fadeUp .5s ease both; }
    .lp-stats .lp-stat:nth-child(1) { animation-delay: .05s; }
    .lp-stats .lp-stat:nth-child(2) { animation-delay: .13s; }
    .lp-stats .lp-stat:nth-child(3) { animation-delay: .21s; }
    .lp-stats .lp-stat:nth-child(4) { animation-delay: .29s; }

    /* 가치제안 카드: 순차 팝인 */
    .lp-feat-grid .lp-feat { animation: popIn .55s ease both; }
    .lp-feat-grid .lp-feat:nth-child(1) { animation-delay: .06s; }
    .lp-feat-grid .lp-feat:nth-child(2) { animation-delay: .16s; }
    .lp-feat-grid .lp-feat:nth-child(3) { animation-delay: .26s; }

    /* 섹션 제목 / 마무리 CTA 등장 + 부드러운 호버(스냅 없는 transition) */
    .lp-section-title { animation: fadeUp .5s ease both; }
    .lp-cta { animation: fadeUp .6s ease both; transition: transform .25s ease, box-shadow .25s ease; }
    .lp-cta:hover { transform: translateY(-2px); box-shadow: 0 20px 44px rgba(8,166,107,0.32); }

    /* 버튼 호버 살짝 떠오름 */
    .stButton > button:hover { transform: translateY(-1px); }
    .stButton > button:active { transform: translateY(0) scale(.99); }

    /* 모션 최소화를 선호하는 사용자 배려 */
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { animation: none !important; transition: none !important; }
    }
    """

    st.markdown(f"<style>{root}{body_css}</style>", unsafe_allow_html=True)


def hero(title, subtitle=""):
    """초록 그라데이션 히어로 배너."""
    st.markdown(
        f"<div class='hero'><h1>{title}</h1>"
        + (f"<p>{subtitle}</p>" if subtitle else "")
        + "</div>",
        unsafe_allow_html=True,
    )
