# TikTok Search & Seller Intelligence Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and deploy `tiktok-search` and `tiktok-seller` skills with Chrome automation, SQLite persistence, and plugin packaging.

**Architecture:** Python modules `tiktok_search_engine.py` and `tiktok_seller_auditor.py` integrated into `tiktok_research/` package + Skill markdown definitions.

**Tech Stack:** Python 3, SQLite3, Chrome UI Stream / AppleScript.

---

### Task 1: Build `tiktok_search_engine.py` Module
**Files:**
- Create: `/Volumes/Agency/Products/tiktok_research/tiktok_search_engine.py`

- [ ] **Step 1: Write keyword expander for TikTok Shop & hashtags**
- [ ] **Step 2: Implement search results scraper, price tiering (<150k, 150k-500k, >500k), and Affiliate Win Scoring**
- [ ] **Step 3: Save results to `search_sessions` and `search_results` in SQLite**

### Task 2: Build `tiktok_seller_auditor.py` Module
**Files:**
- Create: `/Volumes/Agency/Products/tiktok_research/tiktok_seller_auditor.py`

- [ ] **Step 1: Implement shop metrics scraper (rating, dispatch rate, cancellation rate, chat response)**
- [ ] **Step 2: Implement AI Shop Health Score (0-100) and shop voucher scraper**
- [ ] **Step 3: Save to `shops` and `shop_vouchers` in SQLite**

### Task 3: Package Skills & Update Plugin Configuration
**Files:**
- Create: `~/.gemini/config/plugins/tiktok-affiliate/skills/tiktok-search/SKILL.md`
- Create: `~/.gemini/config/plugins/tiktok-affiliate/skills/tiktok-seller/SKILL.md`
- Mirror to `~/.gemini/config/skills/`
- Modify: `~/.gemini/config/skills/cm-skill-index/SKILL.md`

- [ ] **Step 1: Create SKILL.md for `tiktok-search` and `tiktok-seller`**
- [ ] **Step 2: Copy scripts to plugin directories**
- [ ] **Step 3: Update `cm-skill-index` (Growth Swarm and domain mapping)**

### Task 4: Unified CLI Integration & Verification
**Files:**
- Modify: `/Volumes/Agency/Products/tiktok_research/cli.py`
- Modify: `/Volumes/Agency/Products/query_analysis.py`

- [ ] **Step 1: Build unified CLI runner for TikTok Shop**
- [ ] **Step 2: Run end-to-end pipeline test and verify SQLite database output**
