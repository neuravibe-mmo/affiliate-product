#!/usr/bin/env python3
"""
FastMoss Products & Competitor Video Intelligence Dedicated Database Engine
Database: $AFFILIATE_WIN_FINDER_DATA_DIR/fastmoss_products.db
"""
import os
import sqlite3
from typing import Optional

DEFAULT_FASTMOSS_PRODUCTS_DB_PATH = os.path.join(
    os.environ.get("AFFILIATE_WIN_FINDER_DATA_DIR", os.path.expanduser("~/Library/Application Support/AffiliateWinFinder/data")),
    "fastmoss_products.db",
)

def get_fastmoss_products_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    target_path = db_path or DEFAULT_FASTMOSS_PRODUCTS_DB_PATH
    os.makedirs(os.path.dirname(os.path.abspath(target_path)), exist_ok=True)
    conn = sqlite3.connect(target_path, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 30000;")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn

def init_fastmoss_products_db(db_path: Optional[str] = None) -> sqlite3.Connection:
    conn = get_fastmoss_products_connection(db_path)
    cursor = conn.cursor()

    # 1. Table: fastmoss_products (Catalog of trending & analyzed products from FastMoss)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS fastmoss_products (
        product_id TEXT PRIMARY KEY,
        product_name TEXT NOT NULL,
        shop_name TEXT,
        category TEXT,
        price_min REAL DEFAULT 0.0,
        price_max REAL DEFAULT 0.0,
        total_gmv REAL DEFAULT 0.0,
        total_sold INTEGER DEFAULT 0,
        gmv_28d REAL DEFAULT 0.0,
        commission_rate REAL DEFAULT 0.0,
        win_score REAL DEFAULT 0.0,
        url TEXT,
        rating_score REAL DEFAULT 5.0,
        rating_count INTEGER DEFAULT 0,
        total_creators INTEGER DEFAULT 0,
        total_videos INTEGER DEFAULT 0,
        hotness_score REAL DEFAULT 0.0,
        popularity_index REAL DEFAULT 0.0,
        rank_vietnam_sales INTEGER DEFAULT 0,
        rank_category_sales INTEGER DEFAULT 0,
        listed_date TEXT,
        shop_type TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 2. Table: fastmoss_hotlist_snapshots (Time-series hotlist ranking snapshots)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS fastmoss_hotlist_snapshots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        region TEXT DEFAULT 'VN',
        page_number INTEGER DEFAULT 1,
        rank_position INTEGER NOT NULL,
        product_id TEXT NOT NULL,
        product_name TEXT NOT NULL,
        shop_name TEXT,
        category TEXT,
        price_min REAL,
        price_max REAL,
        total_gmv REAL,
        total_sold INTEGER,
        gmv_28d REAL,
        commission_rate REAL,
        win_score REAL
    );
    """)

    # 3. Table: fastmoss_benchmark_videos (Competitor benchmark videos with 28d stats & ROAS)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS fastmoss_benchmark_videos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id TEXT NOT NULL,
        video_id TEXT NOT NULL,
        video_url TEXT,
        author_name TEXT,
        author_followers INTEGER DEFAULT 0,
        sales_count_28d INTEGER DEFAULT 0,
        revenue_28d REAL DEFAULT 0.0,
        ad_spend_28d REAL DEFAULT 0.0,
        roas_28d REAL DEFAULT 0.0,
        play_count INTEGER DEFAULT 0,
        like_count INTEGER DEFAULT 0,
        comment_count INTEGER DEFAULT 0,
        engagement_rate REAL DEFAULT 0.0,
        published_at TEXT,
        ai_hook_analysis TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 4. Table: fastmoss_affiliate_viability (Seller self-selling vs KOC dominance)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS fastmoss_affiliate_viability (
        product_id TEXT PRIMARY KEY,
        is_seller_self_selling BOOLEAN DEFAULT 0,
        self_selling_revenue_share REAL DEFAULT 0.0,
        top_koc_concentration_ratio REAL DEFAULT 0.0,
        total_commercial_creators INTEGER DEFAULT 0,
        longtail_creators_count INTEGER DEFAULT 0,
        affiliate_opportunity_level TEXT DEFAULT 'TRUNG BÌNH',
        opportunity_score INTEGER DEFAULT 50,
        verdict_reason TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 5. Table: fastmoss_sku_analytics (SKU volume share & best-seller breakdown)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS fastmoss_sku_analytics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id TEXT NOT NULL,
        sku_id TEXT,
        sku_name TEXT NOT NULL,
        price REAL DEFAULT 0.0,
        stock INTEGER DEFAULT 0,
        sales_volume_share REAL DEFAULT 0.0,
        is_best_seller BOOLEAN DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 6. Table: fastmoss_related_graph (Related products cross-sell network)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS fastmoss_related_graph (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        target_product_id TEXT NOT NULL,
        related_product_id TEXT NOT NULL,
        related_product_name TEXT NOT NULL,
        category TEXT,
        price REAL DEFAULT 0.0,
        correlation_score REAL DEFAULT 0.5,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 7. Table: fastmoss_crawl_sessions (Crawl sessions audit)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS fastmoss_crawl_sessions (
        session_id TEXT PRIMARY KEY,
        crawl_type TEXT DEFAULT 'HOTLIST',
        region TEXT DEFAULT 'VN',
        started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        ended_at TIMESTAMP,
        pages_crawled INTEGER DEFAULT 0,
        total_records INTEGER DEFAULT 0,
        status TEXT DEFAULT 'RUNNING',
        notes TEXT
    );
    """)

    # Indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_fm_hotlist_sess ON fastmoss_hotlist_snapshots (session_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_fm_hotlist_rank ON fastmoss_hotlist_snapshots (region, rank_position);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_fm_vids_prod ON fastmoss_benchmark_videos (product_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_fm_sku_prod ON fastmoss_sku_analytics (product_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_fm_graph_target ON fastmoss_related_graph (target_product_id);")

    conn.commit()
    return conn

def get_default_fastmoss_products_db_path() -> str:
    return DEFAULT_FASTMOSS_PRODUCTS_DB_PATH

if __name__ == "__main__":
    init_fastmoss_products_db()
    print(f"✅ Initialized fastmoss_products.db successfully at {DEFAULT_FASTMOSS_PRODUCTS_DB_PATH}")
