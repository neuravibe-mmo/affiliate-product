# 🗄 Cơ Sở Dữ Liệu SQLite & Hướng Dẫn Lập Trình Python API

> **Database Files Architecture**:  
> - `data/products.db` (11 bảng): Kho sản phẩm, biến thể SKU, shop và reviews Shopee / TikTok Shop.  
> - `data/tiktok_creators.db` (5 bảng): Bảng xếp hạng, hồ sơ 7 chiều KOC, metrics 28 ngày, shoppable videos, viral hooks.  
> - `data/fastmoss_products.db` (7 bảng): Video đối thủ, Ads spend, ROAS, thị phần SKU, Hotlist sản phẩm.  
> - `data/fastmoss_category_trends.db` (2 bảng): Xu hướng tăng trưởng ngành hàng và chỉ số nhiệt.  
> - `data/fastmoss_mcn_agencies.db` (2 bảng): Bảng xếp hạng MCN & Creator Networks.  
> - `data/fastmoss_ai_videos.db` (3 bảng): Kho video AI bán chạy, công thức prompt và thumbnail.  
> - `data/verified_creator_intelligence.db` (7 bảng): Dữ liệu video KOC đã xác minh (Provenance, Media Artifacts, Transcripts, CRO Scenes).  
> **Chế độ**: SQLite 3 với `PRAGMA foreign_keys = ON;`, `PRAGMA journal_mode = WAL;` và `PRAGMA busy_timeout = 30000;`.

---

## 📊 1. Sơ Đồ CSDL E-Commerce (`data/products.db`)

```mermaid
erDiagram
    products ||--o{ product_variants : "has variants"
    products ||--o{ product_specifications : "has specs"
    products ||--o{ product_reviews : "has seed reviews"
    products ||--o{ product_media : "has media"
    products ||--o| ai_marketing_insights : "has insights"
    shops ||--o{ products : "sells"
    shops ||--o{ shop_vouchers : "offers"
    search_sessions ||--o{ search_results : "contains"

    products {
        string id PK
        string platform "Shopee | TikTokShop"
        string shop_id FK
        string product_name
        float sale_price_min
        float sale_price_max
        int total_sold
        float rating_score
        float win_potential_score
    }

    product_variants {
        int id PK
        string product_id FK
        string sku_name
        string color
        string power_type
        float price
        string stock_status
    }

    product_reviews {
        int id PK
        string product_id FK
        string username
        int rating
        string review_text
        string media_type "video | image | none"
        string pain_point_tag
        float ai_usefulness_score
    }

    shops {
        string shop_id PK
        string shop_name
        string username
        float rating_star
        int follower_count
        float seller_health_score
    }
```

---

## 🌟 2. Sơ Đồ CSDL TikTok Creator Intelligence (`data/tiktok_creators.db`)

