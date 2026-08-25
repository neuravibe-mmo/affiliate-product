#!/usr/bin/env python3
"""
FastMoss Category Trends SQLite Database Engine
Manages dedicated storage and time-series trend delta tracking for product category analytics.
"""
import os
import sqlite3
import json
from datetime import datetime
from typing import Optional, List, Dict, Any, Tuple

DEFAULT_TRENDS_DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "fastmoss_category_trends.db"
)

def get_trends_db_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    target_path = db_path or DEFAULT_TRENDS_DB_PATH
    os.makedirs(os.path.dirname(os.path.abspath(target_path)), exist_ok=True)
    conn = sqlite3.connect(target_path, timeout=30.0)
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    return conn

def init_trends_db(db_path: Optional[str] = None) -> sqlite3.Connection:
    conn = get_trends_db_connection(db_path)
    cursor = conn.cursor()

    # Table 1: Category Trend Snapshots
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS category_trend_snapshots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        crawled_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        region TEXT NOT NULL DEFAULT 'VN',
        page_number INTEGER NOT NULL,
        rank_position INTEGER NOT NULL,
        category_name TEXT NOT NULL,
        category_path TEXT,
        category_id TEXT,
        trend_direction TEXT,
        trend_change_text TEXT,
        trend_change_value REAL DEFAULT 0.0,
        heat_index REAL DEFAULT 0.0,
        impressions INTEGER DEFAULT 0,
        likes INTEGER DEFAULT 0,
        shares INTEGER DEFAULT 0,
        comments INTEGER DEFAULT 0,
        raw_json TEXT
    );
    """)

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_snapshots_session ON category_trend_snapshots (session_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_snapshots_category ON category_trend_snapshots (category_name, region);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_snapshots_rank ON category_trend_snapshots (region, rank_position);")

    # Table 2: Category Trend Analytics (Master / Aggregated Tracking)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS category_trend_analytics (
        category_name TEXT NOT NULL,
        region TEXT NOT NULL DEFAULT 'VN',
        latest_rank INTEGER,
        previous_rank INTEGER,
        rank_delta INTEGER DEFAULT 0,
        latest_heat_index REAL DEFAULT 0.0,
        heat_delta REAL DEFAULT 0.0,
        latest_impressions INTEGER DEFAULT 0,
        latest_likes INTEGER DEFAULT 0,
        latest_shares INTEGER DEFAULT 0,
        latest_comments INTEGER DEFAULT 0,
        growth_trend TEXT DEFAULT 'STABLE',
        consecutive_appearances INTEGER DEFAULT 1,
        first_seen_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        last_crawled_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (category_name, region)
    );
    """)

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_analytics_rank ON category_trend_analytics (region, latest_rank);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_analytics_growth ON category_trend_analytics (growth_trend);")

    # Table 3: Crawl Sessions Audit
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS crawl_sessions (
        session_id TEXT PRIMARY KEY,
        started_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        ended_at DATETIME,
        region TEXT NOT NULL DEFAULT 'VN',
        pages_crawled INTEGER DEFAULT 0,
        total_records INTEGER DEFAULT 0,
        status TEXT DEFAULT 'IN_PROGRESS',
        notes TEXT
    );
    """)

    conn.commit()
    return conn

def start_crawl_session(session_id: str, region: str = "VN", db_path: Optional[str] = None) -> None:
    init_trends_db(db_path)
    conn = get_trends_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
    INSERT OR REPLACE INTO crawl_sessions (
        session_id, started_at, region, pages_crawled, total_records, status, notes
    ) VALUES (?, CURRENT_TIMESTAMP, ?, 0, 0, 'IN_PROGRESS', '')
    """, (session_id, region))
    conn.commit()
    conn.close()

