# FastMoss Product Category Trends Extractor & Analytics SQLite Database

**Date:** 2026-08-22  
**Target URL:** `https://www.fastmoss.com/vi/creativecenter/product-category-trends?region=VN&page=1&pagesize=100`  
**Database Output:** `data/fastmoss_category_trends.db` (Independent SQLite Database)

---

## 1. Overview & Objectives

Develop an automated, resilient extraction pipeline for FastMoss Category Trends (creative center) targeting the Vietnam (VN) region (and extensible to others).
The pipeline extracts complete category trends data across pages with human-like browsing delays, parses trend trajectories (Rank, Category, Trend direction & change value, Heat Index, Impressions, Likes, Shares, Comments), and persists the data into a dedicated SQLite database (`data/fastmoss_category_trends.db`).

---

## 2. Database Schema (`data/fastmoss_category_trends.db`)

### Table 1: `category_trend_snapshots`
Logs individual row-level snapshots from every crawl session and page.

| Field | Type | Description |
|---|---|---|
| `id` | INTEGER PRIMARY KEY AUTOINCREMENT | Unique record ID |
| `session_id` | TEXT NOT NULL | Session identifier (`sess_YYYYMMDD_HHMMSS`) |
| `crawled_at` | DATETIME DEFAULT CURRENT_TIMESTAMP | Timestamp of extraction |
| `region` | TEXT NOT NULL | Target region (e.g., `VN`, `TH`, `PH`) |
| `page_number` | INTEGER NOT NULL | Page number crawled (1, 2, 3...) |
| `rank_position` | INTEGER NOT NULL | Category rank on FastMoss |
| `category_name` | TEXT NOT NULL | Display category name |
| `category_path` | TEXT | Category tree/hierarchy if available |
| `category_id` | TEXT | FastMoss category ID if present |
| `trend_direction` | TEXT | `UP`, `DOWN`, `STABLE`, `NEW` |
| `trend_change_text` | TEXT | Original display string (`+15%`, `-3`, `Mới`) |
| `trend_change_value` | REAL | Normalized numeric delta for queries |
| `heat_index` | REAL | Heat score / Độ nóng |
| `impressions` | INTEGER | Lượt hiển thị (Parsed integer) |
| `likes` | INTEGER | Lượt thích |
| `shares` | INTEGER | Lượt chia sẻ |
| `comments` | INTEGER | Số bình luận |
| `raw_json` | TEXT | Raw row JSON backup |

### Table 2: `category_trend_analytics`
Aggregated table tracking persistent category trajectory and growth delta over time.

| Field | Type | Description |
|---|---|---|
| `category_name` | TEXT PRIMARY KEY | Category name |
| `region` | TEXT NOT NULL | Region code |
| `latest_rank` | INTEGER | Current rank |
| `previous_rank` | INTEGER | Prior rank |
| `rank_delta` | INTEGER | `previous_rank - latest_rank` |
| `latest_heat_index` | REAL | Current heat score |
| `heat_delta` | REAL | Heat change |
| `latest_impressions` | INTEGER | Current impressions |
| `latest_likes` | INTEGER | Current likes |
| `latest_shares` | INTEGER | Current shares |
| `latest_comments` | INTEGER | Current comments |
| `growth_trend` | TEXT | `RAPID_GROWTH`, `FALLING`, `NEW_ENTRY`, `STABLE` |
| `consecutive_appearances` | INTEGER | Number of crawl sessions observed |
| `first_seen_at` | DATETIME | First crawl timestamp |
| `last_crawled_at` | DATETIME | Latest crawl timestamp |

### Table 3: `crawl_sessions`
Audit log of all execution sessions.

| Field | Type | Description |
|---|---|---|
| `session_id` | TEXT PRIMARY KEY | `sess_YYYYMMDD_HHMMSS` |
| `started_at` | DATETIME | Start time |
| `ended_at` | DATETIME | Completion time |
| `region` | TEXT | Target region |
| `pages_crawled` | INTEGER | Total pages processed |
| `total_records` | INTEGER | Total categories saved |
| `status` | TEXT | `SUCCESS`, `PARTIAL`, `ERROR` |
| `notes` | TEXT | Error details or remarks |

---

## 3. Extraction & Human-Like Traversal Pipeline

1. **DOM Structure & Parsing Strategy**:
   - Locate the main table / grid container on FastMoss `product-category-trends`.
   - Parse each row:
     - Rank column -> `rank_position`
     - Category column -> `category_name` & `category_path`
     - Trend column -> Detect class names/SVG icons for green up arrow (`UP`), red down arrow (`DOWN`), flat line (`STABLE`), badge (`NEW`), and text (`+25%`, `-2`, etc.)
     - Heat Index column -> Float numeric parse
     - Metrics columns (Impressions, Likes, Shares, Comments) -> Normalize suffixes (`K` x 1000, `M` x 1000000, `B` x 1000000000).

2. **Human-like Delays (Jitter)**:
   - Random wait on load: `2.0s - 4.5s`
   - Smooth viewport scrolling simulation (top -> bottom -> back to top) to ensure all lazy elements are rendered.
   - Paging interval: `1.8s - 3.5s`
   - Extended breather pause: `5.0s - 8.0s` every 3-5 pages.

3. **Termination Conditions**:
   - Reaching configured `max_pages`
   - Empty table rows returned
   - Reached end of pagination (next button disabled).

---

## 4. Software Architecture & Components

```
/Volumes/Agency/Products/
├── afflite/
│   ├── fastmoss_trends_db.py         # Independent SQLite DAO & Analytics engine
│   └── cli.py                        # Updated with `category-trends` command
├── scripts/
│   ├── crawl_fastmoss_category_trends.py  # Automation extraction runner
│   └── query_category_trends.py      # Quick CLI analytics & Top 10 report
└── data/
    └── fastmoss_category_trends.db   # Dedicated database
```
