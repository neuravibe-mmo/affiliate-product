#!/usr/bin/env python3
"""
FastMoss MCN & TikTok Shop Agency Leaderboard Database Engine
Database: /Volumes/Agency/Products/data/fastmoss_mcn_agencies.db
"""
import sqlite3
import os

DEFAULT_MCN_DB_PATH = "/Volumes/Agency/Products/data/fastmoss_mcn_agencies.db"

def get_mcn_connection(db_path=DEFAULT_MCN_DB_PATH):
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 30000;")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn

def init_mcn_db(db_path=DEFAULT_MCN_DB_PATH):
    conn = get_mcn_connection(db_path)
    cursor = conn.cursor()

    # 1. MCN Snapshots Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS mcn_snapshots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        region TEXT DEFAULT 'VN',
        page_number INTEGER DEFAULT 1,
        rank_position INTEGER NOT NULL,
        mcn_id TEXT NOT NULL,
        mcn_name TEXT NOT NULL,
        logo_url TEXT,
        country TEXT DEFAULT 'VN',
        creator_count INTEGER DEFAULT 0,
        total_followers INTEGER DEFAULT 0,
        gmv_28d REAL DEFAULT 0.0,
        video_count INTEGER DEFAULT 0,
        live_count INTEGER DEFAULT 0,
        raw_json TEXT
    );
    """)

    # 2. MCN Analytics Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS mcn_analytics (
        mcn_id TEXT PRIMARY KEY,
        mcn_name TEXT NOT NULL,
        country TEXT DEFAULT 'VN',
        latest_rank INTEGER,
        previous_rank INTEGER,
        rank_delta INTEGER DEFAULT 0,
        latest_creator_count INTEGER DEFAULT 0,
        latest_followers INTEGER DEFAULT 0,
        latest_gmv_28d REAL DEFAULT 0.0,
        tier_level TEXT DEFAULT 'TIER_2_GROWTH', -- TIER_1_MEGA, TIER_2_GROWTH, TIER_3_BOUTIQUE
        last_crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 3. Crawl Sessions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS crawl_sessions (
        session_id TEXT PRIMARY KEY,
        crawl_type TEXT DEFAULT 'MCN',
        region TEXT DEFAULT 'VN',
        started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        ended_at TIMESTAMP,
        pages_crawled INTEGER DEFAULT 0,
        total_records INTEGER DEFAULT 0,
        status TEXT DEFAULT 'RUNNING'
    );
    """)

    conn.commit()
    conn.close()
    return True

if __name__ == "__main__":
    init_mcn_db()
    print("Database tables initialized successfully in /Volumes/Agency/Products/data/fastmoss_mcn_agencies.db")
