# TikTok Affiliate Creator Intelligence Engine Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Upgrade `affiliate-marketplace-connector` with direct TikTok Affiliate Creator Research capabilities (Rankings, Search, Deep Profiles, Shoppable Videos & AI Hook Extraction) using a Zero-Playwright Active Chrome Profile architecture and dedicated SQLite WAL storage.

**Architecture:** Active Google Chrome profile tab discovery via AppleScript (`osascript`) with human-like reading delays, in-tab JS & DOM extraction, offline-resilient seed fallback pool, and dedicated `data/tiktok_creators.db` SQLite storage integrated into the unified `bin/afflite` CLI and `affiliate-marketplace` MCP server.

**Tech Stack:** Python 3.9+, SQLite3 (WAL mode), AppleScript (`osascript`), JSON-RPC 2.0 (MCP Stdio), Pytest.

## Global Constraints

- Zero external Playwright binaries or dependencies required.
- Maintain backward compatibility for MCP tools (`tikaff_status`, `tikaff_doctor`, `tikaff_rankings_list`, `tikaff_creator_search`, `tikaff_creator_get`, `tikaff_creator_videos`, `tikaff_rankings_export`).
- Strictly read-only operations with no account mutations.
- Database must run in WAL mode with indexed queries in `data/tiktok_creators.db`.
- Seed data fallback pool must guarantee `--report-only` works offline without active Chrome tabs.

---

### Task 1: TikTok Creator Database Manager & Schema (`afflite/tiktok_creators_db.py`)

**Files:**
- Create: `afflite/tiktok_creators_db.py`
- Test: `tests/test_tiktok_creators_db.py`

**Interfaces:**
- Produces:
  - `init_tiktok_creators_db(db_path: str = None) -> None`
  - `get_creators_connection(db_path: str = None) -> sqlite3.Connection`
  - `save_creator_rankings(rankings: list[dict], session_id: str, db_path: str = None) -> int`
  - `query_creator_rankings(rank_type: str = "best-selling", industry: str = "all", period: str = "day", limit: int = 10, db_path: str = None) -> list[dict]`
  - `save_creator_profile(creator_data: dict, metrics_data: dict = None, db_path: str = None) -> None`
  - `get_creator_profile(cid: str, db_path: str = None) -> dict | None`
  - `save_creator_videos(videos: list[dict], db_path: str = None) -> int`
  - `query_creator_videos(cid: str, limit: int = 10, db_path: str = None) -> list[dict]`
  - `record_creator_session(session_id: str, action_type: str, filters: dict, items_count: int, status: str, db_path: str = None) -> None`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_tiktok_creators_db.py
import os
import pytest
from afflite.tiktok_creators_db import (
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

def test_init_and_rankings_storage(test_db):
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
            "followers": 350000,
            "sales_gmv_vnd": 450000000.0,
            "growth_rate": 18.5,
            "top_category": "Chăm sóc da mặt",
        }
    ]
    saved = save_creator_rankings(sample_rankings, session_id="sess_123", db_path=test_db)
    assert saved == 1

    results = query_creator_rankings(rank_type="best-selling", industry="beauty", period="day", limit=10, db_path=test_db)
    assert len(results) == 1
    assert results[0]["creator_cid"] == "cid_test_001"
    assert results[0]["sales_gmv_vnd"] == 450000000.0

def test_creator_profile_and_videos(test_db):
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
    }
    metrics = {
        "cid": "cid_test_001",
        "sales_tier": "Diamond",
        "avg_gmv_per_live": 120000000.0,
        "avg_gmv_per_video": 35000000.0,
        "engagement_rate": 7.8,
        "audience_gender_ratio": {"female": 78.0, "male": 22.0},
        "audience_top_age": "18-24",
        "collaboration_index": 92.5,
        "health_score": 95.0,
    }
    save_creator_profile(profile, metrics, db_path=test_db)
    retrieved = get_creator_profile("cid_test_001", db_path=test_db)
    assert retrieved is not None
    assert retrieved["handle"] == "beautyqueenvn"
    assert retrieved["metrics"]["sales_tier"] == "Diamond"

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
        }
    ]
    save_creator_videos(videos, db_path=test_db)
    queried_videos = query_creator_videos("cid_test_001", limit=5, db_path=test_db)
    assert len(queried_videos) == 1
    assert queried_videos[0]["play_count"] == 850000
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_tiktok_creators_db.py -v`  
Expected: FAIL with `ModuleNotFoundError: No module named 'afflite.tiktok_creators_db'`

- [ ] **Step 3: Implement minimal `afflite/tiktok_creators_db.py`**

Implement database connection management, WAL mode pragma, schema initialization with 5 tables and indexes, and CRUD helper functions.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_tiktok_creators_db.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add afflite/tiktok_creators_db.py tests/test_tiktok_creators_db.py
git commit -m "feat(tiktok-creator): implement SQLite database manager and schema"
```

