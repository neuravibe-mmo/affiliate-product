#!/usr/bin/env python3
"""
Shopee Seller Intelligence SQLite Database Manager
Manages schema migration and CRUD operations for shops, shop_rating_analytics, and shop_vouchers.
"""
import sqlite3
import json
import os
import sys
from pathlib import Path

def get_project_root() -> Path:
    return Path(__file__).resolve().parent.parent

def get_default_db_path() -> str:
    return os.environ.get("AFFLITE_DB_PATH") or os.environ.get("SHOPEE_DB_PATH") or str(get_project_root() / "data" / "products.db")

DEFAULT_DB_PATH = get_default_db_path()

def get_connection(db_path=None):
    if db_path is None:
        db_path = get_default_db_path()
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn

def init_seller_db(db_path=None):
    if db_path is None:
        db_path = get_default_db_path()
    conn = get_connection(db_path)
    cursor = conn.cursor()

    cursor.executescript("""
    -- 1. Table: shops
    CREATE TABLE IF NOT EXISTS shops (
        shop_id TEXT PRIMARY KEY,
        username TEXT NOT NULL,
        shop_name TEXT NOT NULL,
        url TEXT NOT NULL,
        is_official_shop BOOLEAN DEFAULT 0,
        is_preferred_plus BOOLEAN DEFAULT 0,
        is_shopee_verified BOOLEAN DEFAULT 0,
        follower_count INTEGER DEFAULT 0,
        following_count INTEGER DEFAULT 0,
        item_count INTEGER DEFAULT 0,
        rating_star REAL DEFAULT 5.0,
        rating_good INTEGER DEFAULT 0,
        rating_normal INTEGER DEFAULT 0,
        rating_bad INTEGER DEFAULT 0,
        response_rate INTEGER DEFAULT 100,
        response_time_seconds INTEGER DEFAULT 0,
        response_time_text TEXT,
        cancellation_rate REAL DEFAULT 0.0,
        shop_location TEXT,
        operational_years REAL DEFAULT 0.0,
        seller_health_score REAL DEFAULT 0.0,
        status TEXT DEFAULT 'active',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- 2. Table: shop_rating_analytics
    CREATE TABLE IF NOT EXISTS shop_rating_analytics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        shop_id TEXT NOT NULL,
        total_reviews_audited INTEGER DEFAULT 0,
        star_5_count INTEGER DEFAULT 0,
        star_4_count INTEGER DEFAULT 0,
        star_3_count INTEGER DEFAULT 0,
        star_2_count INTEGER DEFAULT 0,
        star_1_count INTEGER DEFAULT 0,
        reviews_with_media_count INTEGER DEFAULT 0,
        reviews_with_comments_count INTEGER DEFAULT 0,
        product_quality_score REAL DEFAULT 5.0,
        seller_service_score REAL DEFAULT 5.0,
        delivery_speed_score REAL DEFAULT 5.0,
        top_praises_json TEXT,
        top_complaints_json TEXT,
        seller_dispute_attitude TEXT,
        critical_risk_flags TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(shop_id) REFERENCES shops(shop_id) ON DELETE CASCADE
    );

    -- 3. Table: shop_vouchers
    CREATE TABLE IF NOT EXISTS shop_vouchers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        shop_id TEXT NOT NULL,
        voucher_code TEXT,
        discount_value TEXT NOT NULL,
        min_spend REAL DEFAULT 0.0,
        max_discount REAL DEFAULT 0.0,
        voucher_type TEXT,
        usage_percentage INTEGER DEFAULT 0,
        expiry_date TEXT,
        target_scope TEXT DEFAULT 'All Products',
        FOREIGN KEY(shop_id) REFERENCES shops(shop_id) ON DELETE CASCADE
    );

    -- Indexes
    CREATE INDEX IF NOT EXISTS idx_shops_username ON shops(username);
    CREATE INDEX IF NOT EXISTS idx_shops_health_score ON shops(seller_health_score);
    CREATE INDEX IF NOT EXISTS idx_rating_analytics_shop ON shop_rating_analytics(shop_id);
    CREATE INDEX IF NOT EXISTS idx_vouchers_shop ON shop_vouchers(shop_id);
    """)

    conn.commit()
    conn.close()
    return True

