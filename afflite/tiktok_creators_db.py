#!/usr/bin/env python3
"""
TikTok Affiliate Creator Intelligence SQLite Database Manager & Schema
Legacy/seed database: /Volumes/Agency/Products/data/quarantine_mock/databases/tiktok_creators.db
"""
import os
import json
import sqlite3
from typing import List, Dict, Optional, Any

DEFAULT_TIKTOK_CREATORS_DB_PATH = "/Volumes/Agency/Products/data/quarantine_mock/databases/tiktok_creators.db"


def get_creators_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    """
    Returns a configured sqlite3 connection with WAL mode and row_factory enabled.
    """
    target_path = db_path or DEFAULT_TIKTOK_CREATORS_DB_PATH
    os.makedirs(os.path.dirname(os.path.abspath(target_path)), exist_ok=True)
    conn = sqlite3.connect(target_path, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 30000;")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    return conn


def init_tiktok_creators_db(db_path: Optional[str] = None) -> None:
    """
    Initializes tables and indexes for TikTok Affiliate creators, rankings,
    detailed metrics, shoppable videos, and crawl sessions.
    """
    conn = get_creators_connection(db_path)
    cursor = conn.cursor()

    # 1. TikTok Creator Rankings Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tiktok_creator_rankings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT,
        rank_type TEXT DEFAULT 'best-selling', -- best-selling, creator-influential, fast-growing, top-grossing
        industry TEXT DEFAULT 'all',
        period TEXT DEFAULT 'day', -- day, week, month, 28d
        rank_date TEXT,
        rank_position INTEGER NOT NULL,
        creator_cid TEXT NOT NULL,
        creator_name TEXT,
        handle TEXT,
        avatar_url TEXT,
        followers INTEGER DEFAULT 0,
        sales_gmv_vnd REAL DEFAULT 0.0,
        growth_rate REAL DEFAULT 0.0,
        top_category TEXT,
        main_categories TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        raw_json TEXT
    );
    """)

    # 2. TikTok Creators Profile Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tiktok_creators (
        cid TEXT PRIMARY KEY,
        creator_id TEXT,
        handle TEXT NOT NULL,
        nickname TEXT,
        avatar_url TEXT,
        region TEXT DEFAULT 'VN',
        bio TEXT,
        verified_status INTEGER DEFAULT 0,
        main_categories TEXT,
        followers INTEGER DEFAULT 0,
        following_count INTEGER DEFAULT 0,
        likes_count INTEGER DEFAULT 0,
        video_count INTEGER DEFAULT 0,
        live_count INTEGER DEFAULT 0,
        mcn_name TEXT,
        contact_info TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 3. TikTok Creator Deep Metrics Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tiktok_creator_metrics (
        cid TEXT PRIMARY KEY,
        sales_tier TEXT DEFAULT 'Bronze', -- Diamond, Gold, Silver, Bronze
        avg_gmv_per_live REAL DEFAULT 0.0,
        avg_gmv_per_video REAL DEFAULT 0.0,
        total_gmv_28d REAL DEFAULT 0.0,
        total_units_sold_28d INTEGER DEFAULT 0,
        engagement_rate REAL DEFAULT 0.0,
        audience_gender_ratio TEXT, -- JSON: {"female": 78.0, "male": 22.0}
        audience_top_age TEXT DEFAULT '18-24',
        audience_top_cities TEXT, -- JSON array
        collaboration_index REAL DEFAULT 0.0,
        health_score REAL DEFAULT 0.0,
        price_range_min REAL DEFAULT 0.0,
        price_range_max REAL DEFAULT 0.0,
        commission_rate_avg REAL DEFAULT 0.0,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (cid) REFERENCES tiktok_creators(cid) ON DELETE CASCADE
    );
    """)

    # 4. TikTok Creator Shoppable Videos Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tiktok_creator_videos (
        video_id TEXT PRIMARY KEY,
        cid TEXT NOT NULL,
        video_url TEXT,
        title TEXT,
        cover_url TEXT,
        local_thumbnail_path TEXT,
        duration_seconds INTEGER DEFAULT 0,
        published_at TEXT,
        play_count INTEGER DEFAULT 0,
        like_count INTEGER DEFAULT 0,
        comment_count INTEGER DEFAULT 0,
        share_count INTEGER DEFAULT 0,
        estimated_sales_vnd REAL DEFAULT 0.0,
        estimated_units_sold INTEGER DEFAULT 0,
        linked_product_id TEXT,
        linked_product_name TEXT,
        linked_product_price REAL DEFAULT 0.0,
        ai_hook_pattern TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (cid) REFERENCES tiktok_creators(cid) ON DELETE CASCADE
    );
    """)

    # 5. TikTok Creator Sessions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tiktok_creator_sessions (
        session_id TEXT PRIMARY KEY,
        action_type TEXT NOT NULL, -- RANKINGS_CRAWL, CREATOR_SEARCH, CREATOR_DETAIL, CREATOR_VIDEOS
        filters TEXT,
        items_count INTEGER DEFAULT 0,
        status TEXT DEFAULT 'COMPLETED',
        started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        ended_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_rankings_lookup ON tiktok_creator_rankings (rank_type, industry, period, rank_date);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_rankings_cid ON tiktok_creator_rankings (creator_cid);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_creators_handle ON tiktok_creators (handle);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_creators_followers ON tiktok_creators (followers);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_creator_videos_cid ON tiktok_creator_videos (cid);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_creator_videos_plays ON tiktok_creator_videos (play_count);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_creator_videos_sales ON tiktok_creator_videos (estimated_sales_vnd);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_creator_sessions_action ON tiktok_creator_sessions (action_type, status);")

    conn.commit()
    conn.close()


def save_creator_rankings(rankings: List[Dict[str, Any]], session_id: str, db_path: Optional[str] = None) -> int:
    """
    Saves a batch of creator rankings into the database.
    """
    if not rankings:
        return 0

    init_tiktok_creators_db(db_path)
    conn = get_creators_connection(db_path)
    cursor = conn.cursor()

    count = 0
    for r in rankings:
        main_categories = r.get("main_categories")
        if isinstance(main_categories, (list, dict)):
            main_categories = json.dumps(main_categories, ensure_ascii=False)

        raw_json = r.get("raw_json")
        if isinstance(raw_json, (list, dict)):
            raw_json = json.dumps(raw_json, ensure_ascii=False)
        elif raw_json is None:
            raw_json = json.dumps(r, ensure_ascii=False)

        cursor.execute("""
        INSERT INTO tiktok_creator_rankings (
            session_id, rank_type, industry, period, rank_date,
            rank_position, creator_cid, creator_name, handle, avatar_url,
            followers, sales_gmv_vnd, growth_rate, top_category, main_categories, raw_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session_id,
            r.get("rank_type", "best-selling"),
            r.get("industry", "all"),
            r.get("period", "day"),
            r.get("rank_date"),
            r.get("rank_position", 0),
            r.get("creator_cid") or r.get("cid") or "",
            r.get("creator_name") or r.get("nickname") or "",
            r.get("handle") or "",
            r.get("avatar_url") or "",
            r.get("followers", 0),
            float(r.get("sales_gmv_vnd", 0.0) or 0.0),
            float(r.get("growth_rate", 0.0) or 0.0),
            r.get("top_category") or "",
            main_categories,
            raw_json,
        ))
        count += 1

    conn.commit()
    conn.close()
    return count


