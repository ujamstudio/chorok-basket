"""SQLite 연결·스키마·시드 데이터. 연결은 작업마다 새로 열고 닫는다."""

import os
import sqlite3
from datetime import datetime, date, timedelta

from src import config
from src import security

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(_BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "chorok.db")


def now_iso():
    return datetime.now().isoformat(timespec="seconds")


def today():
    return date.today()


def get_conn():
    """row_factory=Row 인 새 SQLite 연결을 반환한다."""
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    salt          TEXT NOT NULL,
    role          TEXT NOT NULL,            -- 'restaurant' | 'student'
    display_name  TEXT NOT NULL,            -- 상호명 또는 닉네임
    campus        TEXT,
    phone         TEXT,
    created_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    seller_id      INTEGER NOT NULL,
    name           TEXT NOT NULL,
    category       TEXT NOT NULL,
    description    TEXT,
    original_price INTEGER NOT NULL,        -- 정가(원)
    sale_price     INTEGER NOT NULL,        -- 마감 할인가(원)
    quantity       INTEGER NOT NULL,        -- 남은 수량
    expiry_date    TEXT NOT NULL,           -- 소비기한 'YYYY-MM-DD'
    image          BLOB,                    -- 업로드 이미지(없으면 NULL)
    image_mime     TEXT,
    campus         TEXT,                    -- 픽업 위치(대학가)
    status         TEXT NOT NULL DEFAULT 'available',
    created_at     TEXT NOT NULL,
    FOREIGN KEY (seller_id) REFERENCES users (id)
);

CREATE TABLE IF NOT EXISTS orders (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    buyer_id    INTEGER NOT NULL,
    created_at  TEXT NOT NULL,
    total_price INTEGER NOT NULL,
    pickup_note TEXT,
    status      TEXT NOT NULL DEFAULT 'completed',
    FOREIGN KEY (buyer_id) REFERENCES users (id)
);

CREATE TABLE IF NOT EXISTS order_items (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id       INTEGER NOT NULL,
    product_id     INTEGER,                 -- 상품 삭제 시 NULL 처리. 표시는 스냅샷 컬럼만 사용.
    seller_id      INTEGER,                 -- 판매자 통계용 스냅샷
    product_name   TEXT NOT NULL,           -- 주문 시점 상품명 스냅샷
    original_price INTEGER NOT NULL,        -- 주문 시점 정가 스냅샷(절약액 계산용)
    unit_price     INTEGER NOT NULL,        -- 주문 시점 판매가
    quantity       INTEGER NOT NULL,
    subtotal       INTEGER NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders (id)
);
"""


def init_db():
    """테이블을 만들고, 사용자가 없으면 시드 데이터를 채운다(멱등)."""
    conn = get_conn()
    try:
        conn.executescript(_SCHEMA)
        conn.commit()
        count = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
        if count == 0:
            _seed(conn)
    finally:
        conn.close()


def _add_user(conn, username, password, role, display_name, campus, phone=None):
    h, s = security.hash_password(password)
    cur = conn.execute(
        """INSERT INTO users (username, password_hash, salt, role, display_name, campus, phone, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (username, h, s, role, display_name, campus, phone, now_iso()),
    )
    return cur.lastrowid


def _add_product(conn, seller_id, name, category, desc, original, sale, qty, days_left, campus):
    expiry = (today() + timedelta(days=days_left)).isoformat()
    conn.execute(
        """INSERT INTO products
           (seller_id, name, category, description, original_price, sale_price,
            quantity, expiry_date, image, image_mime, campus, status, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, NULL, NULL, ?, ?, ?)""",
        (seller_id, name, category, desc, original, sale, qty, expiry,
         campus, config.STATUS_AVAILABLE, now_iso()),
    )


