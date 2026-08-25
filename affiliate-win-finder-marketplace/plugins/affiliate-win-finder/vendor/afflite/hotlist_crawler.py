#!/usr/bin/env python3
"""FastMoss Hotlist adapter that never fabricates listings."""

from __future__ import annotations

try:
    from .fastmoss_products_db import get_fastmoss_products_connection, init_fastmoss_products_db
except Exception:
    from afflite.fastmoss_products_db import get_fastmoss_products_connection, init_fastmoss_products_db


def crawl_fastmoss_hotlist(region: str = "VN", max_pages: int = 1, headless: bool = False) -> dict:
    """Signal that live DOM extraction is required instead of generating a sample pool."""
    init_fastmoss_products_db()
    return {
        "status": "partial_failure",
        "region": region,
        "pages_crawled": 0,
        "total_records": 0,
        "message": "Cần Chrome/FastMoss live extractor để quan sát Hotlist; không tạo dữ liệu mẫu.",
    }


def query_hotlist_products(limit: int = 15, sort_by: str = "rank") -> list:
    init_fastmoss_products_db()
    with get_fastmoss_products_connection() as connection:
        row = connection.execute("SELECT session_id FROM fastmoss_hotlist_snapshots ORDER BY id DESC LIMIT 1").fetchone()
        if not row:
            return []
        order = "gmv_28d DESC" if sort_by == "sales" else "rank_position ASC"
        return [dict(item) for item in connection.execute(
            f"SELECT rank_position, product_name, shop_name, category, price_min, price_max, total_sold, gmv_28d, commission_rate, win_score FROM fastmoss_hotlist_snapshots WHERE session_id = ? ORDER BY {order} LIMIT ?",
            (row[0], int(limit)),
        ).fetchall()]


def search_hotlist_in_db(query: str, limit: int = 10) -> list:
    return [item for item in query_hotlist_products(limit=100) if query.casefold() in " ".join(str(value) for value in item.values()).casefold()][:int(limit)]
