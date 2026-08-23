# FastMoss Benchmark & Winning Validator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build `fastmoss-benchmark` and `aff-winning-validator` skills, implement database migrations, FastMoss extraction engine, winning product & affiliate viability validator, and integrate with VideoFactory.

---

### Task 1: Database Migration for Benchmark & Viability Tables
**Files:**
- Modify: `/Volumes/Agency/Products/afflite/db.py`

- [ ] **Step 1: Create `product_benchmark_videos`, `product_affiliate_viability`, `product_sku_analytics`, `product_related_graph` tables**
- [ ] **Step 2: Run migration on `/Volumes/Agency/Products/data/products.db`**

### Task 2: Build `fastmoss_extractor.py` & `winning_validator.py`
**Files:**
- Create: `/Volumes/Agency/Products/afflite/fastmoss_extractor.py`
- Create: `/Volumes/Agency/Products/afflite/winning_validator.py`

- [ ] **Step 1: Implement FastMoss data extraction (Videos with 28d stats, Ads, KOLs, SKUs, Related Graph)**
- [ ] **Step 2: Implement Winning Product & Affiliate Viability scoring algorithm**
- [ ] **Step 3: Test extraction and validation on sample product `1736384311671555227`**

### Task 3: Update CLI `afflite` & MCP Server `affiliate-marketplace`
**Files:**
- Modify: `/Volumes/Agency/Products/afflite/cli.py`
- Modify: `/Volumes/Agency/Products/afflite/mcp_server.py`
- Create: `~/.gemini/antigravity-cli/mcp/affiliate-marketplace/extract_fastmoss_benchmark.json`
- Create: `~/.gemini/antigravity-cli/mcp/affiliate-marketplace/validate_winning_product.json`
- Create: `~/.gemini/antigravity-cli/mcp/affiliate-marketplace/get_benchmark_videos.json`
- Create: `~/.gemini/antigravity-cli/mcp/affiliate-marketplace/get_product_related_graph.json`

- [ ] **Step 1: Add `benchmark`, `validate`, `graph` subcommands to `afflite` CLI**
- [ ] **Step 2: Add 4 new MCP tools to `afflite/mcp_server.py`**
- [ ] **Step 3: Register MCP tool schemas in Antigravity**

### Task 4: Package Skills & Update Registries
**Files:**
- Create: `~/.gemini/config/plugins/afflite-master-connector/skills/fastmoss-benchmark/SKILL.md`
- Create: `~/.gemini/config/plugins/afflite-master-connector/skills/aff-winning-validator/SKILL.md`
- Modify: `~/.gemini/config/skills/cm-skill-index/SKILL.md`

- [ ] **Step 1: Create `SKILL.md` for `fastmoss-benchmark` and `aff-winning-validator`**
- [ ] **Step 2: Update `cm-skill-index` in Growth Swarm**
- [ ] **Step 3: Mirror skills to Claude and Codex**

### Task 5: End-to-End Test & Verification
- [ ] **Step 1: Run `afflite benchmark "1736384311671555227"`**
- [ ] **Step 2: Run `afflite validate "1736384311671555227"`**
- [ ] **Step 3: Test MCP JSON-RPC calls for all new tools**
