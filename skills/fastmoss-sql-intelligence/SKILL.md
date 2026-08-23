---
name: fastmoss-sql-intelligence
description: Query, extract, and cross-reference e-commerce intelligence across dedicated SQLite databases (products.db for native Shopee/TikTok + fastmoss_products, category trends, hashtags, MCNs, AI videos) with ready-to-use SQL recipes and CLI shortcuts.
---

# 🧠 FastMoss & Affiliate SQL Data Intelligence Master (`fastmoss-sql-intelligence`)
*Thuộc Plugin: **`afflite-master-connector`***

## 1. Tổng Quan

**`fastmoss-sql-intelligence`** là kỹ năng chuyên sâu hướng dẫn AI Agent và người dùng truy vấn, phân tích và trích xuất dữ liệu đa chiều từ hệ thống cơ sở dữ liệu SQLite đã được **bóc tách độc lập hoàn toàn**:

1. **`data/products.db` (Kho E-Commerce Gốc - Zero Clutter)**: 11 Bảng chứa dữ liệu thuần túy Shopee & TikTok Shop (PDP Specs, SKU Variants, 10+ Seed Reviews chân thực, Gian hàng Mall, Search Sessions & Results).
2. **`data/fastmoss_products.db` (Tình Báo Sản Phẩm FastMoss)**: 7 Bảng chuyên dụng lưu trữ Hotlist trending snapshots, Top video đối thủ (28d sales & ROAS), phân bổ KOC, thị phần SKU và đồ thị sản phẩm liên quan.
3. **`data/fastmoss_category_trends.db` (Xu Hướng Ngành Hàng & Hashtags)**: 5 Bảng chứa 500 Ngành hàng xu hướng (~353M views), 500 Thẻ Hashtags (~9.6B views), Market Pulse & Marketing Strategy.
4. **`data/fastmoss_mcn_agencies.db` (Mạng Lưới Creator & MCN Agency)**: 3 Bảng chứa 300 MCN & Creator Agencies TikTok Shop (~20.89 Nghìn Tỷ VNĐ GMV, 40,840 KOCs).
5. **`data/fastmoss_ai_videos.db` (Top Video AI Hàng Đầu)**: 5 Bảng lưu trữ video AI TMĐT, kịch bản 6 cảnh CRO và câu lệnh sinh video AI.

---

## 🏛️ 2. Bản Đồ Cơ Sở Dữ Liệu & Vị Trí

```
/Volumes/Agency/Products/data/
├── products.db                   # 11 Bảng: Dữ liệu Shopee / TikTok Shop gốc & Seed Reviews
├── fastmoss_products.db          # 7 Bảng: Hotlist, Benchmark Videos, Viability, SKU Shares, Related Graph
├── fastmoss_category_trends.db   # 5 Bảng: Category Trends, Hashtag Topic Insights, Market Pulse
├── fastmoss_mcn_agencies.db      # 3 Bảng: MCN Agency Leaderboards & Talent Networks
└── fastmoss_ai_videos.db         # 5 Bảng: Top AI Videos, Prompt Patterns & Snapshots
```

Tất cả cơ sở dữ liệu đều được thiết lập chuẩn **`PRAGMA journal_mode = WAL;`** và **`PRAGMA busy_timeout = 30000;`** để hỗ trợ ghi/đọc đồng thời an toàn tuyệt đối.

---

## 🎯 3. Công Thức Truy Vấn Mẫu (SQL Recipes)

### 📌 Recipe 1: Trích xuất Top Sản Phẩm Hot Nhất Từ Hotlist FastMoss
```bash
sqlite3 data/fastmoss_products.db "
SELECT rank_position AS Hang, product_name AS San_Pham, 
       category AS Nganh, commission_rate || '%' AS Hoa_Hong,
       ROUND(gmv_28d / 1000000.0, 0) || ' Tr ₫' AS GMV_28d,
       win_score AS Win_Score
FROM fastmoss_hotlist_snapshots
WHERE session_id = (SELECT session_id FROM fastmoss_hotlist_snapshots ORDER BY id DESC LIMIT 1)
ORDER BY rank_position ASC
LIMIT 10;
"
```

### 📌 Recipe 2: Lấy Video Đối Thủ Có ROAS Cao Nhất Để Nhân Bản Hook
```bash
sqlite3 data/fastmoss_products.db "
SELECT author_name AS KOC, roas_28d AS ROAS, sales_count_28d AS Don_28d, 
       ROUND(revenue_28d / 1000000.0, 1) || ' Tr ₫' AS Doanh_Thu,
       ai_hook_analysis AS Cong_Thuc_Hook
FROM fastmoss_benchmark_videos
WHERE roas_28d >= 5.0
ORDER BY roas_28d DESC;
"
```

### 📌 Recipe 3: Trích xuất Top 10 Ngành Hàng Đang Tăng Trưởng Nhanh Nhất
```bash
sqlite3 data/fastmoss_category_trends.db "
SELECT latest_rank AS Hang, category_name AS Nganh_Hang, 
       ROUND(latest_heat_index, 0) AS Do_Nong, 
       PRINTF('%,d', latest_impressions) AS Luot_Hien_Thi
FROM category_trend_analytics
ORDER BY latest_rank ASC
LIMIT 10;
"
```

### 📌 Recipe 4: Tìm Thẻ Hashtag Đại Dương Xanh (Tỷ lệ Views / Video Cao Nhất)
```bash
sqlite3 data/fastmoss_category_trends.db "
SELECT latest_rank AS Hang, tag_name AS The_Hashtag,
       growth_status AS Trang_Thai,
       PRINTF('%,d', latest_views) AS Tong_Views,
       ROUND((latest_views * 1.0) / MAX(1, latest_video_count), 0) AS Views_Moi_Video
FROM hashtag_trend_analytics
WHERE growth_status IN ('EXPLODING', 'HIGH_GROWTH')
ORDER BY (latest_views * 1.0 / MAX(1, latest_video_count)) DESC
LIMIT 10;
"
```

### 📌 Recipe 5: Tìm MCN Hàng Đầu Theo Doanh Số GMV 28 Ngày
```bash
sqlite3 data/fastmoss_mcn_agencies.db "
SELECT latest_rank AS Hang, mcn_name AS Agency,
       PRINTF('%,d', latest_creator_count) AS So_KOCs,
       ROUND(latest_gmv_28d / 1000000000.0, 1) || ' Tỷ VNĐ' AS GMV_28d
FROM mcn_analytics
WHERE tier_level = 'TIER_1_MEGA'
ORDER BY latest_gmv_28d DESC
LIMIT 10;
"
```

---

## 💻 4. Các Lệnh CLI Khai Thác Nhanh

```bash
# 1. Xem báo cáo sản phẩm hot từ FastMoss:
afflite hotlist --report-only

# 2. Xem các video đối thủ và công thức hook:
afflite videos "1736384311671555227"

# 3. Thẩm định sản phẩm Win (Tự động nhận diện có/không có FastMoss):
afflite validate "1736384311671555227"

# 4. Xem báo cáo tổng hợp phân tầng Native & FastMoss:
afflite report
```

---

## 🛠️ 5. Gọi Qua MCP Tool (Từ Antigravity, Claude, Codex)

```json
{
  "name": "query_marketplace_database",
  "arguments": {
    "database": "fastmoss_products.db",
    "query_type": "hotlist_products",
    "limit": 10
  }
}
```