def query_creator_rankings(
    rank_type: str = "best-selling",
    industry: str = "all",
    period: str = "day",
    limit: int = 10,
    db_path: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Queries and returns list of rankings matching filters.
    """
    init_tiktok_creators_db(db_path)
    conn = get_creators_connection(db_path)
    cursor = conn.cursor()

    conditions = []
    params = []

    if rank_type and rank_type.lower() != "all":
        conditions.append("rank_type = ?")
        params.append(rank_type)

    if industry and industry.lower() != "all":
        conditions.append("industry = ?")
        params.append(industry)

    if period and period.lower() != "all":
        conditions.append("period = ?")
        params.append(period)

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    query = f"""
    SELECT * FROM tiktok_creator_rankings
    {where_clause}
    ORDER BY rank_position ASC, sales_gmv_vnd DESC
    LIMIT ?
    """
    params.append(limit)

    cursor.execute(query, tuple(params))
    rows = cursor.fetchall()
    results = []
    for row in rows:
        item = dict(row)
        if item.get("main_categories"):
            try:
                item["main_categories"] = json.loads(item["main_categories"])
            except Exception:
                pass
        results.append(item)

    conn.close()
    return results


def save_creator_profile(
    creator_data: Dict[str, Any],
    metrics_data: Optional[Dict[str, Any]] = None,
    db_path: Optional[str] = None,
) -> None:
    """
    Inserts or updates creator profile and metrics.
    """
    init_tiktok_creators_db(db_path)
    conn = get_creators_connection(db_path)
    cursor = conn.cursor()

    cid = creator_data.get("cid") or creator_data.get("creator_cid") or ""
    if not cid:
        conn.close()
        return

    main_categories = creator_data.get("main_categories")
    if isinstance(main_categories, (list, dict)):
        main_categories = json.dumps(main_categories, ensure_ascii=False)

    contact_info = creator_data.get("contact_info")
    if isinstance(contact_info, (list, dict)):
        contact_info = json.dumps(contact_info, ensure_ascii=False)

    cursor.execute("""
    INSERT INTO tiktok_creators (
        cid, creator_id, handle, nickname, avatar_url, region, bio,
        verified_status, main_categories, followers, following_count,
        likes_count, video_count, live_count, mcn_name, contact_info, updated_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
    ON CONFLICT(cid) DO UPDATE SET
        creator_id = excluded.creator_id,
        handle = excluded.handle,
        nickname = excluded.nickname,
        avatar_url = excluded.avatar_url,
        region = excluded.region,
        bio = excluded.bio,
        verified_status = excluded.verified_status,
        main_categories = excluded.main_categories,
        followers = excluded.followers,
        following_count = excluded.following_count,
        likes_count = excluded.likes_count,
        video_count = excluded.video_count,
        live_count = excluded.live_count,
        mcn_name = excluded.mcn_name,
        contact_info = excluded.contact_info,
        updated_at = CURRENT_TIMESTAMP;
    """, (
        cid,
        creator_data.get("creator_id") or "",
        creator_data.get("handle") or "",
        creator_data.get("nickname") or creator_data.get("name") or "",
        creator_data.get("avatar_url") or "",
        creator_data.get("region", "VN"),
        creator_data.get("bio") or "",
        int(creator_data.get("verified_status", 0) or 0),
        main_categories,
        int(creator_data.get("followers", 0) or 0),
        int(creator_data.get("following_count", 0) or 0),
        int(creator_data.get("likes_count", 0) or 0),
        int(creator_data.get("video_count", 0) or 0),
        int(creator_data.get("live_count", 0) or 0),
        creator_data.get("mcn_name") or "",
        contact_info,
    ))

    if metrics_data:
        m_cid = metrics_data.get("cid") or cid
        gender_ratio = metrics_data.get("audience_gender_ratio")
        if isinstance(gender_ratio, (dict, list)):
            gender_ratio = json.dumps(gender_ratio, ensure_ascii=False)

        top_cities = metrics_data.get("audience_top_cities")
        if isinstance(top_cities, (dict, list)):
            top_cities = json.dumps(top_cities, ensure_ascii=False)

        cursor.execute("""
        INSERT INTO tiktok_creator_metrics (
            cid, sales_tier, avg_gmv_per_live, avg_gmv_per_video,
            total_gmv_28d, total_units_sold_28d, engagement_rate,
            audience_gender_ratio, audience_top_age, audience_top_cities,
            collaboration_index, health_score, price_range_min,
            price_range_max, commission_rate_avg, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(cid) DO UPDATE SET
            sales_tier = excluded.sales_tier,
            avg_gmv_per_live = excluded.avg_gmv_per_live,
            avg_gmv_per_video = excluded.avg_gmv_per_video,
            total_gmv_28d = excluded.total_gmv_28d,
            total_units_sold_28d = excluded.total_units_sold_28d,
            engagement_rate = excluded.engagement_rate,
            audience_gender_ratio = excluded.audience_gender_ratio,
            audience_top_age = excluded.audience_top_age,
            audience_top_cities = excluded.audience_top_cities,
            collaboration_index = excluded.collaboration_index,
            health_score = excluded.health_score,
            price_range_min = excluded.price_range_min,
            price_range_max = excluded.price_range_max,
            commission_rate_avg = excluded.commission_rate_avg,
            updated_at = CURRENT_TIMESTAMP;
        """, (
            m_cid,
            metrics_data.get("sales_tier", "Bronze"),
            float(metrics_data.get("avg_gmv_per_live", 0.0) or 0.0),
            float(metrics_data.get("avg_gmv_per_video", 0.0) or 0.0),
            float(metrics_data.get("total_gmv_28d", 0.0) or 0.0),
            int(metrics_data.get("total_units_sold_28d", 0) or 0),
            float(metrics_data.get("engagement_rate", 0.0) or 0.0),
            gender_ratio,
            metrics_data.get("audience_top_age", "18-24"),
            top_cities,
            float(metrics_data.get("collaboration_index", 0.0) or 0.0),
            float(metrics_data.get("health_score", 0.0) or 0.0),
            float(metrics_data.get("price_range_min", 0.0) or 0.0),
            float(metrics_data.get("price_range_max", 0.0) or 0.0),
            float(metrics_data.get("commission_rate_avg", 0.0) or 0.0),
        ))

    conn.commit()
    conn.close()


def get_creator_profile(cid: str, db_path: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """
    Retrieves creator profile combined with metrics.
    """
    init_tiktok_creators_db(db_path)
    conn = get_creators_connection(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tiktok_creators WHERE cid = ? OR handle = ?", (cid, cid))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return None

    profile = dict(row)
    if profile.get("main_categories"):
        try:
            profile["main_categories"] = json.loads(profile["main_categories"])
        except Exception:
            pass

    if profile.get("contact_info"):
        try:
            profile["contact_info"] = json.loads(profile["contact_info"])
        except Exception:
            pass

    # Fetch metrics
    actual_cid = profile.get("cid") or cid
    cursor.execute("SELECT * FROM tiktok_creator_metrics WHERE cid = ?", (actual_cid,))
    metrics_row = cursor.fetchone()
    if metrics_row:
        metrics = dict(metrics_row)
        if metrics.get("audience_gender_ratio"):
            try:
                metrics["audience_gender_ratio"] = json.loads(metrics["audience_gender_ratio"])
            except Exception:
                pass
        if metrics.get("audience_top_cities"):
            try:
                metrics["audience_top_cities"] = json.loads(metrics["audience_top_cities"])
            except Exception:
                pass
        profile["metrics"] = metrics
    else:
        profile["metrics"] = None

    conn.close()
    return profile


def save_creator_videos(videos: List[Dict[str, Any]], db_path: Optional[str] = None) -> int:
    """
    Inserts or updates creator videos.
    """
    if not videos:
        return 0

    init_tiktok_creators_db(db_path)
    conn = get_creators_connection(db_path)
    cursor = conn.cursor()

    count = 0
    for v in videos:
        vid = v.get("video_id") or ""
        cid = v.get("cid") or v.get("creator_cid") or ""
        if not vid or not cid:
            continue

        cursor.execute("""
        INSERT INTO tiktok_creator_videos (
            video_id, cid, video_url, title, cover_url, local_thumbnail_path,
            duration_seconds, published_at, play_count, like_count, comment_count,
            share_count, estimated_sales_vnd, estimated_units_sold, linked_product_id,
            linked_product_name, linked_product_price, ai_hook_pattern, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(video_id) DO UPDATE SET
            cid = excluded.cid,
            video_url = excluded.video_url,
            title = excluded.title,
            cover_url = excluded.cover_url,
            local_thumbnail_path = excluded.local_thumbnail_path,
            duration_seconds = excluded.duration_seconds,
            published_at = excluded.published_at,
            play_count = excluded.play_count,
            like_count = excluded.like_count,
            comment_count = excluded.comment_count,
            share_count = excluded.share_count,
            estimated_sales_vnd = excluded.estimated_sales_vnd,
            estimated_units_sold = excluded.estimated_units_sold,
            linked_product_id = excluded.linked_product_id,
            linked_product_name = excluded.linked_product_name,
            linked_product_price = excluded.linked_product_price,
            ai_hook_pattern = excluded.ai_hook_pattern,
            updated_at = CURRENT_TIMESTAMP;
        """, (
            vid,
            cid,
            v.get("video_url") or "",
            v.get("title") or "",
            v.get("cover_url") or "",
            v.get("local_thumbnail_path") or "",
            int(v.get("duration_seconds", 0) or 0),
            v.get("published_at") or "",
            int(v.get("play_count", 0) or 0),
            int(v.get("like_count", 0) or 0),
            int(v.get("comment_count", 0) or 0),
            int(v.get("share_count", 0) or 0),
            float(v.get("estimated_sales_vnd", 0.0) or 0.0),
            int(v.get("estimated_units_sold", 0) or 0),
            v.get("linked_product_id") or "",
            v.get("linked_product_name") or "",
            float(v.get("linked_product_price", 0.0) or 0.0),
            v.get("ai_hook_pattern") or "",
        ))
        count += 1

    conn.commit()
    conn.close()
    return count


def query_creator_videos(
    cid: str,
    limit: int = 10,
    db_path: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Queries creator videos ordered by play_count DESC, estimated_sales_vnd DESC.
    """
    init_tiktok_creators_db(db_path)
    conn = get_creators_connection(db_path)
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM tiktok_creator_videos
    WHERE cid = ?
    ORDER BY play_count DESC, estimated_sales_vnd DESC
    LIMIT ?
    """, (cid, limit))

    rows = cursor.fetchall()
    results = [dict(row) for row in rows]
    conn.close()
    return results


def record_creator_session(
    session_id: str,
    action_type: str,
    filters: Any,
    items_count: int,
    status: str = "COMPLETED",
    db_path: Optional[str] = None,
) -> None:
    """
    Records a crawler or extraction session entry.
    """
    init_tiktok_creators_db(db_path)
    conn = get_creators_connection(db_path)
    cursor = conn.cursor()

    filters_str = json.dumps(filters, ensure_ascii=False) if isinstance(filters, (dict, list)) else str(filters or "")

    cursor.execute("""
    INSERT INTO tiktok_creator_sessions (
        session_id, action_type, filters, items_count, status, ended_at
    ) VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
    ON CONFLICT(session_id) DO UPDATE SET
        action_type = excluded.action_type,
        filters = excluded.filters,
        items_count = excluded.items_count,
        status = excluded.status,
        ended_at = CURRENT_TIMESTAMP;
    """, (
        session_id,
        action_type,
        filters_str,
        items_count,
        status,
    ))

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_tiktok_creators_db()
    print(f"✅ TikTok Creators database initialized at {DEFAULT_TIKTOK_CREATORS_DB_PATH}")
