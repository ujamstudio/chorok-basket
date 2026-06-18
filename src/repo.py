"""상품 / 주문 데이터 접근 계층 (CRUD). UI가 SQL을 직접 다루지 않도록 캡슐화한다."""

from datetime import date

from src import db
from src import config


def create_product(seller_id, name, category, description, original_price,
                   sale_price, quantity, expiry_date, image=None,
                   image_mime=None, campus=None):
    """상품을 등록하고 새 id 를 반환한다."""
    conn = db.get_conn()
    try:
        cur = conn.execute(
            """INSERT INTO products
               (seller_id, name, category, description, original_price, sale_price,
                quantity, expiry_date, image, image_mime, campus, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (seller_id, name.strip(), category, (description or "").strip(),
             int(original_price), int(sale_price), int(quantity), expiry_date,
             image, image_mime, campus, config.STATUS_AVAILABLE, db.now_iso()),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def get_product(product_id):
    """단일 상품을 판매자 정보와 함께 반환(없으면 None)."""
    conn = db.get_conn()
    try:
        return conn.execute(
            """SELECT p.*, u.display_name AS seller_name,
                      u.campus AS seller_campus, u.phone AS seller_phone
               FROM products p JOIN users u ON p.seller_id = u.id
               WHERE p.id = ?""",
            (product_id,),
        ).fetchone()
    finally:
        conn.close()


def list_products(search=None, category=None, campus=None, sort="imminent",
                  only_available=True, seller_id=None):
    """조건(검색·카테고리·픽업위치·정렬)에 맞는 상품 목록을 반환한다."""
    where = []
    params = []

    if only_available:
        # 판매중 + 재고 보유 + 소비기한이 지나지 않은(오늘 포함) 상품만 노출
        where.append("p.status = ? AND p.quantity > 0 "
                     "AND date(p.expiry_date) >= date('now', 'localtime')")
        params.append(config.STATUS_AVAILABLE)
    if seller_id is not None:
        where.append("p.seller_id = ?")
        params.append(seller_id)
    if search:
        where.append("p.name LIKE ?")
        params.append(f"%{search.strip()}%")
    if category:
        where.append("p.category = ?")
        params.append(category)
    if campus:
        where.append("p.campus = ?")
        params.append(campus)

    order_by = {
        "imminent": "p.expiry_date ASC",
        "discount": "(p.original_price - p.sale_price) * 1.0 / p.original_price DESC",
        "price": "p.sale_price ASC",
        "recent": "p.created_at DESC",
    }.get(sort, "p.expiry_date ASC")

    sql = """SELECT p.*, u.display_name AS seller_name
             FROM products p JOIN users u ON p.seller_id = u.id"""
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += f" ORDER BY {order_by}"

    conn = db.get_conn()
    try:
        return conn.execute(sql, params).fetchall()
    finally:
        conn.close()


def update_product(product_id, seller_id, **fields):
    """본인(seller_id) 상품만 수정하고 변경 행 수를 반환(소유권 강제 → IDOR 방지)."""
    allowed = {"name", "category", "description", "original_price", "sale_price",
               "quantity", "expiry_date", "image", "image_mime", "campus", "status"}
    sets, params = [], []
    for k, v in fields.items():
        if k in allowed:
            sets.append(f"{k} = ?")
            params.append(v)
    if not sets:
        return 0
    params.extend([product_id, seller_id])
    conn = db.get_conn()
    try:
        cur = conn.execute(
            f"UPDATE products SET {', '.join(sets)} WHERE id = ? AND seller_id = ?",
            params,
        )
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()


def set_status(product_id, seller_id, status):
    return update_product(product_id, seller_id, status=status)


def delete_product(product_id, seller_id):
    """본인 상품만 삭제한다. 주문 기록의 참조는 NULL로 정리(스냅샷은 유지)."""
    conn = db.get_conn()
    try:
        # 먼저 주문상세의 product_id 참조를 끊어 dangling 참조를 막는다.
        conn.execute(
            "UPDATE order_items SET product_id = NULL WHERE product_id = ?",
            (product_id,),
        )
        cur = conn.execute(
            "DELETE FROM products WHERE id = ? AND seller_id = ?",
            (product_id, seller_id),
        )
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()


def create_order(buyer_id, items, pickup_note=None):
    """장바구니(items: [(product_id, qty), ...])로 주문을 생성한다.

    재고 검증 → 주문 생성 → 원자적 재고 차감을 한 트랜잭션으로 처리하고,
    (성공여부, order_id 또는 오류 메시지)를 반환한다.
    """
    if not items:
        return False, "장바구니가 비어 있습니다."

    conn = db.get_conn()
    try:
        validated = []
        total = 0
        for pid, qty in items:
            qty = int(qty)
            if qty <= 0:
                continue
            p = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
            if p is None:
                return False, f"상품(id={pid})을 찾을 수 없습니다."
            if p["status"] != config.STATUS_AVAILABLE or p["quantity"] <= 0:
                return False, f"'{p['name']}'은(는) 판매가 종료되었습니다."
            try:
                if date.fromisoformat(p["expiry_date"]) < date.today():
                    return False, f"'{p['name']}'은(는) 소비기한이 지나 구매할 수 없습니다."
            except (ValueError, TypeError):
                pass
            if p["quantity"] < qty:
                return False, f"'{p['name']}'의 재고가 부족합니다(남은 수량 {p['quantity']}개)."
            subtotal = p["sale_price"] * qty
            total += subtotal
            validated.append((p, qty, subtotal))

        if not validated:
            return False, "주문할 수 있는 상품이 없습니다."

        cur = conn.execute(
            """INSERT INTO orders (buyer_id, created_at, total_price, pickup_note, status)
               VALUES (?, ?, ?, ?, 'completed')""",
            (buyer_id, db.now_iso(), total, (pickup_note or "").strip() or None),
        )
        order_id = cur.lastrowid

        for p, qty, subtotal in validated:
            conn.execute(
                """INSERT INTO order_items
                   (order_id, product_id, seller_id, product_name, original_price,
                    unit_price, quantity, subtotal)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (order_id, p["id"], p["seller_id"], p["name"], p["original_price"],
                 p["sale_price"], qty, subtotal),
            )
            # 조건부 원자 차감: DB의 현재 재고를 기준으로 줄여 동시 주문 시 음수/초과판매를 방지.
            cur2 = conn.execute(
                """UPDATE products
                      SET quantity = quantity - ?,
                          status = CASE WHEN quantity - ? <= 0 THEN ? ELSE status END
                    WHERE id = ? AND quantity >= ? AND status = ?""",
                (qty, qty, config.STATUS_SOLDOUT, p["id"], qty, config.STATUS_AVAILABLE),
            )
            if cur2.rowcount == 0:
                conn.rollback()
                return False, f"'{p['name']}'의 재고가 부족합니다. 다시 시도해 주세요."

        conn.commit()
        return True, order_id
    except Exception as e:  # noqa: BLE001 - 트랜잭션 롤백 후 메시지 반환
        conn.rollback()
        return False, f"주문 처리 중 오류가 발생했습니다: {e}"
    finally:
        conn.close()


