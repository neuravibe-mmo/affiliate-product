# Marketplace Resilience & Doctor Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build `afflite/resilience.py`, implement `afflite doctor` and `afflite repair`, add `marketplace_doctor` and `marketplace_repair` MCP tools with auto-retry and structured error handling.

---

### Task 1: Build `afflite/resilience.py` Module
**Files:**
- Create: `/Volumes/Agency/Products/afflite/resilience.py`

- [ ] **Step 1: Implement custom exception hierarchy**
- [ ] **Step 2: Implement `@retry_with_backoff` decorator and safe DB connector**
- [ ] **Step 3: Implement `run_marketplace_doctor()` (5 check pillars)**
- [ ] **Step 4: Implement `run_marketplace_repair()` auto-healing engine**

### Task 2: Update CLI `afflite/cli.py`
**Files:**
- Modify: `/Volumes/Agency/Products/afflite/cli.py`

- [ ] **Step 1: Add `doctor` and `repair` commands to CLI**
- [ ] **Step 2: Wrap all subcommands with structured exception handling**

### Task 3: Update MCP Server `afflite/mcp_server.py`
**Files:**
- Modify: `/Volumes/Agency/Products/afflite/mcp_server.py`
- Create: `~/.gemini/antigravity-cli/mcp/affiliate-marketplace/marketplace_doctor.json`
- Create: `~/.gemini/antigravity-cli/mcp/affiliate-marketplace/marketplace_repair.json`

- [ ] **Step 1: Add `marketplace_doctor` and `marketplace_repair` tools to MCP server**
- [ ] **Step 2: Add tool schema JSONs in Antigravity MCP registry**
- [ ] **Step 3: Wrap all tool execution handlers with try-catch and structured error responses**

### Task 4: Test & Verify
- [ ] **Step 1: Run `afflite doctor` and verify output**
- [ ] **Step 2: Run `afflite repair` and verify output**
- [ ] **Step 3: Test MCP JSON-RPC call for `marketplace_doctor`**
