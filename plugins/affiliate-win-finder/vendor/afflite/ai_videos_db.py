#!/usr/bin/env python3
"""
Database Schema and Connection Manager for FastMoss Top AI Videos
Database: $AFFILIATE_WIN_FINDER_DATA_DIR/fastmoss_ai_videos.db
"""
import sqlite3
import os

DEFAULT_AI_VIDEOS_DB_PATH = os.path.join(
    os.environ.get("AFFILIATE_WIN_FINDER_DATA_DIR", os.path.expanduser("~/Library/Application Support/AffiliateWinFinder/data")),
    "fastmoss_ai_videos.db",
)

def get_ai_videos_connection(db_path=DEFAULT_AI_VIDEOS_DB_PATH):
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 30000;")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn

def init_ai_videos_db(db_path=DEFAULT_AI_VIDEOS_DB_PATH):
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    os.makedirs(os.path.join(os.path.dirname(db_path), "thumbnails", "ai_videos"), exist_ok=True)
    
    conn = get_ai_videos_connection(db_path)
    cursor = conn.cursor()

    # 1. Categories Table (Main Categories & Sub-menus)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ai_video_categories (
        category_id TEXT PRIMARY KEY,
        category_name TEXT NOT NULL,
        parent_category_id TEXT DEFAULT NULL,
        total_videos_tracked INTEGER DEFAULT 0,
        total_gmv REAL DEFAULT 0.0,
        total_sold INTEGER DEFAULT 0,
        last_updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 2. Main AI Videos Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ai_videos (
        video_id TEXT PRIMARY KEY,
        rank_position INTEGER NOT NULL,
        category_id TEXT NOT NULL,
        product_name TEXT NOT NULL,
        product_price_min REAL DEFAULT 0.0,
        product_price_max REAL DEFAULT 0.0,
        published_date TEXT NOT NULL,
        impressions_count INTEGER DEFAULT 0,
        sold_count INTEGER DEFAULT 0,
        revenue_gmv REAL DEFAULT 0.0,
        roas REAL DEFAULT 0.0,
        ai_video_type TEXT DEFAULT 'AI_PROBLEM_SOLUTION', -- AI_AVATAR, AI_VOICEOVER_3D, AI_PRODUCT_DEMO, AI_PROBLEM_SOLUTION
        hook_summary TEXT,
        video_url TEXT,
        thumbnail_url TEXT,
        local_thumbnail_path TEXT,
        crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (category_id) REFERENCES ai_video_categories(category_id)
    );
    """)

    # 3. AI Video Script Patterns & Prompts Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ai_video_patterns (
        pattern_id INTEGER PRIMARY KEY AUTOINCREMENT,
        video_id TEXT UNIQUE NOT NULL,
        hook_script TEXT,
        problem_scene TEXT,
        solution_scene TEXT,
        social_proof_scene TEXT,
        cta_scene TEXT,
        generated_videofactory_prompt TEXT,
        estimated_duration_sec INTEGER DEFAULT 35,
        target_audience TEXT,
        last_analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (video_id) REFERENCES ai_videos(video_id)
    );
    """)

    # 4. Snapshots Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ai_video_snapshots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        category_id TEXT NOT NULL,
        page_number INTEGER NOT NULL,
        rank_position INTEGER NOT NULL,
        video_id TEXT NOT NULL,
        product_name TEXT NOT NULL,
        impressions_count INTEGER DEFAULT 0,
        sold_count INTEGER DEFAULT 0,
        revenue_gmv REAL DEFAULT 0.0,
        roas REAL DEFAULT 0.0,
        published_date TEXT,
        local_thumbnail_path TEXT,
        raw_json TEXT
    );
    """)

    # 5. Sessions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ai_video_crawl_sessions (
        session_id TEXT PRIMARY KEY,
        started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        completed_at TIMESTAMP,
        category_id TEXT DEFAULT 'all',
        pages_crawled INTEGER DEFAULT 0,
        total_videos_collected INTEGER DEFAULT 0,
        thumbnails_downloaded INTEGER DEFAULT 0,
        status TEXT DEFAULT 'running',
        notes TEXT
    );
    """)

    conn.commit()
    conn.close()
    return True

if __name__ == "__main__":
    init_ai_videos_db()
    print("✅ Initialized fastmoss_ai_videos.db successfully with 5 tables.")
