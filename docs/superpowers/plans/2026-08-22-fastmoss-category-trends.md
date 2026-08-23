# FastMoss Product Category Trends Extractor & Analytics Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build an automated crawler and analytics pipeline for FastMoss Category Trends (creative center) with human-like anti-bot pacing, trend trajectory parsing, and dedicated SQLite persistence (`data/fastmoss_category_trends.db`).

**Architecture:** A standalone database module (`afflite/fastmoss_trends_db.py`) handles schema, snapshot logging, and delta analytics. A resilient crawler script (`scripts/crawl_fastmoss_category_trends.py`) connects via Chrome DevTools / Playwright or CDP with random jitter delays and auto-pagination. A query script (`scripts/query_category_trends.py`) and CLI integration (`afflite/cli.py category-trends`) provide instant insight into top rising trends.

**Tech Stack:** Python 3.10+, SQLite3 (WAL mode), Playwright / Chrome DevTools CDP, argparse, JSON.

---

### Task 1: Dedicated SQLite Database Engine (`afflite/fastmoss_trends_db.py`)

**Files:**
- Create: `afflite/fastmoss_trends_db.py`
- Test: `tests/test_fastmoss_trends_db.py`

**Interfaces:**
- Produces:
  - `init_trends_db(db_path=None) -> sqlite3.Connection`
  - `start_crawl_session(session_id, region) -> None`
  - `save_category_snapshot(session_id, region, page_number, item_data) -> int`
  - `update_analytics_for_session(session_id) -> None`
  - `finish_crawl_session(session_id, pages_count, total_records, status, notes) -> None`
  - `get_top_rising_categories(region='VN', limit=10) -> list[dict]`

- [ ] **Step 1: Write test for SQLite DB module**
- [ ] **Step 2: Run test to verify it fails**
- [ ] **Step 3: Implement `afflite/fastmoss_trends_db.py`**
- [ ] **Step 4: Run test to verify it passes**
- [ ] **Step 5: Commit changes**

---

### Task 2: FastMoss Category Trends Crawler (`scripts/crawl_fastmoss_category_trends.py`)

**Files:**
- Create: `scripts/crawl_fastmoss_category_trends.py`
- Test: `tests/test_fastmoss_crawler_parser.py`

**Interfaces:**
- Consumes: `afflite/fastmoss_trends_db.py`
- Produces:
  - `parse_trend_indicator(trend_str) -> tuple[str, str, float]`
  - `parse_metric_number(val_str) -> int`
  - `extract_page_categories_js() -> str` (JS DOM extractor snippet)
  - `run_fastmoss_category_crawler(region='VN', max_pages=None, start_page=1, headless=True) -> dict`

- [ ] **Step 1: Write unit tests for metric parser and trend indicator extraction**
- [ ] **Step 2: Run tests to verify failure**
- [ ] **Step 3: Implement `scripts/crawl_fastmoss_category_trends.py` with human-like jitter delays and resilient fallback**
- [ ] **Step 4: Run tests to verify they pass**
- [ ] **Step 5: Commit changes**

---

### Task 3: Query & Reporting Tool (`scripts/query_category_trends.py`)

**Files:**
- Create: `scripts/query_category_trends.py`
- Test: `tests/test_query_category_trends.py`

**Interfaces:**
- Consumes: `afflite/fastmoss_trends_db.py`
- Produces:
  - `print_category_trends_report(region='VN', sort_by='growth', limit=20)`
  - `export_trends_to_sql_dump(output_file)`

- [ ] **Step 1: Write test for query and export features**
- [ ] **Step 2: Run test to verify failure**
- [ ] **Step 3: Implement `scripts/query_category_trends.py`**
- [ ] **Step 4: Run test to verify passes**
- [ ] **Step 5: Commit changes**

---

### Task 4: CLI Integration & End-to-End Verification

**Files:**
- Modify: `afflite/cli.py`
- Test: CLI invocation `python afflite/cli.py category-trends --help`

- [ ] **Step 1: Add `category-trends` subcommand in `afflite/cli.py`**
- [ ] **Step 2: Verify all unit tests and CLI command execution**
- [ ] **Step 3: Commit and deliver final execution instructions**