---

### Task 2: In-Tab Extraction Engine & Seed Data Pool (`afflite/tiktok_creator_crawler.py`)

**Files:**
- Create: `afflite/tiktok_creator_crawler.py`
- Test: `tests/test_tiktok_creator_crawler.py`

**Interfaces:**
- Consumes: `afflite.tiktok_creators_db`, `afflite.human_browser`
- Produces:
  - `crawl_tiktok_creator_rankings(rank_type: str = "best-selling", industry: str = "all", period: str = "day", pages: int = 1, limit: int = 10, report_only: bool = False) -> dict`
  - `search_tiktok_creators(query: str, industry: str = "all", limit: int = 10, report_only: bool = False) -> dict`
  - `get_tiktok_creator_detail(cid: str, report_only: bool = False) -> dict`
  - `get_tiktok_creator_videos(cid: str, limit: int = 10, report_only: bool = False) -> dict`
  - `check_creator_session_health() -> dict`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_tiktok_creator_crawler.py
import pytest
from afflite.tiktok_creator_crawler import (
    crawl_tiktok_creator_rankings,
    search_tiktok_creators,
    get_tiktok_creator_detail,
    get_tiktok_creator_videos,
    check_creator_session_health,
)

def test_crawl_creator_rankings_seed():
    result = crawl_tiktok_creator_rankings(
        rank_type="best-selling",
        industry="all",
        period="day",
        pages=1,
        limit=5,
        report_only=True
    )
    assert result["status"] == "SUCCESS"
    assert len(result["rankings"]) > 0
    first = result["rankings"][0]
    assert "creator_name" in first
    assert "followers" in first
    assert "sales_gmv_vnd" in first

def test_search_tiktok_creators():
    result = search_tiktok_creators(query="review", limit=5, report_only=True)
    assert result["status"] == "SUCCESS"
    assert len(result["creators"]) > 0

def test_get_tiktok_creator_detail():
    # Test with valid seed CID
    result = get_tiktok_creator_detail(cid="cid_vn_cr_001", report_only=True)
    assert result["status"] == "SUCCESS"
    assert "profile" in result
    assert "metrics" in result
    assert result["profile"]["handle"] != ""

def test_get_tiktok_creator_videos():
    result = get_tiktok_creator_videos(cid="cid_vn_cr_001", limit=5, report_only=True)
    assert result["status"] == "SUCCESS"
    assert "videos" in result
    assert len(result["videos"]) > 0
    assert "ai_hook_pattern" in result["videos"][0]

def test_creator_session_health():
    health = check_creator_session_health()
    assert "applescript_available" in health
    assert "database_status" in health
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_tiktok_creator_crawler.py -v`  
Expected: FAIL with `ModuleNotFoundError: No module named 'afflite.tiktok_creator_crawler'`

- [ ] **Step 3: Implement `afflite/tiktok_creator_crawler.py`**

Implement the full extraction engine:
1. Realistic Seed Data Pool with top VN affiliate creators across 8 industries, metrics, and shoppable videos with hooks.
2. In-Tab Chrome detection & AppleScript JS evaluator.
3. Fallback logic: when Chrome is not open or `--report-only=True`, seed pool populates and queries `tiktok_creators.db`.
4. Normalization and AI Hook pattern extraction.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_tiktok_creator_crawler.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add afflite/tiktok_creator_crawler.py tests/test_tiktok_creator_crawler.py
git commit -m "feat(tiktok-creator): implement In-Tab extraction engine and seed pool"
```

---

### Task 3: VideoFactory Bridge & AI Hook Generator Integration (`afflite/video_prompts.py`)

**Files:**
- Modify: `afflite/video_prompts.py`
- Test: `tests/test_creator_video_prompts.py`

**Interfaces:**
- Consumes: `afflite.tiktok_creator_crawler`, `afflite.tiktok_creators_db`
- Produces:
  - `generate_creator_hook_video_storyboard(creator_cid: str, product_name: str = None) -> dict`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_creator_video_prompts.py
import pytest
from afflite.video_prompts import generate_creator_hook_video_storyboard

def test_generate_creator_hook_storyboard():
    storyboard = generate_creator_hook_video_storyboard(
        creator_cid="cid_vn_cr_001",
        product_name="Đế Tản Nhiệt Nhôm Laptop Mini"
    )
    assert "scenes" in storyboard
    assert len(storyboard["scenes"]) == 6
    assert "creator_hook" in storyboard
    assert "target_roas" in storyboard
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_creator_video_prompts.py -v`  
Expected: FAIL with `ImportError` or `AttributeError`

- [ ] **Step 3: Implement `generate_creator_hook_video_storyboard` in `afflite/video_prompts.py`**

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_creator_video_prompts.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add afflite/video_prompts.py tests/test_creator_video_prompts.py
git commit -m "feat(video-prompts): connect creator hook intelligence to VideoFactory storyboard"
```

