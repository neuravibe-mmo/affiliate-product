import os
import json
import sqlite3
import pytest
from afflite.tiktok_creators_db import (
    DEFAULT_TIKTOK_CREATORS_DB_PATH,
    init_tiktok_creators_db,
    get_creators_connection,
    save_creator_rankings,
    query_creator_rankings,
    save_creator_profile,
    get_creator_profile,
    save_creator_videos,
    query_creator_videos,
    record_creator_session,
)

@pytest.fixture
def test_db(tmp_path):
    db_file = str(tmp_path / "test_tiktok_creators.db")
    init_tiktok_creators_db(db_file)
    return db_file

def test_init_and_connection_pragmas(test_db):
    conn = get_creators_connection(test_db)
    cursor = conn.cursor()
    
    # Check tables exist
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = {row[0] for row in cursor.fetchall()}
    expected_tables = {
        "tiktok_creator_rankings",
        "tiktok_creators",
        "tiktok_creator_metrics",
        "tiktok_creator_videos",
        "tiktok_creator_sessions",
    }
    assert expected_tables.issubset(tables)

    # Check WAL pragma
    cursor.execute("PRAGMA journal_mode;")
    mode = cursor.fetchone()[0]
    assert mode.lower() == "wal"

    conn.close()

def test_save_and_query_creator_rankings(test_db):
    sample_rankings = [
        {
            "rank_type": "best-selling",
            "period": "day",
            "rank_date": "2026-08-23",
            "industry": "beauty",
            "rank_position": 1,
            "creator_cid": "cid_test_001",
            "creator_name": "Beauty Queen VN",
            "handle": "beautyqueenvn",
            "avatar_url": "https://example.com/avatar1.jpg",
            "followers": 350000,
            "sales_gmv_vnd": 450000000.0,
            "growth_rate": 18.5,
            "top_category": "Chăm sóc da mặt",
            "main_categories": ["Làm đẹp", "Chăm sóc da"],
        },
        {
            "rank_type": "best-selling",
            "period": "day",
            "rank_date": "2026-08-23",
            "industry": "fashion",
            "rank_position": 2,
            "creator_cid": "cid_test_002",
            "creator_name": "Fashion Master",
            "handle": "fashionmaster",
            "avatar_url": "https://example.com/avatar2.jpg",
            "followers": 220000,
            "sales_gmv_vnd": 280000000.0,
            "growth_rate": 12.0,
            "top_category": "Thời trang nữ",
        }
    ]
    saved = save_creator_rankings(sample_rankings, session_id="sess_123", db_path=test_db)
    assert saved == 2

    # Query specific industry
    results_beauty = query_creator_rankings(
        rank_type="best-selling",
        industry="beauty",
        period="day",
        limit=10,
        db_path=test_db
    )
    assert len(results_beauty) == 1
    assert results_beauty[0]["creator_cid"] == "cid_test_001"
    assert results_beauty[0]["sales_gmv_vnd"] == 450000000.0
    assert results_beauty[0]["main_categories"] == ["Làm đẹp", "Chăm sóc da"]

    # Query all industries
    results_all = query_creator_rankings(
        rank_type="best-selling",
        industry="all",
        period="day",
        limit=10,
        db_path=test_db
    )
    assert len(results_all) == 2
    assert results_all[0]["rank_position"] == 1
    assert results_all[1]["rank_position"] == 2

    # Empty list handling
    assert save_creator_rankings([], session_id="sess_empty", db_path=test_db) == 0

