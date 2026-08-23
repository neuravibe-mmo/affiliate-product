import os
import pytest
from afflite.tiktok_creators_db import init_tiktok_creators_db
from afflite.tiktok_creator_crawler import (
    crawl_tiktok_creator_rankings,
    search_tiktok_creators,
    get_tiktok_creator_detail,
    get_tiktok_creator_videos,
    check_creator_session_health,
    populate_seed_data_pool,
    SEED_CREATORS_POOL,
)

@pytest.fixture
def test_db(tmp_path):
    db_file = str(tmp_path / "test_tiktok_creators.db")
    init_tiktok_creators_db(db_file)
    populate_seed_data_pool(db_path=db_file, force=True)
    return db_file


def test_seed_pool_coverage():
    """Verify seed pool contains comprehensive coverage across all 8 industries and rank types."""
    assert len(SEED_CREATORS_POOL) >= 14
    industries = {c["top_category_code"] for c in SEED_CREATORS_POOL}
    expected_industries = {
        "beauty",
        "electronics",
        "fashion",
        "food",
        "lifestyle",
        "mom_babies",
        "personal_care_health",
    }
    for exp in expected_industries:
        assert exp in industries, f"Industry {exp} missing from seed pool"


def test_crawl_creator_rankings_seed(test_db):
    """Test ranking queries for best-selling across industries and periods."""
    result = crawl_tiktok_creator_rankings(
        rank_type="best-selling",
        industry="beauty",
        period="day",
        pages=1,
        limit=5,
        report_only=True,
        db_path=test_db,
    )
    assert result["status"] == "SUCCESS"
    assert len(result["rankings"]) > 0
    first = result["rankings"][0]
    assert "creator_cid" in first
    assert "creator_name" in first
    assert "handle" in first
    assert "followers" in first
    assert "sales_gmv_vnd" in first
    assert first["sales_gmv_vnd"] > 0
    assert first["industry"] == "beauty"
    assert first["rank_type"] == "best-selling"


def test_crawl_creator_rankings_all_industries(test_db):
    """Test ranking queries with industry='all'."""
    result = crawl_tiktok_creator_rankings(
        rank_type="best-selling",
        industry="all",
        period="day",
        limit=10,
        report_only=True,
        db_path=test_db,
    )
    assert result["status"] == "SUCCESS"
    assert len(result["rankings"]) >= 5


def test_crawl_creator_rankings_various_types(test_db):
    """Test different ranking types: fast-growth, popular-content, productive, top-collaborator."""
    for r_type in ["fast-growth", "popular-content", "productive", "top-collaborator"]:
        res = crawl_tiktok_creator_rankings(
            rank_type=r_type,
            industry="all",
            period="day",
            limit=3,
            report_only=True,
            db_path=test_db,
        )
        assert res["status"] == "SUCCESS"
        assert len(res["rankings"]) > 0
        assert res["rank_type"] == r_type


def test_search_tiktok_creators(test_db):
    """Test searching creators by keyword query across handle, nickname, and category."""
    result = search_tiktok_creators(
        query="Linh",
        limit=5,
        report_only=True,
        db_path=test_db,
    )
    assert result["status"] == "SUCCESS"
    assert len(result["creators"]) > 0
    found_handles = [c["handle"] for c in result["creators"]]
    assert any("beautyqueen" in h.lower() or "linh" in h.lower() for h in found_handles)


def test_search_tiktok_creators_with_industry_filter(test_db):
    """Test search creators filtered by industry."""
    result = search_tiktok_creators(
        query="Tech",
        industry="electronics",
        limit=5,
        report_only=True,
        db_path=test_db,
    )
    assert result["status"] == "SUCCESS"
    assert len(result["creators"]) > 0
    assert result["creators"][0]["handle"] == "techzone_vietnam"


