# Aff-Video-Product Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build `aff-video-product` skill to automatically bridge SQLite product intelligence, reviews, and media directly into VideoFactory (AIEV) project folders at `/Volumes/Agency/VideoFactory/video-projects/`.

**Architecture:** Python automation module `video_factory_bridge.py` in `afflite` package + Global CLI subcommand `afflite make-video` + Skill packaging.

**Tech Stack:** Python 3, SQLite3, JSON, HyperFrames boilerplate.

---

### Task 1: Build `video_factory_bridge.py` Module
**Files:**
- Create: `/Volumes/Agency/Products/afflite/video_factory_bridge.py`

- [ ] **Step 1: Read product metadata, specs, reviews, hooks, and images from SQLite**
- [ ] **Step 2: Generate VideoFactory project directory (`meta.json`, `index.html`, `hyperframes.json`)**
- [ ] **Step 3: Copy assets into `assets/` and generate `transcript_tts.txt` & `storyboards.json`**

### Task 2: Update CLI `afflite`
**Files:**
- Modify: `/Volumes/Agency/Products/afflite/cli.py`

- [ ] **Step 1: Add `make-video` and `video-projects` subcommands to CLI**
- [ ] **Step 2: Sync to `~/.gemini/config/plugins/afflite-master-connector/` and global bin**

### Task 3: Package `aff-video-product` Skill & Update Registries
**Files:**
- Create: `~/.gemini/config/plugins/afflite-master-connector/skills/aff-video-product/SKILL.md`
- Create: `~/.gemini/config/skills/aff-video-product/SKILL.md`
- Modify: `~/.gemini/config/skills/cm-skill-index/SKILL.md`

- [ ] **Step 1: Create `SKILL.md` for `aff-video-product`**
- [ ] **Step 2: Register in `cm-skill-index` (Growth Swarm and domain mapping)**

### Task 4: Execute Live Test & Verification
- [ ] **Step 1: Generate VideoFactory project for UGREEN Mouse (`shopee_ugreen_mouse_44426785177`)**
- [ ] **Step 2: Generate VideoFactory project for PHOTOOLEX Light (`tiktok_prod_1729463065317050819`)**
- [ ] **Step 3: Verify all files in `/Volumes/Agency/VideoFactory/video-projects/`**
