# TikTok Shop Product Intelligence Skill (`tiktok-product`) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and deploy `tiktok-product` skill with Chrome DevTools "Select options" modal automation, 10+ curated reviews extraction, image saving, and SQLite persistence.

**Architecture:** Python automation driver using Chrome AppleScript UI Stream + SQLite database engine + Skill metadata.

**Tech Stack:** Python 3, SQLite3, AppleScript / Chrome DevTools UI Automation.

## Global Constraints
- Target database: `/Volumes/Agency/Products/data/products.db`
- Platform identifier: `'TikTokShop'`
- Must handle "Select options" drawer interaction to extract all SKU variations.
- Must curate 10+ high-quality reviews with pain points, objections, and media flags.

---

### Task 1: Build `tiktok_product_extractor.py` Automation Module
**Files:**
- Create: `/Volumes/Agency/Products/tiktok_research/tiktok_product_extractor.py`
- Create: `/Volumes/Agency/Products/tiktok_research/__init__.py`

- [ ] **Step 1: Write extractor module with "Select options" modal interaction**
- [ ] **Step 2: Implement SQLite UPSERT logic for TikTok products, variants, reviews, and AI marketing insights**
- [ ] **Step 3: Run standalone verification test**

### Task 2: Package `tiktok-product` Skill & Plugin Config
**Files:**
- Create: `~/.gemini/config/plugins/tiktok-affiliate/skills/tiktok-product/SKILL.md`
- Create: `~/.gemini/config/skills/tiktok-product/SKILL.md`
- Copy scripts to skill directories

- [ ] **Step 1: Write comprehensive `SKILL.md` with triggers, workflow, and SQLite schema**
- [ ] **Step 2: Synchronize scripts into plugin and skill directories**

### Task 3: Update Index & Registries
**Files:**
- Modify: `~/.gemini/config/skills/cm-skill-index/SKILL.md`

- [ ] **Step 1: Register `tiktok-product` in Growth Swarm table and domain mapping**

### Task 4: Execute Live Test on PHOTOOLEX RGB Light Product
**Files:**
- Run test against `https://www.tiktok.com/view/product/1729463065317050819`

- [ ] **Step 1: Run extractor and verify all SKU variants (Đen, Trắng, Combo Tripod)**
- [ ] **Step 2: Verify 10+ curated reviews and AI video marketing insights in SQLite**
- [ ] **Step 3: Query and display unified report**