```mermaid
erDiagram
    tiktok_creators ||--o| tiktok_creator_metrics : "has metrics (1:1)"
    tiktok_creators ||--o{ tiktok_creator_videos : "publishes (1:N)"
    tiktok_creators ||--o{ tiktok_creator_rankings : "ranked in (1:N)"
    tiktok_creator_sessions ||--o{ tiktok_creator_rankings : "captures (1:N)"

    tiktok_creators {
        string cid PK "Creator CID (e.g. cid_vn_cr_001)"
        string creator_id "Platform creator ID"
        string handle "Handle (e.g. @beautyqueen.vn)"
        string nickname "Display Name"
        string avatar_url "Avatar CDN URL"
        string region "Default VN"
        string bio "Creator Biography"
        int verified_status "0: Unverified, 1: Verified Blue Tick"
        json main_categories "JSON array of categories"
        int followers "Follower count"
        int following_count "Following count"
        int likes_count "Total video likes"
        int video_count "Total video count"
        int live_count "Total live count"
        string mcn_name "Affiliated MCN / Agency"
        json contact_info "JSON object {email, zalo}"
        timestamp created_at
        timestamp updated_at
    }

    tiktok_creator_metrics {
        string cid PK, FK "References tiktok_creators(cid)"
        string sales_tier "Diamond | Gold | Silver | Bronze"
        float avg_gmv_per_live "Average GMV per livestream (VND)"
        float avg_gmv_per_video "Average GMV per shoppable video (VND)"
        float total_gmv_28d "Total 28-day GMV (VND)"
        int total_units_sold_28d "Total 28-day units sold"
        float engagement_rate "Average engagement rate %"
        json audience_gender_ratio "JSON: {female: 82.0, male: 18.0}"
        string audience_top_age "Top age cohort (e.g. 18-24)"
        json audience_top_cities "JSON array of top cities"
        float collaboration_index "Score 0-100"
        float health_score "Score 0-100"
        float price_range_min "Min product price (VND)"
        float price_range_max "Max product price (VND)"
        float commission_rate_avg "Average commission %"
        timestamp updated_at
    }

    tiktok_creator_videos {
        string video_id PK "Unique video ID"
        string cid FK "References tiktok_creators(cid)"
        string video_url "TikTok video URL"
        string title "Video caption / title"
        string cover_url "Cover image URL"
        string local_thumbnail_path "Local asset path"
        int duration_seconds "Video duration in seconds"
        string published_at "ISO publication date"
        int play_count "View count"
        int like_count "Like count"
        int comment_count "Comment count"
        int share_count "Share count"
        float estimated_sales_vnd "Estimated revenue (VND)"
        int estimated_units_sold "Estimated units sold"
        string linked_product_id "Affiliate product ID"
        string linked_product_name "Affiliate product name"
        float linked_product_price "Affiliate product price (VND)"
        string ai_hook_pattern "Extracted viral hook formula"
        timestamp created_at
        timestamp updated_at
    }

    tiktok_creator_rankings {
        int id PK "Auto-increment ID"
        string session_id "Crawl session ID"
        string rank_type "best-selling | fast-growth | popular-content | productive | top-collaborator"
        string industry "all | beauty | electronics | fashion | food | lifestyle | mom_babies | personal_care_health"
        string period "day | week | month | 28d"
        string rank_date "Snapshot date"
        int rank_position "Position on leaderboard"
        string creator_cid FK "References tiktok_creators(cid)"
        string creator_name "Display Name"
        string handle "Handle (@username)"
        string avatar_url "Avatar CDN URL"
        int followers "Follower count"
        float sales_gmv_vnd "GMV generated in timeframe (VND)"
        float growth_rate "Growth percentage %"
        string top_category "Primary category"
        json main_categories "JSON array of categories"
        timestamp created_at
        json raw_json "Full raw JSON payload"
    }

    tiktok_creator_sessions {
        string session_id PK "Unique session UUID"
        string action_type "RANKINGS_CRAWL | CREATOR_SEARCH | CREATOR_DETAIL | CREATOR_VIDEOS"
        json filters "Query filters payload"
        int items_count "Number of items processed"
        string status "COMPLETED | FAILED"
        timestamp started_at
        timestamp ended_at
    }
```

---

## 📈 3. Sơ Đồ CSDL FastMoss & Trend Intelligence

### A. `data/fastmoss_products.db`
* `fastmoss_products`: Thông tin sản phẩm tổng quan (doanh thu 28 ngày, hoa hồng, win score, category).
* `fastmoss_hotlist_snapshots`: Snapshot lịch sử thứ hạng Hotlist theo từng phiên crawl.
* `fastmoss_benchmark_videos`: Top video có doanh số cao nhất (Ad spend, ROAS, views, viral hook analysis).
* `fastmoss_affiliate_viability`: Đánh giá tỷ lệ tự bán của Shop vs tỷ lệ phân phối qua KOC Affiliate.
* `fastmoss_sku_analytics`: Phân bổ doanh số và doanh thu chi tiết theo từng SKU biến thể.
* `fastmoss_related_graph`: Ma trận sản phẩm liên quan và điểm tương đồng thị hiếu người mua.

### B. `data/fastmoss_category_trends.db`
* `category_trends`: Danh mục ngành hàng, GMV 28 ngày, tỷ lệ tăng trưởng và chỉ số nhiệt.

### C. `data/fastmoss_mcn_agencies.db`
* `mcn_analytics`: Bảng xếp hạng MCN Agency, số lượng Creator trực thuộc, tổng GMV 28 ngày và phân hạng Tier.

### D. `data/fastmoss_ai_videos.db`
* `ai_videos`: Kho video AI hàng đầu, prompt kịch bản, visual tags và thumbnail assets.