def save_seller_data(payload, db_path=DEFAULT_DB_PATH):
    init_seller_db(db_path)
    conn = get_connection(db_path)
    cursor = conn.cursor()

    s = payload.get("shop", {})
    shop_id = str(s.get("shop_id"))
    if not shop_id:
        raise ValueError("Shop payload must include 'shop_id'")

    cursor.execute("""
    INSERT OR REPLACE INTO shops (
        shop_id, username, shop_name, url, is_official_shop, is_preferred_plus,
        is_shopee_verified, follower_count, following_count, item_count,
        rating_star, rating_good, rating_normal, rating_bad,
        response_rate, response_time_seconds, response_time_text,
        cancellation_rate, shop_location, operational_years,
        seller_health_score, status, updated_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
    """, (
        shop_id, s.get("username", ""), s.get("shop_name", ""), s.get("url", ""),
        s.get("is_official_shop", 0), s.get("is_preferred_plus", 0),
        s.get("is_shopee_verified", 0), s.get("follower_count", 0),
        s.get("following_count", 0), s.get("item_count", 0),
        s.get("rating_star", 5.0), s.get("rating_good", 0),
        s.get("rating_normal", 0), s.get("rating_bad", 0),
        s.get("response_rate", 100), s.get("response_time_seconds", 0),
        s.get("response_time_text", "trong vài phút"),
        s.get("cancellation_rate", 0.0), s.get("shop_location", ""),
        s.get("operational_years", 0.0), s.get("seller_health_score", 0.0),
        s.get("status", "active")
    ))

    # Rating Analytics
    ra = payload.get("rating_analytics")
    if ra:
        cursor.execute("DELETE FROM shop_rating_analytics WHERE shop_id = ?", (shop_id,))
        top_praises = ra.get("top_praises", [])
        top_complaints = ra.get("top_complaints", [])
        cursor.execute("""
        INSERT INTO shop_rating_analytics (
            shop_id, total_reviews_audited, star_5_count, star_4_count,
            star_3_count, star_2_count, star_1_count,
            reviews_with_media_count, reviews_with_comments_count,
            product_quality_score, seller_service_score, delivery_speed_score,
            top_praises_json, top_complaints_json, seller_dispute_attitude,
            critical_risk_flags
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            shop_id, ra.get("total_reviews_audited", 0),
            ra.get("star_5_count", 0), ra.get("star_4_count", 0),
            ra.get("star_3_count", 0), ra.get("star_2_count", 0),
            ra.get("star_1_count", 0),
            ra.get("reviews_with_media_count", 0),
            ra.get("reviews_with_comments_count", 0),
            ra.get("product_quality_score", 5.0),
            ra.get("seller_service_score", 5.0),
            ra.get("delivery_speed_score", 5.0),
            json.dumps(top_praises, ensure_ascii=False),
            json.dumps(top_complaints, ensure_ascii=False),
            ra.get("seller_dispute_attitude", "Professional/Supportive"),
            ra.get("critical_risk_flags", "None")
        ))

    # Vouchers
    vouchers = payload.get("vouchers", [])
    cursor.execute("DELETE FROM shop_vouchers WHERE shop_id = ?", (shop_id,))
    for v in vouchers:
        cursor.execute("""
        INSERT INTO shop_vouchers (
            shop_id, voucher_code, discount_value, min_spend, max_discount,
            voucher_type, usage_percentage, expiry_date, target_scope
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            shop_id, v.get("voucher_code", ""), v.get("discount_value", ""),
            v.get("min_spend", 0.0), v.get("max_discount", 0.0),
            v.get("voucher_type", "Shop Voucher"), v.get("usage_percentage", 0),
            v.get("expiry_date", ""), v.get("target_scope", "All Products")
        ))

    conn.commit()
    conn.close()
    return True

def get_seller_profile(shop_id, db_path=DEFAULT_DB_PATH):
    conn = get_connection(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM shops WHERE shop_id = ?", (str(shop_id),))
    shop_row = cursor.fetchone()
    if not shop_row:
        conn.close()
        return None

    cursor.execute("SELECT * FROM shop_rating_analytics WHERE shop_id = ?", (str(shop_id),))
    ra_row = cursor.fetchone()

    cursor.execute("SELECT * FROM shop_vouchers WHERE shop_id = ?", (str(shop_id),))
    voucher_rows = cursor.fetchall()

    # Safely fetch linked products if products table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='products';")
    if cursor.fetchone():
        cursor.execute("SELECT id, product_name, sale_price_min, sale_price_max, rating_score, total_sold, win_potential_score FROM products WHERE shop_id = ?", (str(shop_id),))
        product_rows = cursor.fetchall()
    else:
        product_rows = []

    conn.close()

    ra_dict = dict(ra_row) if ra_row else {}
    if ra_dict:
        ra_dict["top_praises"] = json.loads(ra_dict.get("top_praises_json") or "[]")
        ra_dict["top_complaints"] = json.loads(ra_dict.get("top_complaints_json") or "[]")

    return {
        "shop": dict(shop_row),
        "rating_analytics": ra_dict,
        "vouchers": [dict(v) for v in voucher_rows],
        "linked_products": [dict(p) for p in product_rows]
    }

if __name__ == "__main__":
    init_seller_db()
    print("Shopee Seller Database initialized successfully at:", DEFAULT_DB_PATH)
