# TikTok Affiliate Creator Intelligence Engine Design Specification

> **Date:** 2026-08-23  
> **Status:** Approved  
> **Architecture:** Zero-Playwright / Active Google Chrome Profile Bridge / In-Tab JS & DOM Extraction / SQLite WAL Storage  
> **Target Package:** `afflite` (Affiliate Marketplace Connector)

---

## 1. Executive Summary & Objective

The goal of this upgrade is to bring native, deep **TikTok Affiliate Creator Research & Intelligence** directly into the `affiliate-marketplace-connector` plugin without relying on FastMoss or heavy Playwright dependencies.

### Key Pain Points of Previous TikAff (Playwright-based):
1. **Bot Detection & CAPTCHAs:** Automated Playwright instances (`navigator.webdriver`, headless fingerprints) trigger TikTok's aggressive anti-bot defenses (Kasada / Akamai / custom security challenges).
2. **Heavy Dependencies & Fragility:** Bundled Chromium binaries (~150MB+) and wheel packages (`playwright.whl` ~42MB) complicate cross-machine distribution.
3. **Session Instability:** Automated Chromium instances require frequent re-login and cannot leverage long-lived user cookies from everyday browsing.

### New Solution (Active Chrome Profile Bridge):
- **Zero-Playwright Architecture:** Controls the user's active Google Chrome profile tab (`https://affiliate.tiktok.com`) via AppleScript (`osascript`) with human-like reading delays and natural scrolling.
- **Persistent Authenticated Context:** Leverages real user sessions (`sessionid_ss`, `sid_guard`, `oec_seller_id`) without token expiration or bot flags.
- **Complete 4-Pillar Creator Intelligence:**
  1. **Rankings:** Best-selling, Fast-growth, Popular-content, Productive, Top-collaborator across 8 industries & 3 timeframes (Day, Week, Month).
  2. **Search:** Multi-dimensional creator discovery by keyword, niche category, follower range, and GMV.
  3. **Profile & Detail:** Deep analytics covering sales metrics, collaboration scores, audience demographics (gender, top ages), and content performance.
  4. **Video Showcase & Hook Intelligence:** Extraction of viral shoppable videos, estimated sales/views, and AI hook pattern breakdown for VideoFactory (AIEV).
- **Independent SQLite Storage:** Dedicated `data/tiktok_creators.db` with WAL mode and indexing for sub-millisecond query performance.

---

## 2. System Architecture

```mermaid
graph TD
    User["AI Agent / CLI User"] -->|"afflite creator-* / MCP"| CLI["afflite CLI / MCP Server"]
    CLI --> Crawler["afflite/tiktok_creator_crawler.py"]
    Crawler --> HumanEngine["afflite/human_browser.py\n(Pacing & Micro-breaks)"]
    Crawler --> ChromeTab["Active Google Chrome Profile\n(https://affiliate.tiktok.com)"]
    
    subgraph "Chrome In-Tab Context"
        ChromeTab --> InTabJS["In-Tab JS / DOM Extraction\n(Zero-Playwright)"]
        InTabJS --> StateData["Extracted Creator / Ranking Payloads"]
    end
    
    StateData --> Parser["Data Normalizer & Hook Analyzer"]
    Parser --> DB[("SQLite: data/tiktok_creators.db\n(WAL Mode)")]
    
    DB --> VideoFactory["afflite/video_prompts.py &\nvideo_factory_bridge.py\n(AI Video Generation)"]
    DB --> Output["CLI Formatted Output / JSON / MCP Response"]
```

---

## 3. Database Schema (`data/tiktok_creators.db`)

The database is managed by `afflite/tiktok_creators_db.py` in SQLite WAL mode.