---

## 🐍 4. Hướng Dẫn Lập Trình Python API (Code Examples)

### A. Kết Nối & Truy Vấn Bảng Xếp Hạng TikTok Creator
```python
from afflite.tiktok_creators_db import get_creators_connection, query_creator_rankings

# 1. Truy vấn trực tiếp qua hàm helper
rankings = query_creator_rankings(
    rank_type="best-selling",
    industry="beauty",
    period="week",
    limit=5
)

for r in rankings:
    print(f"Top {r['rank_position']}: {r['creator_name']} ({r['handle']}) - GMV: {r['sales_gmv_vnd']:,.0f} đ")

# 2. Truy vấn trực tiếp bằng SQL Connection
conn = get_creators_connection()
cursor = conn.cursor()
cursor.execute("""
    SELECT c.handle, c.nickname, m.sales_tier, m.total_gmv_28d, m.health_score, m.collaboration_index
    FROM tiktok_creators c
    JOIN tiktok_creator_metrics m ON c.cid = m.cid
    WHERE m.health_score >= 90.0
    ORDER BY m.total_gmv_28d DESC
    LIMIT 5;
""")
for row in cursor.fetchall():
    print(f"[{row['sales_tier']}] {row['nickname']} (@{row['handle']}) - 28d GMV: {row['total_gmv_28d']:,.0f} đ | Health: {row['health_score']}/100")
conn.close()
```

---

### B. Tìm Kiếm Creator, Bóc Tách Hồ Sơ & Video Bán Chạy
```python
from afflite.tiktok_creator_crawler import (
    search_tiktok_creators,
    get_tiktok_creator_detail,
    get_tiktok_creator_videos,
)

# 1. Tìm kiếm Creator theo từ khóa ngành hàng
results = search_tiktok_creators("skincare da dầu", industry="beauty", limit=5)
print(f"Tìm thấy {len(results)} nhà sáng tạo phù hợp.")

# 2. Bóc tách hồ sơ chi tiết 7 chiều
profile = get_tiktok_creator_detail("cid_vn_cr_001")
metrics = profile.get("metrics", {})
print(f"Creator: {profile['nickname']} - Hạng: {metrics.get('sales_tier')}")
print(f"Doanh thu 28 ngày: {metrics.get('total_gmv_28d'):,.0f} VND")
print(f"Cơ cấu giới tính fan: {metrics.get('audience_gender_ratio')}")

# 3. Lấy danh sách video gắn giỏ hàng & công thức Hook
videos = get_tiktok_creator_videos("cid_vn_cr_001", limit=3)
for v in videos:
    print(f"- Video: {v['title']} ({v['play_count']:,} views)")
    print(f"  Hook: {v['ai_hook_pattern']}")
```

---

### C. Tạo Kịch Bản Video 6 Cảnh CRO Kế Thừa Viral Hook
```python
from afflite.video_prompts import generate_creator_hook_video_storyboard

# Tự động tạo Storyboard 6 cảnh chuẩn VideoFactory dựa trên Hook bán chạy của Creator
storyboard = generate_creator_hook_video_storyboard(
    cid_or_handle="cid_vn_cr_001",
    custom_product_name="Serum Centella B5 Rau Má Phục Hồi Da"
)

print(f"Creator: {storyboard['creator']['handle']} | Phân loại: {storyboard['hook_intelligence']['provenance']}")
print(f"Tổng số cảnh: {len(storyboard['storyboard_scenes'])}")
for scene in storyboard["storyboard_scenes"]:
    print(f"Scene {scene['scene_number']} ({scene['role']}): {scene['visual_hook']}")
```

---

### D. Truy Vấn CSDL Tổng Quát An Toàn (Safe Connection Pool)
```python
from afflite.db import get_connection

with get_connection("fastmoss_products.db") as conn:
    top_products = conn.execute("""
        SELECT product_name, shop_name, gmv_28d, commission_rate, win_score
        FROM fastmoss_products
        WHERE win_score >= 80.0
        ORDER BY gmv_28d DESC
        LIMIT 5
    """).fetchall()
    for p in top_products:
        print(f"Product: {p['product_name']} | 28d GMV: {p['gmv_28d']:,.0f} đ | Commission: {p['commission_rate']}%")
```