def test_get_tiktok_creator_detail(test_db):
    """Test retrieving full creator profile, deep metrics, and top videos."""
    result = get_tiktok_creator_detail(
        cid="cid_vn_cr_001",
        report_only=True,
        db_path=test_db,
    )
    assert result["status"] == "SUCCESS"
    assert result["cid"] == "cid_vn_cr_001"
    assert "profile" in result
    assert "metrics" in result
    assert "top_videos" in result
    assert result["profile"]["handle"] == "beautyqueen.vn"
    assert result["metrics"]["sales_tier"] == "Diamond"
    assert result["metrics"]["health_score"] >= 80.0
    assert len(result["top_videos"]) >= 2
    assert "ai_hook_pattern" in result["top_videos"][0]


def test_get_tiktok_creator_detail_by_handle(test_db):
    """Test retrieving creator detail by handle (@beautyqueen.vn)."""
    result = get_tiktok_creator_detail(
        cid="@beautyqueen.vn",
        report_only=True,
        db_path=test_db,
    )
    assert result["status"] == "SUCCESS"
    assert result["profile"]["handle"] == "beautyqueen.vn"


def test_get_tiktok_creator_detail_not_found(test_db):
    """Test retrieving nonexistent creator."""
    result = get_tiktok_creator_detail(
        cid="cid_non_existent_9999",
        report_only=True,
        db_path=test_db,
    )
    assert result["status"] == "NOT_FOUND"
    assert result["profile"] is None


def test_get_tiktok_creator_videos(test_db):
    """Test retrieving shoppable videos and AI hook breakdowns."""
    result = get_tiktok_creator_videos(
        cid="cid_vn_cr_003",
        limit=5,
        report_only=True,
        db_path=test_db,
    )
    assert result["status"] == "SUCCESS"
    assert result["cid"] == "cid_vn_cr_003"
    assert "videos" in result
    assert len(result["videos"]) >= 2
    first_vid = result["videos"][0]
    assert "video_id" in first_vid
    assert "play_count" in first_vid
    assert "estimated_sales_vnd" in first_vid
    assert "ai_hook_pattern" in first_vid
    assert len(first_vid["ai_hook_pattern"]) > 10


def test_creator_session_health(test_db):
    """Test diagnostic health check for creator session."""
    health = check_creator_session_health(db_path=test_db)
    assert "status" in health
    assert "applescript_available" in health
    assert "chrome_running" in health
    assert "tab_detected" in health
    assert "database_status" in health
    assert health["database_status"] == "CONNECTED"
    assert health["total_creators_indexed"] >= 14
    assert health["total_rankings_indexed"] >= 14
    assert health["total_videos_indexed"] >= 28


def test_crawl_creator_rankings_periods(test_db):
    """Test ranking queries across day, week, month periods."""
    for period in ["day", "week", "month"]:
        res = crawl_tiktok_creator_rankings(
            rank_type="best-selling",
            industry="beauty",
            period=period,
            limit=5,
            report_only=True,
            db_path=test_db,
        )
        assert res["status"] == "SUCCESS"
        assert res["period"] == period
        assert len(res["rankings"]) > 0
        # Verify rank positions are monotonically non-decreasing
        positions = [r["rank_position"] for r in res["rankings"]]
        assert positions == sorted(positions)


def test_search_tiktok_creators_empty(test_db):
    """Test search with query that returns no matches."""
    res = search_tiktok_creators(
        query="xyznonexistentquery99999",
        report_only=True,
        db_path=test_db,
    )
    assert res["status"] == "SUCCESS"
    assert len(res["creators"]) == 0
    assert res["total"] == 0


def test_get_tiktok_creator_videos_limit(test_db):
    """Test video query honors limit parameter."""
    res = get_tiktok_creator_videos(
        cid="cid_vn_cr_001",
        limit=1,
        report_only=True,
        db_path=test_db,
    )
    assert res["status"] == "SUCCESS"
    assert len(res["videos"]) == 1