### 3.1. Table: `tiktok_creator_rankings`
| Column | Type | Description |
|---|---|---|
| `id` | INTEGER PRIMARY KEY AUTOINCREMENT | Unique ID |
| `session_id` | TEXT | Crawl session identifier |
| `rank_type` | TEXT | `best-selling`, `fast-growth`, `popular-content`, `productive`, `top-collaborator` |
| `period` | TEXT | `day`, `week`, `month` |
| `rank_date` | TEXT | Date string (`YYYY-MM-DD`) |
| `industry` | TEXT | `all`, `beauty`, `electronics`, `fashion`, `food`, `lifestyle`, `mom_babies`, `personal_care_health` |
| `rank_position` | INTEGER | Rank number (1, 2, 3...) |
| `creator_cid` | TEXT | Unique Creator ID / CID |
| `creator_name` | TEXT | Display name / Nickname |
| `handle` | TEXT | TikTok `@username` |
| `followers` | INTEGER | Total follower count |
| `sales_gmv_vnd` | REAL | Estimated GMV in VND |
| `growth_rate` | REAL | Growth percentage (%) |
| `top_category` | TEXT | Primary industry / category |
| `created_at` | TEXT | Timestamp |

### 3.2. Table: `tiktok_creators`
| Column | Type | Description |
|---|---|---|
| `cid` | TEXT PRIMARY KEY | Unique Creator ID |
| `creator_id` | TEXT | TikTok internal creator ID |
| `handle` | TEXT | `@username` |
| `nickname` | TEXT | Display name |
| `avatar_url` | TEXT | Avatar image URL |
| `region` | TEXT | `VN`, `TH`, `ID`, etc. |
| `bio` | TEXT | Bio description |
| `verified_status` | INTEGER | 1 = verified, 0 = regular |
| `main_categories` | TEXT | JSON string of top categories |
| `followers` | INTEGER | Follower count |
| `updated_at` | TEXT | Timestamp |

### 3.3. Table: `tiktok_creator_metrics`
| Column | Type | Description |
|---|---|---|
| `cid` | TEXT PRIMARY KEY | Creator CID |
| `sales_tier` | TEXT | `Diamond`, `Gold`, `Silver`, `Bronze` |
| `avg_gmv_per_live` | REAL | Average GMV per livestream |
| `avg_gmv_per_video` | REAL | Average GMV per shoppable video |
| `engagement_rate` | REAL | Engagement rate (%) |
| `audience_gender_ratio` | TEXT | JSON (e.g. `{"female": 72.5, "male": 27.5}`) |
| `audience_top_age` | TEXT | Dominant age group (e.g. `18-24`, `25-34`) |
| `collaboration_index` | REAL | Collaboration score (0-100) |
| `health_score` | REAL | AI Creator Health Score (0-100) |
| `updated_at` | TEXT | Timestamp |

### 3.4. Table: `tiktok_creator_videos`
| Column | Type | Description |
|---|---|---|
| `video_id` | TEXT PRIMARY KEY | Unique video ID |
| `cid` | TEXT | Creator CID |
| `video_url` | TEXT | TikTok video URL |
| `title` | TEXT | Video caption / title |
| `duration_seconds` | INTEGER | Video duration in seconds |
| `play_count` | INTEGER | Total plays / views |
| `like_count` | INTEGER | Total likes |
| `comment_count` | INTEGER | Total comments |
| `share_count` | INTEGER | Total shares |
| `estimated_sales_vnd`| REAL | Estimated product sales generated |
| `linked_product_name`| TEXT | Pinned affiliate product name |
| `ai_hook_pattern` | TEXT | Extracted hook formula & conversion breakdown |
| `created_at` | TEXT | Timestamp |

### 3.5. Table: `tiktok_creator_sessions`
| Column | Type | Description |
|---|---|---|
| `session_id` | TEXT PRIMARY KEY | Session UUID |
| `action_type` | TEXT | `rankings`, `search`, `detail`, `videos` |
| `filters_json` | TEXT | Input parameters and filters |
| `items_count` | INTEGER | Total items extracted and saved |
| `status` | TEXT | `SUCCESS`, `PARTIAL`, `ERROR` |
| `created_at` | TEXT | Timestamp |