def _seed(conn):
    """판매자 3곳 + 자취생 1명 + 예시 상품들을 생성한다."""
    R = config.ROLE_RESTAURANT
    S = config.ROLE_STUDENT

    # 판매자(식당/가게)
    mart = _add_user(conn, "greenmart", "1234", R, "초록청과 마트", "서울대입구", "02-111-1111")
    bakery = _add_user(conn, "daily", "1234", R, "데일리 베이커리", "홍대", "02-222-2222")
    deli = _add_user(conn, "banchan", "1234", R, "행복한 반찬가게", "건대입구", "02-333-3333")

    # 구매자(자취생) 데모 계정
    _add_user(conn, "student1", "1234", S, "자취생 김초록", "서울대입구", "010-0000-0000")

    # (seller_id, 상품명, 카테고리, 설명, 정가, 판매가, 수량, 소비기한까지 남은 일수, 픽업위치)
    products = [
        (mart, "유기농 깐 당근 1kg", "채소", "흙 없이 깔끔하게 손질한 당근. 국·볶음 어디에나.", 4500, 1900, 5, 2, "서울대입구"),
        (mart, "바나나 한 송이 (6입)", "과일", "잘 익어 바로 먹기 좋은 바나나.", 3900, 1500, 8, 1, "서울대입구"),
        (mart, "무항생제 계란 10구", "정육/계란", "신선한 무항생제 계란. 소비기한 임박 특가.", 6500, 3500, 6, 3, "서울대입구"),
        (mart, "방울토마토 500g", "과일", "달콤한 방울토마토. 샐러드용으로 추천.", 4800, 2100, 6, 3, "서울대입구"),
        (mart, "시금치 한 단", "채소", "국이나 나물용 신선 시금치.", 2500, 900, 5, 1, "신촌"),
        (mart, "서울우유 1L", "유제품", "소비기한 임박 우유. 빠른 소비 추천.", 2900, 1300, 10, 1, "신촌"),
        (bakery, "통밀 식빵", "베이커리", "당일 구운 통밀 식빵. 내일까지 신선.", 4200, 1500, 7, 1, "홍대"),
        (bakery, "버터 크루아상 4개입", "베이커리", "오늘 마감! 갓 구운 크루아상.", 6000, 2500, 5, 0, "홍대"),
        (deli, "제육볶음 도시락", "반찬/조리식품", "오늘 만든 제육볶음 도시락. 당일 소비.", 6500, 3200, 9, 0, "건대입구"),
        (deli, "모둠 샐러드 채소", "채소", "손질된 모둠 샐러드 채소 한 봉.", 5000, 2000, 4, 1, "회기(경희대)"),
        (deli, "손질 고등어 2손", "수산", "손질 완료된 고등어. 구이용.", 8000, 3900, 3, 2, "한양대"),
        (deli, "두부 3모 묶음", "기타", "국산콩 두부 3모 묶음 특가.", 3000, 1200, 6, 2, "건대입구"),
    ]
    for p in products:
        _add_product(conn, *p)

    # 중앙대 서울(흑석)캠퍼스 인근 대량 샘플 데이터
    _seed_heukseok(conn)

    conn.commit()