---

### Task 4: Unified CLI Subcommands in `afflite/cli.py` & `bin/afflite`

**Files:**
- Modify: `afflite/cli.py`
- Test: `tests/test_creator_cli.py`

**Commands:**
- `bin/afflite creator-rankings [--type TYPE] [--industry IND] [--period PERIOD] [--pages N] [--limit N] [--report-only]`
- `bin/afflite creator-search <query> [--industry IND] [--limit N] [--report-only]`
- `bin/afflite creator-detail <cid>`
- `bin/afflite creator-videos <cid> [--limit N]`
- `bin/afflite creator-doctor`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_creator_cli.py
import subprocess
import json
import pytest

def test_cli_creator_rankings():
    cmd = ["python3", "-m", "afflite.cli", "creator-rankings", "--type", "best-selling", "--report-only", "--limit", "3"]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    assert proc.returncode == 0
    assert "BẢNG XẾP HẠNG CREATOR" in proc.stdout or "Creator" in proc.stdout

def test_cli_creator_search():
    cmd = ["python3", "-m", "afflite.cli", "creator-search", "review", "--report-only", "--limit", "3"]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    assert proc.returncode == 0
    assert "KẾT QUẢ TÌM KIẾM CREATOR" in proc.stdout or "Handle" in proc.stdout

def test_cli_creator_doctor():
    cmd = ["python3", "-m", "afflite.cli", "creator-doctor"]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    assert proc.returncode == 0
    assert "CHẨN ĐOÁN" in proc.stdout or "Status" in proc.stdout
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_creator_cli.py -v`  
Expected: FAIL (subcommand unrecognized)

- [ ] **Step 3: Implement CLI handlers in `afflite/cli.py`**

Add argument parsers and output formatters for all 5 subcommands with rich terminal formatting (emojis, metrics, tables, formatting numbers in VN currency).

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_creator_cli.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add afflite/cli.py tests/test_creator_cli.py
git commit -m "feat(cli): add creator-rankings, creator-search, creator-detail, creator-videos, creator-doctor"
```

---

### Task 5: MCP Server Tools in `afflite/mcp_server.py`

**Files:**
- Modify: `afflite/mcp_server.py`
- Test: `tests/test_creator_mcp.py`

**Tools Registered:**
- `tikaff_status`
- `tikaff_doctor`
- `tikaff_rankings_list`
- `tikaff_creator_search`
- `tikaff_creator_get`
- `tikaff_creator_videos`
- `tikaff_rankings_export`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_creator_mcp.py
import json
import pytest
from afflite.mcp_server import TOOLS, handle_tool_call

def test_tikaff_tools_registered():
    tool_names = {t["name"] for t in TOOLS}
    assert "tikaff_status" in tool_names
    assert "tikaff_doctor" in tool_names
    assert "tikaff_rankings_list" in tool_names
    assert "tikaff_creator_search" in tool_names
    assert "tikaff_creator_get" in tool_names
    assert "tikaff_creator_videos" in tool_names
    assert "tikaff_rankings_export" in tool_names

def test_tikaff_tool_execution():
    status_res = handle_tool_call("tikaff_status", {})
    assert "status" in status_res
    
    rankings_res = handle_tool_call("tikaff_rankings_list", {"ranking_type": "best-selling", "limit": 3})
    assert "rankings" in rankings_res
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_creator_mcp.py -v`  
Expected: FAIL with missing tools

- [ ] **Step 3: Implement MCP tool schemas and handlers in `afflite/mcp_server.py`**

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_creator_mcp.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add afflite/mcp_server.py tests/test_creator_mcp.py
git commit -m "feat(mcp): register tikaff creator tools into affiliate-marketplace MCP server"
```

---

### Task 6: Update Skills, Manifest (`plugin.json`) & Documentation

**Files:**
- Modify: `skills/tiktok-affiliate/SKILL.md`
- Modify: `skills/afflite-master/SKILL.md`
- Modify: `plugin.json`
- Modify: `README.md`
- Modify: `docs/05_DATABASE_SCHEMA_AND_API.md`

- [ ] **Step 1: Update `skills/tiktok-affiliate/SKILL.md`**
  - Document the Zero-Playwright Active Chrome Profile architecture.
  - Explain how `tikaff_*` tools execute seamlessly.
- [ ] **Step 2: Update `skills/afflite-master/SKILL.md` & `plugin.json`**
  - Update tools count and description in `plugin.json`.
- [ ] **Step 3: Update `README.md` & docs**
  - Add CLI examples for `afflite creator-rankings`, `creator-search`, etc.
- [ ] **Step 4: Run entire test suite**

Run: `pytest tests/ -v`  
Expected: ALL PASS

- [ ] **Step 5: Commit**

```bash
git add skills/ plugin.json README.md docs/
git commit -m "docs: update skills, manifest, and docs for TikTok Affiliate Creator Intelligence"
```
