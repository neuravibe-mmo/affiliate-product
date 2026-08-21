# 🚀 AffLite — Multi-Platform Affiliate E-Commerce Intelligence

[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests](https://img.shields.io/badge/tests-16%20passed-brightgreen.svg)]()
[![Platform](https://img.shields.io/badge/ecommerce-Shopee%20%7C%20TikTok%20Shop-orange.svg)]()

**AffLite** is an agentic, multi-platform affiliate e-commerce intelligence orchestrator designed for **Shopee** and **TikTok Shop**. It automates winning product discovery, merchant credibility auditing, deep PDP/SKU extraction, seed review curation, and generates production-ready 45s AI video storyboards for **Google Flow (Veo 3.1)** and **VideoFactory**.

---

## 🏗 Architecture Overview

```mermaid
graph TD
    User([User / AI Agent]) --> CLI[AffLite CLI Orchestrator]
    
    subgraph Core Engines
        CLI --> Shopee[Shopee Research Suite]
        CLI --> TikTok[TikTok Shop Suite]
    end
    
    subgraph Data Processing & Scoring
        Shopee --> SearchRank[Search & Ranker]
        TikTok --> SearchRank
        Shopee --> MerchantAudit[Merchant Credibility Auditor]
        TikTok --> MerchantAudit
        Shopee --> PDPExtract[Deep PDP & SKU Drawer Extractor]
        TikTok --> PDPExtract
    end
    
    subgraph Storage & Video Generation
        SearchRank --> SQLite[(SQLite products.db)]
        MerchantAudit --> SQLite
        PDPExtract --> SQLite
        SQLite --> VideoGen[AI Video Storyboard & Prompt Engine]
        VideoGen --> VideoFactory[VideoFactory / HyperFrames Project]
        VideoGen --> Veo[Google Flow Veo 3.1 & OmniVoice TTS]
    end
```

---

## ✨ Key Features

1. **Multi-Platform Search & Clustering**:
   - Searches Shopee and TikTok Shop simultaneously.
   - Intelligent keyword and hashtag expansion.
   - Price clustering into *Budget (<150k/200k)*, *Impulse Sweetspot (150k-500k)*, and *High-Ticket/Premium (>500k)*.
   - Algorithmic **Affiliate Win Score** (0 - 10) calculating sales volume, rating, price impulse viability, and official status.

2. **Merchant Credibility Audit**:
   - Audits Shopee Mall & TikTok Shop merchants.
   - Tracks on-time dispatch rate, seller cancellation rate, customer service response speed, and shop vouchers.
   - Computes a comprehensive **Seller Health Score** (0 - 100).

3. **Deep PDP & SKU Options Extraction**:
   - Extracts complete variation matrices via the *"Select options"* drawer.
   - Curates 10-15 high-impact seed reviews containing media (videos/photos).
   - Tags pain points, objections, and seller attitude for conversion copywriting.

4. **AI Video Prompt & VideoFactory Bridge**:
   - Automatically synthesizes product intelligence into 6-scene structured video scripts (PAS / AIDA frameworks).
   - Generates photorealistic visual prompts optimized for **Google Flow (Veo 3.1)**.
   - Outputs complete **VideoFactory** bundles with `meta.json`, `index.html`, and audio transcripts.

5. **Portable SQLite Database**:
   - Fully normalized relational schema with WAL mode and foreign key integrity.
   - Environment-variable configurable (`AFFLITE_DB_PATH`).

---

## 📦 Installation

```bash
# Clone the repository
git clone https://github.com/tody-agent/afflite.git
cd afflite

# Install in editable mode
pip install -e .
```

---

## 💻 CLI Quickstart

The unified `afflite` CLI provides one command for all affiliate research tasks:

### 1. Multi-Platform Search & Discovery
```bash
# Search across all supported platforms
afflite search all "chuột công thái học"

# Search Shopee only
afflite search shopee "bàn phím cơ không dây"

# Search TikTok Shop only
afflite search tiktok "đèn quay tiktok"
```

### 2. Merchant Credibility Audit
```bash
# Audit a Shopee seller
afflite seller shopee "Ugreen Official Mall"

# Audit a TikTok Shop merchant
afflite seller tiktok "Photoolex Official Store"
```

### 3. Deep Product Extraction
```bash
# Extract deep PDP specs and SKU variations (auto-detects platform)
afflite product "https://shopee.vn/product-url"
afflite product "https://www.tiktok.com/view/product/1729463065317050819"
```

### 4. End-to-End Pipeline
```bash
# Run complete discovery, seller audit, and product extraction from a seed idea
afflite pipeline all "phụ kiện setup góc làm việc"
```

### 5. AI Video Storyboard & Prompts
```bash
# Generate 45s AI video storyboard and Veo 3.1 visual prompts
afflite video-prompt "shopee_ugreen_mouse_44426785177"

# Build complete VideoFactory project folder
afflite make-video "tiktok_prod_1729463065317050819"

# List generated VideoFactory projects
afflite video-projects
```

### 6. Intelligence Reports
```bash
# Display summary report of all analyzed products in SQLite
afflite report

# Export product intelligence as JSON or Markdown
afflite export "shopee_ugreen_mouse_44426785177" --format md
```

---

## 🐍 Python API Usage

```python
from afflite import (
    run_shopee_search,
    run_shopee_seller,
    run_shopee_product,
    run_tiktok_search,
    run_tiktok_seller,
    run_tiktok_product,
    generate_video_prompt_package,
    get_connection
)

# 1. Search winning products
results = run_tiktok_search("đèn rgb mini nam châm")
print(f"Found {results['total_found']} candidate products")

# 2. Extract deep product data
product_data = run_tiktok_product("https://www.tiktok.com/view/product/1729463065317050819")
print(f"Extracted: {product_data['product_name']} (Win Score: {product_data['win_potential_score']}/10)")

# 3. Generate 6-scene AI video storyboard
video_package = generate_video_prompt_package(product_data["product_id"])
for scene in video_package["storyboard_scenes"]:
    print(f"Scene {scene['scene_num']} [{scene['duration']}]: {scene['voiceover_vi']}")
```

---

## 🗄 Database Schema

The local SQLite database (`data/products.db`) contains the following relational tables:

| Table | Description |
|---|---|
| `products` | Core product details, pricing, discount, rating, sales, and win score |
| `product_variants` | SKU names, colors, connectivity, power type, prices, and stock status |
| `product_specifications` | Technical specifications, categories, and highlight flags |
| `product_media` | Media catalog with image/video URLs, aspect ratios, and local paths |
| `product_reviews` | Curated seed reviews with media, sentiment, pain points, and AI usefulness |
| `ai_marketing_insights` | Target audience, hooks (drama, curiosity, social proof), PAS/AIDA scripts |
| `shops` | Seller metrics, rating stars, response rates, operational age, and health score |
| `shop_vouchers` | Vouchers, discount amounts, minimum spend, and expiry |
| `search_sessions` | Query sessions and expanded keywords |
| `search_results` | Search result items with price tiers and win scores |

---

## 🧪 Testing

Run the full automated test suite:

```bash
python3 -m unittest discover tests
```

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
