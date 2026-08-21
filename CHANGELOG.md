# Changelog

All notable changes to **AffLite** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