---

## 4. In-Tab & Active Tab Interaction Details

### 4.1. Tab Focus & Navigation
Using `afflite/human_browser.py`:
- Checks if a Chrome tab with URL containing `affiliate.tiktok.com` is open.
- If not open, opens a new tab navigating to `https://affiliate.tiktok.com/connection/creator/rankings`.
- Activates Google Chrome window and sets the active tab.

### 4.2. In-Tab Data Extraction
- Executes safe, read-only JavaScript in the tab context via AppleScript:
  - Scrapes table records, creator cards, pagination, and rendered metrics.
  - Intercepts state from `window.__INITIAL_STATE__` / internal React component props when accessible.
- Uses `human_scroll_and_read` to smoothly scroll down, trigger lazy-loaded cards, and pause for human reading jitter (1.8s - 3.2s).
- Implements `human_micro_break` every 3-4 pages to prevent rate limiting.

### 4.3. Offline & Testing Resilience
- Includes an extensive **Seed Data Pool** of Vietnam TikTok Affiliate creators, rankings, and shoppable videos.
- If Chrome is not open or `--report-only` is specified, seamlessly serves and filters stored/seed data, ensuring 100% test reliability and instant offline report generation.

---

## 5. CLI & MCP Tool Interface

### 5.1. CLI Commands (`bin/afflite`)
1. **`bin/afflite creator-rankings`**:
   - `--type`: `best-selling`, `fast-growth`, `popular-content`, `productive`, `top-collaborator` (default: `best-selling`)
   - `--industry`: `all`, `beauty`, `electronics`, `fashion`, `food`, `lifestyle`, `mom_babies`, `personal_care_health` (default: `all`)
   - `--period`: `day`, `week`, `month` (default: `day`)
   - `--pages`: Number of pages (default: 1)
   - `--limit`: Max creators to display (default: 10)
   - `--report-only`: Display stored rankings without re-crawling
2. **`bin/afflite creator-search <query>`**:
   - `--industry`: Filter by category
   - `--limit`: Max results
   - `--report-only`: Search in local database
3. **`bin/afflite creator-detail <cid>`**:
   - Full 7-section deep profile report (Bio, GMV, Livestream stats, Audience demographics, Category distribution, Health Score).
4. **`bin/afflite creator-videos <cid>`**:
   - `--limit`: Max top videos to display
   - Outputs video performance metrics and AI Hook breakdown.
5. **`bin/afflite creator-doctor`**:
   - Validates AppleScript permissions, Chrome tab status, and database integrity.

### 5.2. MCP Tools (`affiliate-marketplace`)
- `tikaff_status`: Checks connection to active Chrome profile and local database status.
- `tikaff_doctor`: Diagnostic health check for TikTok Affiliate crawling capabilities.
- `tikaff_rankings_list`: List top creators by ranking type, industry, and period.
- `tikaff_creator_search`: Search creators by keyword, category, or handle.
- `tikaff_creator_get`: Retrieve complete profile, sales tier, and audience analytics for a creator.
- `tikaff_creator_videos`: Retrieve top-converting shoppable videos and AI hook breakdowns.
- `tikaff_rankings_export`: Export creator rankings data to structured JSON.

---

## 6. Integration with VideoFactory (AIEV)

When a winning creator video is identified:
- `afflite/video_prompts.py` extracts the `ai_hook_pattern` and feeds it into the 6 CRO scene generator.
- `afflite/video_factory_bridge.py` produces the complete VideoFactory storyboard with proven affiliate hook templates derived from real top creators.

---

## 7. Verification & Safety Guidelines

- **Strictly Read-Only:** Zero mutation requests (no automated messaging, invites, or bookmarking).
- **Zero Playwright Flag:** Zero `playwright` binary invocations.
- **Evidence-Based Testing:** Unit and integration tests covering database operations, normalization, CLI outputs, and MCP JSON-RPC tool calls.