def _seed_heukseok(conn):
    """중앙대 흑석캠퍼스 인근 판매처의 낱개·소량 마감 식재료 샘플 데이터.

    일부는 실존 가게(이마트에브리데이 흑석동점, 한마음슈퍼 등), 나머지는 흑석시장 점포 유형.
    """
    R = config.ROLE_RESTAURANT
    HEUK = "흑석(중앙대)"

    chong = _add_user(conn, "chonggak", "1234", R, "총각야채가게", HEUK, "010-4840-2898")
    cheong = _add_user(conn, "heukcheong", "1234", R, "흑석시장 청과", HEUK, "02-812-1010")
    fruit = _add_user(conn, "heukfruit", "1234", R, "흑석 과일가게", HEUK, "02-812-2020")
    everyday = _add_user(conn, "everyday", "1234", R, "이마트에브리데이 흑석동점", HEUK, "02-812-3030")
    hanmaum = _add_user(conn, "hanmaum", "1234", R, "한마음슈퍼", HEUK, "02-812-4040")
    hanaro = _add_user(conn, "hanaro", "1234", R, "하나로마트 흑석점", HEUK, "02-812-5050")
    meat = _add_user(conn, "heukjeongyuk", "1234", R, "흑석시장 정육점", HEUK, "02-812-6060")
    dubu = _add_user(conn, "sondubu", "1234", R, "흑석동 손두부", HEUK, "02-812-7070")
    banchan = _add_user(conn, "heukbanchan", "1234", R, "흑석 엄마손반찬", HEUK, "02-812-8080")

    # (seller_id, 상품명, 카테고리, 설명, 정가, 판매가, 수량, 남은 일수) — 전부 낱개/소량
    items = [
        # 총각야채가게 — 채소 낱개
        (chong, "못난이 당근 1개", "채소", "모양은 별로지만 맛은 그대로. 낱개 판매.", 700, 300, 20, 2),
        (chong, "양파 2개", "채소", "겉껍질만 마른 양파. 소량 낱개.", 1000, 400, 18, 3),
        (chong, "애호박 1개", "채소", "살짝 흠집난 애호박 1개.", 1200, 500, 15, 1),
        (chong, "대파 2대", "채소", "끝만 시든 대파 2대.", 1500, 600, 16, 1),
        (chong, "시들기 직전 시금치 한 줌", "채소", "오늘까지! 데쳐서 드세요.", 2000, 600, 12, 0),
        (chong, "청양고추 10개", "채소", "조금 무른 청양고추 소량.", 1500, 600, 14, 1),
        (chong, "깻잎 15장", "채소", "겉잎 살짝 변색. 한 줌.", 1500, 600, 12, 1),
        # 흑석시장 청과 — 채소 낱개
        (cheong, "감자 3개", "채소", "싹 트기 전 못난이 감자 3개.", 1800, 700, 18, 3),
        (cheong, "무 반 개", "채소", "큰 무를 반으로 소분.", 1500, 700, 12, 2),
        (cheong, "양배추 반 통", "채소", "겉잎 정리한 양배추 반 통.", 2500, 1000, 10, 1),
        (cheong, "브로콜리 1개", "채소", "살짝 반점 있는 브로콜리 1개.", 2500, 1000, 9, 1),
        (cheong, "상추 한 봉", "채소", "겉잎 위주. 오늘 소비 추천.", 1800, 700, 12, 0),
        (cheong, "오이 2개", "채소", "휘었지만 신선한 오이 2개.", 1200, 500, 16, 2),
        (cheong, "쪽파 한 줌", "채소", "파전·계란말이용 쪽파.", 1500, 600, 12, 1),
        # 흑석 과일가게 — 과일 낱개
        (fruit, "흠집 사과 2개", "과일", "흠집뿐, 당도는 그대로.", 2000, 800, 16, 2),
        (fruit, "점박이 바나나 3개", "과일", "검은 점=완숙. 바로 드세요.", 1500, 500, 20, 0),
        (fruit, "무른 토마토 4개", "과일", "소스·찌개용으로 딱.", 2500, 900, 14, 1),
        (fruit, "못난이 귤 5개", "과일", "크기 제각각 귤 5개.", 2000, 800, 18, 2),
        (fruit, "반점 배 1개", "과일", "겉 반점, 속은 시원달콤.", 3000, 1200, 10, 2),
        (fruit, "살짝 무른 키위 3개", "과일", "후숙 완료 키위 3개.", 2500, 1000, 12, 1),
        # 이마트에브리데이 흑석동점 — 임박 유제품/계란/두부
        (everyday, "우유 1L (소비기한 D-1)", "유제품", "내일까지! 임박 특가.", 2900, 1000, 20, 1),
        (everyday, "떠먹는 요거트 2개", "유제품", "임박 요거트 2개 묶음.", 2400, 900, 16, 1),
        (everyday, "계란 5구 소포장", "정육/계란", "낱개 소분 계란 5구.", 2200, 900, 18, 3),
        (everyday, "두부 1모 (임박)", "기타", "소비기한 임박 두부 1모.", 1500, 600, 20, 1),
        (everyday, "슬라이스 치즈 5매", "유제품", "낱개 소분 치즈 5매.", 2500, 1100, 12, 2),
        # 한마음슈퍼 — 채소 낱개 + 임박 유제품
        (hanmaum, "콩나물 한 봉 (임박)", "채소", "오늘 소비 추천 콩나물.", 1500, 600, 14, 0),
        (hanmaum, "느타리버섯 한 줌", "채소", "소량 느타리버섯.", 2000, 800, 12, 1),
        (hanmaum, "숙주 한 봉", "채소", "임박 숙주나물 한 봉.", 1500, 600, 12, 0),
        (hanmaum, "바나나우유 2개", "유제품", "임박 바나나우유 2개.", 2000, 900, 14, 1),
        (hanmaum, "깐 마늘 50g", "채소", "소량 깐 마늘.", 1500, 700, 16, 2),
        # 하나로마트 흑석점 — 채소/과일/계란
        (hanaro, "자투리 모둠버섯 한 줌", "채소", "느타리·새송이 자투리 모둠.", 2500, 1000, 10, 1),
        (hanaro, "못난이 파프리카 2개", "채소", "모양 제각각 파프리카 2개.", 2000, 900, 12, 2),
        (hanaro, "방울토마토 한 줌", "과일", "소분 방울토마토 한 줌.", 2000, 800, 14, 2),
        (hanaro, "계란 10구 (임박)", "정육/계란", "임박 계란 10구.", 4000, 2000, 10, 3),
        (hanaro, "깐 양파 1개", "채소", "손질된 깐 양파 1개.", 1200, 500, 14, 1),
        # 흑석시장 정육점 — 소량/자투리 정육
        (meat, "자투리 돼지고기 200g", "정육/계란", "찌개용 자투리 모음 200g.", 4000, 1900, 8, 1),
        (meat, "닭다리 2개 소포장", "정육/계란", "낱개 닭다리 2개.", 3500, 1700, 9, 1),
        (meat, "다짐육 150g", "정육/계란", "소량 다짐육 150g.", 3000, 1500, 8, 1),
        # 흑석동 손두부 — 두부/콩 제품
        (dubu, "손두부 1모 (오늘 제조)", "기타", "당일 제조, 오늘까지 신선.", 2000, 800, 16, 0),
        (dubu, "순두부 1봉", "기타", "찌개용 순두부 1봉.", 1800, 700, 14, 1),
        (dubu, "유부 소량 한 봉", "기타", "소량 유부 한 봉.", 2000, 900, 10, 2),
        (dubu, "콩비지 1봉", "기타", "비지찌개용 콩비지.", 1500, 500, 12, 1),
        # 흑석 엄마손반찬 — 소량 반찬
        (banchan, "김치 소포장 200g", "반찬/조리식품", "소량 막 담근 김치.", 3000, 1200, 12, 2),
        (banchan, "멸치볶음 100g", "반찬/조리식품", "소량 멸치볶음.", 3000, 1300, 10, 2),
        (banchan, "콩자반 100g", "반찬/조리식품", "소량 콩자반.", 2800, 1100, 10, 3),
        (banchan, "나물 한 줌", "반찬/조리식품", "오늘 무친 나물 소량.", 2500, 1000, 9, 1),
    ]
    for it in items:
        seller_id, name, category, desc, original, sale, qty, days = it
        _add_product(conn, seller_id, name, category, desc, original, sale, qty, days, HEUK)