def list_orders(buyer_id):
    """구매자의 주문을 최신순으로, 각 주문의 상세 항목과 함께 반환한다."""
    conn = db.get_conn()
    try:
        orders = conn.execute(
            "SELECT * FROM orders WHERE buyer_id = ? ORDER BY created_at DESC",
            (buyer_id,),
        ).fetchall()
        result = []
        for o in orders:
            items = conn.execute(
                "SELECT * FROM order_items WHERE order_id = ?", (o["id"],)
            ).fetchall()
            result.append({"order": o, "items": items})
        return result
    finally:
        conn.close()


def seller_stats(seller_id):
    """판매자 대시보드용 통계."""
    conn = db.get_conn()
    try:
        total_products = conn.execute(
            "SELECT COUNT(*) AS c FROM products WHERE seller_id = ?", (seller_id,)
        ).fetchone()["c"]
        row = conn.execute(
            """SELECT COALESCE(SUM(quantity), 0) AS sold_qty,
                      COALESCE(SUM(subtotal), 0) AS revenue,
                      COALESCE(SUM((original_price - unit_price) * quantity), 0) AS saved
               FROM order_items WHERE seller_id = ?""",
            (seller_id,),
        ).fetchone()
        return {
            "total_products": total_products,
            "sold_qty": row["sold_qty"],
            "revenue": row["revenue"],
            "saved": row["saved"],
        }
    finally:
        conn.close()


def platform_impact():
    """플랫폼 전체 임팩트: 구출한 식재료 수량, 구매자가 절약한 총액."""
    conn = db.get_conn()
    try:
        row = conn.execute(
            """SELECT COALESCE(SUM(quantity), 0) AS rescued,
                      COALESCE(SUM((original_price - unit_price) * quantity), 0) AS saved
               FROM order_items"""
        ).fetchone()
        return {"rescued": row["rescued"], "saved": row["saved"]}
    finally:
        conn.close()