def test_creator_profile_and_metrics_crud(test_db):
    profile = {
        "cid": "cid_test_001",
        "creator_id": "cr_1001",
        "handle": "beautyqueenvn",
        "nickname": "Beauty Queen VN",
        "avatar_url": "https://p16-va.tiktokcdn.com/avatar1.jpeg",
        "region": "VN",
        "bio": "Chuyên review mỹ phẩm chính hãng",
        "verified_status": 1,
        "main_categories": ["Làm đẹp", "Chăm sóc cá nhân"],
        "followers": 350000,
        "contact_info": {"zalo": "0988888888", "email": "contact@beautyqueen.vn"},
    }
    metrics = {
        "cid": "cid_test_001",
        "sales_tier": "Diamond",
        "avg_gmv_per_live": 120000000.0,
        "avg_gmv_per_video": 35000000.0,
        "engagement_rate": 7.8,
        "audience_gender_ratio": {"female": 78.0, "male": 22.0},
        "audience_top_age": "18-24",
        "audience_top_cities": ["Hà Nội", "Hồ Chí Minh"],
        "collaboration_index": 92.5,
        "health_score": 95.0,
    }
    
    # Save profile & metrics
    save_creator_profile(profile, metrics, db_path=test_db)
    
    # Retrieve profile by cid
    retrieved = get_creator_profile("cid_test_001", db_path=test_db)
    assert retrieved is not None
    assert retrieved["handle"] == "beautyqueenvn"
    assert retrieved["nickname"] == "Beauty Queen VN"
    assert isinstance(retrieved["main_categories"], list)
    assert "Làm đẹp" in retrieved["main_categories"]
    assert retrieved["contact_info"]["zalo"] == "0988888888"
    assert retrieved["metrics"] is not None
    assert retrieved["metrics"]["sales_tier"] == "Diamond"
    assert isinstance(retrieved["metrics"]["audience_gender_ratio"], dict)
    assert retrieved["metrics"]["audience_gender_ratio"]["female"] == 78.0
    assert retrieved["metrics"]["audience_top_cities"] == ["Hà Nội", "Hồ Chí Minh"]

    # Retrieve profile by handle
    by_handle = get_creator_profile("beautyqueenvn", db_path=test_db)
    assert by_handle is not None
    assert by_handle["cid"] == "cid_test_001"

    # Profile without metrics
    profile_no_metrics = {
        "cid": "cid_test_002",
        "handle": "simplecreator",
        "nickname": "Simple Creator",
    }
    save_creator_profile(profile_no_metrics, db_path=test_db)
    retrieved_simple = get_creator_profile("cid_test_002", db_path=test_db)
    assert retrieved_simple is not None
    assert retrieved_simple["metrics"] is None

    # Update profile & metrics
    profile["nickname"] = "Beauty Queen VN Official"
    metrics["health_score"] = 98.0
    save_creator_profile(profile, metrics, db_path=test_db)
    updated = get_creator_profile("cid_test_001", db_path=test_db)
    assert updated["nickname"] == "Beauty Queen VN Official"
    assert updated["metrics"]["health_score"] == 98.0

    # Non-existent profile
    not_found = get_creator_profile("cid_non_existent", db_path=test_db)
    assert not_found is None

def test_creator_videos_crud(test_db):
    # Setup creator first
    profile = {"cid": "cid_test_001", "handle": "beautyqueenvn", "nickname": "Beauty Queen"}
    save_creator_profile(profile, db_path=test_db)

    videos = [
        {
            "video_id": "vid_001",
            "cid": "cid_test_001",
            "video_url": "https://www.tiktok.com/@beautyqueenvn/video/7401111",
            "title": "Review serum B5 phục hồi da",
            "duration_seconds": 45,
            "play_count": 850000,
            "like_count": 52000,
            "comment_count": 1200,
            "share_count": 450,
            "estimated_sales_vnd": 68000000.0,
            "linked_product_name": "Serum Centella B5",
            "ai_hook_pattern": "Hook đòn bẩy kết quả trước/sau 7 ngày",
        },
        {
            "video_id": "vid_002",
            "cid": "cid_test_001",
            "video_url": "https://www.tiktok.com/@beautyqueenvn/video/7402222",
            "title": "Top 3 kem chống nắng kiềm dầu",
            "duration_seconds": 60,
            "play_count": 1200000,
            "like_count": 95000,
            "comment_count": 3100,
            "share_count": 890,
            "estimated_sales_vnd": 110000000.0,
            "linked_product_name": "Kem chống nắng kiềm dầu",
            "ai_hook_pattern": "Hook so sánh trực diện 3 sản phẩm",
        }
    ]
    saved_count = save_creator_videos(videos, db_path=test_db)
    assert saved_count == 2

    # Empty list handling
    assert save_creator_videos([], db_path=test_db) == 0

    # Query sorted by play count descending
    queried = query_creator_videos("cid_test_001", limit=5, db_path=test_db)
    assert len(queried) == 2
    assert queried[0]["video_id"] == "vid_002"
    assert queried[0]["play_count"] == 1200000
    assert queried[1]["video_id"] == "vid_001"

def test_record_creator_session(test_db):
    filters = {"industry": "beauty", "period": "day", "pages": 2}
    record_creator_session(
        session_id="sess_crawler_999",
        action_type="RANKINGS_CRAWL",
        filters=filters,
        items_count=20,
        status="COMPLETED",
        db_path=test_db
    )

    conn = get_creators_connection(test_db)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tiktok_creator_sessions WHERE session_id = ?", ("sess_crawler_999",))
    row = cursor.fetchone()
    assert row is not None
    assert row["action_type"] == "RANKINGS_CRAWL"
    assert row["items_count"] == 20
    assert row["status"] == "COMPLETED"
    saved_filters = json.loads(row["filters"])
    assert saved_filters["industry"] == "beauty"
    conn.close()
