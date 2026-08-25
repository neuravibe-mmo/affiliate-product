#!/usr/bin/env python3
"""
FastMoss Category & Hashtag Trends Independent Database Engine
Database: $AFFILIATE_WIN_FINDER_DATA_DIR/fastmoss_category_trends.db
"""
import sqlite3
import os

DEFAULT_TRENDS_DB_PATH = os.path.join(
    os.environ.get("AFFILIATE_WIN_FINDER_DATA_DIR", os.path.expanduser("~/Library/Application Support/AffiliateWinFinder/data")),
    "fastmoss_category_trends.db",
)

def get_trends_connection(db_path=DEFAULT_TRENDS_DB_PATH):
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 30000;")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn

def init_trends_db(db_path=DEFAULT_TRENDS_DB_PATH):
    conn = get_trends_connection(db_path)
    cursor = conn.cursor()

    # 1. Category Trend Snapshots Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS category_trend_snapshots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        region TEXT DEFAULT 'VN',
        page_number INTEGER DEFAULT 1,
        rank_position INTEGER NOT NULL,
        category_name TEXT NOT NULL,
        category_path TEXT,
        trend_direction TEXT DEFAULT 'STABLE',
        trend_change_text TEXT,
        trend_change_value REAL DEFAULT 0.0,
        heat_index REAL DEFAULT 0.0,
        impressions INTEGER DEFAULT 0,
        likes INTEGER DEFAULT 0,
        shares INTEGER DEFAULT 0,
        comments INTEGER DEFAULT 0,
        top_ad_product_name TEXT,
        top_ad_roas REAL DEFAULT 0.0,
        raw_json TEXT
    );
    """)

    # 2. Category Trend Analytics Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS category_trend_analytics (
        category_name TEXT PRIMARY KEY,
        region TEXT DEFAULT 'VN',
        latest_rank INTEGER,
        previous_rank INTEGER,
        rank_delta INTEGER DEFAULT 0,
        latest_heat_index REAL DEFAULT 0.0,
        heat_delta REAL DEFAULT 0.0,
        latest_impressions INTEGER DEFAULT 0,
        growth_trend TEXT DEFAULT 'STABLE',
        last_crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 3. Crawl Sessions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS crawl_sessions (
        session_id TEXT PRIMARY KEY,
        crawl_type TEXT DEFAULT 'CATEGORY', -- CATEGORY or HASHTAG
        region TEXT DEFAULT 'VN',
        started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        ended_at TIMESTAMP,
        pages_crawled INTEGER DEFAULT 0,
        total_records INTEGER DEFAULT 0,
        status TEXT DEFAULT 'RUNNING'
    );
    """)

    # 4. Hashtag Trend Snapshots Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS hashtag_trend_snapshots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        region TEXT DEFAULT 'VN',
        page_number INTEGER DEFAULT 1,
        rank_position INTEGER NOT NULL,
        tag_name TEXT NOT NULL,
        category_industry TEXT,
        trend_direction TEXT DEFAULT 'STABLE',
        trend_growth_pct REAL DEFAULT 0.0,
        heat_index REAL DEFAULT 0.0,
        video_count INTEGER DEFAULT 0,
        total_views INTEGER DEFAULT 0,
        top_creator TEXT,
        top_video_url TEXT,
        raw_json TEXT
    );
    """)

    # 5. Hashtag Trend Analytics Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS hashtag_trend_analytics (
        tag_name TEXT PRIMARY KEY,
        region TEXT DEFAULT 'VN',
        category_industry TEXT,
        latest_rank INTEGER,
        previous_rank INTEGER,
        rank_delta INTEGER DEFAULT 0,
        latest_heat_index REAL DEFAULT 0.0,
        latest_video_count INTEGER DEFAULT 0,
        latest_views INTEGER DEFAULT 0,
        growth_status TEXT DEFAULT 'STABLE',
        last_crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    conn.commit()
    conn.close()
    return True

if __name__ == "__main__":
    init_trends_db()
    print(f"Database tables initialized successfully in {DB_PATH}")