def save_category_snapshot(
    session_id: str,
    region: str,
    page_number: int,
    item_data: Dict[str, Any],
    db_path: Optional[str] = None
) -> int:
    conn = get_trends_db_connection(db_path)
    cursor = conn.cursor()

    raw_json_str = item_data.get("raw_json")
    if not isinstance(raw_json_str, str):
        raw_json_str = json.dumps(item_data, ensure_ascii=False)

    cursor.execute("""
    INSERT INTO category_trend_snapshots (
        session_id, region, page_number, rank_position,
        category_name, category_path, category_id,
        trend_direction, trend_change_text, trend_change_value,
        heat_index, impressions, likes, shares, comments, raw_json
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        session_id,
        region,
        page_number,
        item_data.get("rank_position", 0),
        item_data.get("category_name", ""),
        item_data.get("category_path", ""),
        item_data.get("category_id", ""),
        item_data.get("trend_direction", "STABLE"),
        item_data.get("trend_change_text", ""),
        float(item_data.get("trend_change_value", 0.0) or 0.0),
        float(item_data.get("heat_index", 0.0) or 0.0),
        int(item_data.get("impressions", 0) or 0),
        int(item_data.get("likes", 0) or 0),
        int(item_data.get("shares", 0) or 0),
        int(item_data.get("comments", 0) or 0),
        raw_json_str
    ))
    record_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return record_id

def update_analytics_for_session(session_id: str, region: str = "VN", db_path: Optional[str] = None) -> None:
    conn = get_trends_db_connection(db_path)
    cursor = conn.cursor()

    # Fetch all records from current session
    cursor.execute("""
    SELECT rank_position, category_name, trend_direction, trend_change_value,
           heat_index, impressions, likes, shares, comments
    FROM category_trend_snapshots
    WHERE session_id = ? AND region = ?
    ORDER BY rank_position ASC
    """, (session_id, region))

    rows = cursor.fetchall()
    for row in rows:
        cat_name = row["category_name"]
        curr_rank = row["rank_position"]
        curr_heat = row["heat_index"]
        curr_trend = row["trend_direction"]
        curr_change_val = row["trend_change_value"]

        # Check existing analytics
        cursor.execute("""
        SELECT latest_rank, latest_heat_index, consecutive_appearances
        FROM category_trend_analytics
        WHERE category_name = ? AND region = ?
        """, (cat_name, region))
        existing = cursor.fetchone()

        if existing:
            prev_rank = existing["latest_rank"]
            prev_heat = existing["latest_heat_index"]
            consec = existing["consecutive_appearances"] + 1
            rank_delta = prev_rank - curr_rank  # positive means improved rank
            heat_delta = curr_heat - prev_heat

            growth_trend = "STABLE"
            if curr_trend == "UP" or rank_delta > 3 or (curr_change_val > 10.0 and curr_change_val != 0):
                growth_trend = "RAPID_GROWTH"
            elif curr_trend == "DOWN" or rank_delta < -3:
                growth_trend = "FALLING"
            elif curr_trend == "NEW":
                growth_trend = "NEW_ENTRY"

            cursor.execute("""
            UPDATE category_trend_analytics
            SET previous_rank = ?,
                latest_rank = ?,
                rank_delta = ?,
                latest_heat_index = ?,
                heat_delta = ?,
                latest_impressions = ?,
                latest_likes = ?,
                latest_shares = ?,
                latest_comments = ?,
                growth_trend = ?,
                consecutive_appearances = ?,
                last_crawled_at = CURRENT_TIMESTAMP
            WHERE category_name = ? AND region = ?
            """, (
                prev_rank, curr_rank, rank_delta, curr_heat, heat_delta,
                row["impressions"], row["likes"], row["shares"], row["comments"],
                growth_trend, consec, cat_name, region
            ))
        else:
            growth_trend = "NEW_ENTRY" if curr_trend == "NEW" else ("RAPID_GROWTH" if curr_trend == "UP" else "STABLE")
            cursor.execute("""
            INSERT INTO category_trend_analytics (
                category_name, region, latest_rank, previous_rank, rank_delta,
                latest_heat_index, heat_delta, latest_impressions, latest_likes,
                latest_shares, latest_comments, growth_trend, consecutive_appearances,
                first_seen_at, last_crawled_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """, (
                cat_name, region, curr_rank, curr_rank, 0,
                curr_heat, 0.0, row["impressions"], row["likes"],
                row["shares"], row["comments"], growth_trend, 1
            ))

    conn.commit()
    conn.close()

def finish_crawl_session(
    session_id: str,
    pages_count: int,
    total_records: int,
    status: str = "SUCCESS",
    notes: str = "",
    db_path: Optional[str] = None
) -> None:
    conn = get_trends_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE crawl_sessions
    SET ended_at = CURRENT_TIMESTAMP,
        pages_crawled = ?,
        total_records = ?,
        status = ?,
        notes = ?
    WHERE session_id = ?
    """, (pages_count, total_records, status, notes, session_id))
    conn.commit()
    conn.close()

def get_top_rising_categories(region: str = "VN", limit: int = 10, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    init_trends_db(db_path)
    conn = get_trends_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
    SELECT category_name, region, latest_rank, previous_rank, rank_delta,
           latest_heat_index, heat_delta, latest_impressions, latest_likes,
           latest_shares, latest_comments, growth_trend, consecutive_appearances,
           last_crawled_at
    FROM category_trend_analytics
    WHERE region = ?
    ORDER BY 
        CASE 
            WHEN growth_trend = 'RAPID_GROWTH' THEN 1
            WHEN growth_trend = 'NEW_ENTRY' THEN 2
            ELSE 3
        END ASC,
        latest_heat_index DESC,
        latest_rank ASC
    LIMIT ?
    """, (region, limit))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

def query_all_category_trends(
    region: str = "VN",
    sort_by: str = "rank",
    limit: int = 100,
    db_path: Optional[str] = None
) -> List[Dict[str, Any]]:
    init_trends_db(db_path)
    conn = get_trends_db_connection(db_path)
    cursor = conn.cursor()

    order_clause = "latest_rank ASC"
    if sort_by == "growth":
        order_clause = "rank_delta DESC, latest_heat_index DESC"
    elif sort_by == "heat":
        order_clause = "latest_heat_index DESC"
    elif sort_by == "impressions":
        order_clause = "latest_impressions DESC"

    cursor.execute(f"""
    SELECT category_name, region, latest_rank, previous_rank, rank_delta,
           latest_heat_index, heat_delta, latest_impressions, latest_likes,
           latest_shares, latest_comments, growth_trend, last_crawled_at
    FROM category_trend_analytics
    WHERE region = ?
    ORDER BY {order_clause}
    LIMIT ?
    """, (region, limit))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

def export_trends_to_sql_dump(output_file: str, db_path: Optional[str] = None) -> str:
    conn = get_trends_db_connection(db_path)
    with open(output_file, "w", encoding="utf-8") as f:
        for line in conn.iterdump():
            f.write(f"{line}\n")
    conn.close()
    return output_file
