# Shopee Seller Intelligence Skill (`shopee-seller`) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and package the `shopee-seller` skill to extract, analyze, audit (storefront + rating page), score, and persist Shopee seller intelligence to SQLite (`products.db`), seamlessly linked with `shopee-product`.

**Architecture:** Hybrid dual-engine extractor (Direct Shopee REST API + Chrome active session UI stream) feeding a 5-pillar AI Health Score engine and persisting normalized relational data across `shops`, `shop_rating_analytics`, and `shop_vouchers` tables in SQLite.

**Tech Stack:** Python 3 (sqlite3, urllib, json, subprocess/osascript for Chrome session), SQLite3 (WAL mode, Foreign Keys), Antigravity/Codex Skill Markdown format.

## Global Constraints

- SQLite file location: `/Volumes/Agency/Products/data/products.db`
- Foreign Key: `products.shop_id` references `shops.shop_id` with `ON DELETE CASCADE`
- Skill directory: `~/.gemini/config/skills/shopee-seller/`
- Extraction robustness: Fallback seamlessly between Direct API and Chrome active tab without throwing unhandled exceptions

---

### Task 1: SQLite Schema Migration & Persistence Manager

**Files:**
- Create: `/Volumes/Agency/Products/scripts/seller_sqlite_manager.py`
- Test: `/Volumes/Agency/Products/tests/test_sqlite_manager.py`

**Interfaces:**
- Consumes: None (connects to `/Volumes/Agency/Products/data/products.db`)
- Produces: `init_seller_db(db_path)`, `save_seller_data(payload, db_path)`, `get_seller_profile(shop_id, db_path)`

- [ ] **Step 1: Write test for database migration and persistence**
Create `/Volumes/Agency/Products/tests/test_sqlite_manager.py` with tests for initializing tables (`shops`, `shop_rating_analytics`, `shop_vouchers`) and inserting/retrieving structured seller payloads.

- [ ] **Step 2: Run test to verify it fails**
Run: `python3 -m unittest tests/test_sqlite_manager.py`
Expected: FAIL (module not found)

- [ ] **Step 3: Implement `seller_sqlite_manager.py`**
Implement database connection, DDL for the 3 tables, indexing, `save_seller_data` with transaction safety, and query functions.

- [ ] **Step 4: Run test to verify it passes**
Run: `python3 -m unittest tests/test_sqlite_manager.py`
Expected: PASS (all tests pass)

---

### Task 2: Hybrid Extraction Engine & Parser (`seller_extractor.py`)

**Files:**
- Create: `/Volumes/Agency/Products/scripts/seller_extractor.py`
- Test: `/Volumes/Agency/Products/tests/test_seller_extractor.py`

**Interfaces:**
- Consumes: `seller_sqlite_manager.py`
- Produces: `extract_shop_from_api(username_or_id)`, `extract_rating_from_chrome()`, `parse_seller_payload(raw_api, raw_chrome_rating, raw_chrome_storefront)`

- [ ] **Step 1: Write test for seller extraction and parsing**
Create `/Volumes/Agency/Products/tests/test_seller_extractor.py` with mock responses for API and Chrome clipboard data.

- [ ] **Step 2: Run test to verify it fails**
Run: `python3 -m unittest tests/test_seller_extractor.py`
Expected: FAIL

- [ ] **Step 3: Implement `seller_extractor.py`**
Implement Direct REST API caller with PC headers, AppleScript Chrome tab streamer for rating page and storefront, parser for followers, ratings, vouchers, and review sentiments.

- [ ] **Step 4: Run test to verify it passes**
Run: `python3 -m unittest tests/test_seller_extractor.py`
Expected: PASS

---

### Task 3: AI Seller Health Scoring & Risk Detection Engine

**Files:**
- Create: `/Volumes/Agency/Products/scripts/seller_scoring.py`
- Test: `/Volumes/Agency/Products/tests/test_seller_scoring.py`

**Interfaces:**
- Consumes: Normalized shop & rating payload
- Produces: `calculate_seller_health_score(shop_data, rating_analytics)` returning score (1.0-10.0) and breakdown dictionary

- [ ] **Step 1: Write test for AI Health Score calculation**
Create `/Volumes/Agency/Products/tests/test_seller_scoring.py` with test cases: high-reputation Mall shop, risky shop with fire hazards/fake goods, and average seller.

- [ ] **Step 2: Run test to verify it fails**
Run: `python3 -m unittest tests/test_seller_scoring.py`
Expected: FAIL

- [ ] **Step 3: Implement `seller_scoring.py`**
Implement 5-pillar weighting formula, risk keyword detection (cháy, nổ, khói, hàng giả, không bảo hành), and dispute attitude classifier.

- [ ] **Step 4: Run test to verify it passes**
Run: `python3 -m unittest tests/test_seller_scoring.py`
Expected: PASS

---

### Task 4: CLI Reporting & Cross-Query Tool (`query_seller_analysis.py`)

**Files:**
- Create: `/Volumes/Agency/Products/query_seller_analysis.py`
- Create: `/Volumes/Agency/Products/populate_seller_data.py`

**Interfaces:**
- Consumes: `/Volumes/Agency/Products/data/products.db`
- Produces: Visual 4-block formatted terminal report and populated Ugreen official shop data

- [ ] **Step 1: Create `populate_seller_data.py`**
Populate real audited data for Ugreen Official Mall (`1020310358`) into `shops`, `shop_rating_analytics`, and `shop_vouchers`.

- [ ] **Step 2: Implement `query_seller_analysis.py`**
Build CLI output formatter displaying:
1. Shop Overview & Operational Status
2. Rating Breakdown, Praises & Complaints
3. Active Vouchers & Promotions
4. AI Seller Health Score & Linked Products

- [ ] **Step 3: Execute CLI report to verify full output**
Run: `python3 /Volumes/Agency/Products/query_seller_analysis.py`
Expected: Formatted terminal output showing full 360° shop report.

---

### Task 5: Skill Packaging & Ecosystem Integration

**Files:**
- Create: `/Users/todyle/.gemini/config/skills/shopee-seller/SKILL.md`
- Create: `/Users/todyle/.gemini/config/skills/shopee-seller/scripts/seller_extractor.py`
- Create: `/Users/todyle/.gemini/config/skills/shopee-seller/scripts/seller_sqlite_manager.py`
- Create: `/Users/todyle/.gemini/config/skills/shopee-seller/scripts/seller_scoring.py`
- Modify: `/Users/todyle/.gemini/config/skills/shopee-product/SKILL.md`

- [ ] **Step 1: Create `SKILL.md` for `shopee-seller`**
Write YAML frontmatter, overview, triggers, workflow, SQLite schema, CLI usage, and cross-skill integrations with `shopee-product` and `affvideo`.

- [ ] **Step 2: Copy production scripts into skill folder**
Copy tested scripts to `~/.gemini/config/skills/shopee-seller/scripts/`.

- [ ] **Step 3: Update `shopee-product/SKILL.md`**
Add cross-link in `shopee-product/SKILL.md` referencing `shopee-seller`.

- [ ] **Step 4: End-to-End Verification**
Run `python3 /Volumes/Agency/Products/query_seller_analysis.py` and verify all tests pass.
