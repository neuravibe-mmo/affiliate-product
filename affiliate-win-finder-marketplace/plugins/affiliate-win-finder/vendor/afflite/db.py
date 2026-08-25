#!/usr/bin/env python3
"""
AffLite Core Products SQLite Database Engine (Shopee & TikTok Shop Native)
Database: /Volumes/Agency/Products/data/products.db
"""
import os
import sqlite3

DEFAULT_DB_PATH = "/Volumes/Agency/Products/data/products.db"

def get_connection(db_path=DEFAULT_DB_PATH):
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 30000;")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn

def init_db(db_path=DEFAULT_DB_PATH):
    """
    Initializes native e-commerce tables:
    products, product_variants, product_specifications, product_media,
    product_reviews, ai_marketing_insights, shops, shop_rating_analytics,
    shop_vouchers, search_sessions, search_results.
    """
    try:
        from shopee_research.sqlite_manager import init_db as s_init
        s_init(db_path)
    except Exception:
        pass
    
    conn = get_connection(db_path)
    cursor = conn.cursor()

    # Ensure native indexes are present
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_prod_platform ON products (platform);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_prod_win ON products (win_potential_score);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_reviews_product ON product_reviews(product_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_variants_product ON product_variants(product_id);")

    conn.commit()
    conn.close()
    return True

def get_default_db_path():
    return DEFAULT_DB_PATH

if __name__ == "__main__":
    init_db()
    print(f"✅ Native e-commerce database initialized successfully at {DEFAULT_DB_PATH}")
