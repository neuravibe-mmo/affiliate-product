# Changelog

All notable changes to **AffLite** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.12.0] - 2026-08-25

### Added
- **`affiliate` Primary CLI Command & Dual Entrypoints**:
  - Registered `affiliate = afflite.cli:main` as the primary CLI command while preserving full backward compatibility for `afflite`.
  - Added wrapper binaries in `bin/affiliate` and `/Users/todyle/.local/bin/affiliate`.
- **`login` Subcommand (`affiliate login`)**:
  - Interactive & automated login session manager for TikTok Shop (`https://affiliate.tiktok.com`), FastMoss (`https://www.fastmoss.com`), and Shopee (`https://shopee.vn/buyer/login`).
  - Profile-aware window targeting (`Ultra` default or `--chrome-profile`), auto-detecting login redirects, CAPTCHA, and polling for user login completion.
  - Flags: `--timeout <seconds>` (default: 300) and `--no-wait`.
- **`status` Subcommand (`affiliate status`)**:
  - Instant overview of Chrome Profile Bridge health, AppleScript connectivity, active profile, window ID, and tab/login authentication state across platforms.
- **Shopee Authentication & Session Bridge**:
  - Added Shopee login URL patterns, DOM signals, and status indicators in `afflite.chrome_profile_bridge`.
- **CLI Test Suite (`tests/test_affiliate_cli.py`)**:
  - Added tests for `login --help`, `login --no-wait`, `status`, `doctor`, and multi-alias executable validation.

### Changed
- Updated `README.md`, `docs/getting-started.md`, `docs/faq.md`, `docs/readme.md`, `docs/agent-manual.md`, and skill documentation to standardize on `affiliate` / `afflite`.

## [1.11.0] - 2026-08-25

### Added
- **23 Specialized Agent Skills Ecosystem**:
  - Full support for Antigravity, Claude Code, and OpenAI Codex across 6 domains: Master Orchestration, TikTok Creator Intelligence, Shopee, TikTok Shop, FastMoss, and Video Automation.
  - Added [`verified-koc-videofactory`](file:///Volumes/Agency/Products/skills/verified-koc-videofactory) for provenance-backed KOC research without fabricated claims or IDs.
  - 100% passed Skill Security Pre-Install Gate (`skillspector-gate`) with 0 Critical/High issues.
- **25 Native MCP Tools (`bin/affiliate-marketplace-mcp`)**:
  - Full TikTok Creator Intelligence suite (`tikaff_*`).
  - FastMoss Intelligence suite (benchmark, categories, hashtags, MCN, AI videos).
  - VideoFactory automation & self-healing resilience (`marketplace_doctor`, `marketplace_repair`).
- **6-Database SQLite WAL Architecture**:
  - Isolated databases for `products.db`, `tiktok_creators.db`, `fastmoss_products.db`, `fastmoss_category_trends.db`, `fastmoss_mcn_agencies.db`, and `fastmoss_ai_videos.db`.
- **Zero-Playwright Human-Like Browser Crawler**:
  - In-Tab DOM and AppleScript UI Stream attached directly to active Google Chrome profiles without headless browser detection.

### Changed
- Comprehensive update of `README.md`, `docs/README.md`, `docs/mcp-guide.md`, and `docs/database-api.md`.

## [0.2.0] - 2026-08-22

### Changed
- **Renamed Repository & Package**: Renamed from `afflite` to `affiliate-marketplace-connector` for clearer marketplace & MCP positioning.
- **Enhanced Documentation**: Fully revamped `README.md` with comprehensive Architecture, MCP client registration, CLI manual, Python API, Database schema, and Detailed FAQ.

### Added
- **Model Context Protocol (MCP) Server (`affiliate-marketplace-mcp`)**:
  - Implements JSON-RPC 2.0 Stdio protocol for multi-agent workflows.
  - 7 specialized tools: `search_affiliate_products`, `audit_seller`, `extract_product_intelligence`, `get_seed_reviews`, `create_videofactory_project`, `generate_video_storyboard`, `query_marketplace_database`.
- **VideoFactory (AIEV) Bridge & Automation**:
  - `afflite make-video <product_id>` command to create ready-to-render VideoFactory folders with `meta.json`, `index.html` (HyperFrames), and `transcript_tts.txt`.
  - `afflite video-projects` command to inspect all local video project statuses.

## [0.1.0] - 2026-08-22

### Added
- **Multi-Platform Search & Clustering Engine**:
  - Unified search orchestrator across Shopee and TikTok Shop.
  - Price tier classification (`Budget`, `Mid-Range / Impulse Sweetspot`, `High-Ticket / Premium`).
  - Algorithm-driven **Affiliate Win Score** (0 - 10).
- **Merchant Credibility & Health Auditor**:
  - Full seller audit for Shopee Mall and TikTok Shop merchants.
  - Metrics: Rating star, on-time dispatch rate, cancellation rate, customer service response time, operational age, and voucher extraction.
  - Calculated **Seller Health Score** (0 - 100).
- **Deep PDP & SKU Variant Extraction**:
  - Bypasses anti-bot mechanisms via native session automation.
  - Interactive extraction of full SKU options from TikTok Shop *"Select options"* drawer and Shopee product pages.
  - Automatic curation of 10+ high-impact seed reviews with media, sentiment, pain point, and objection tags.
- **AI Video Generation & Prompt Engine**:
  - Automated 6-scene video storyboard generation (PAS & AIDA frameworks).
  - Video prompt generator ready for Google Flow (Veo 3.1) and Vietnamese OmniVoice / TTS pipelines.
  - VideoFactory / HyperFrames project generator with complete `meta.json`, `index.html`, and audio transcripts.
- **Relational SQLite Database**:
  - Normalized tables: `products`, `product_variants`, `product_specifications`, `product_media`, `product_reviews`, `ai_marketing_insights`, `shops`, `shop_rating_analytics`, `shop_vouchers`, `search_sessions`, `search_results`.
  - WAL mode and foreign key integrity enabled by default.
- **Unified Command-Line Interface (`afflite`)**:
  - `afflite search [all|shopee|tiktok] <query>`
  - `afflite seller [shopee|tiktok] <shop>`
  - `afflite product <url>`
  - `afflite pipeline [all|shopee|tiktok] <idea>`
  - `afflite video-prompt <product_id>`
  - `afflite make-video <product_id>`
  - `afflite video-projects`
  - `afflite report`
  - `afflite export <product_id> [--format json|md]`
- **Full Unit Test Suite**:
  - 16 comprehensive unit tests covering search, seller audit, product extraction, video prompts, and database persistence.
