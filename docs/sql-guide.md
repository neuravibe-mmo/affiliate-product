# 📊 Cẩm Nang Khai Thác Dữ Liệu SQL & Tình Báo Thị Trường E-Commerce (FastMoss, Shopee & TikTok Shop)

Tài liệu này cung cấp toàn bộ kiến trúc, lược đồ (Schema) và các **Công Thức Truy Vấn SQL (SQL Query Recipes)** để khai thác triệt để hệ thống cơ sở dữ liệu SQLite đã được phân tách độc lập hoàn toàn:

1. **`data/products.db`**: Kho dữ liệu sản phẩm e-commerce gốc (Shopee & TikTok Shop Organic Data).
2. **`data/fastmoss_products.db`**: Tình báo sản phẩm, hotlist trending, video đối thủ benchmark, phân bổ KOC và thị phần SKU từ FastMoss.
3. **`data/fastmoss_category_trends.db`**: 500 Ngành hàng xu hướng (~353M views), 500 Thẻ Hashtag Topics (~9.6B views), Market Pulse & Marketing Strategy.
4. **`data/fastmoss_mcn_agencies.db`**: 300 MCN Agency & Mạng lưới KOCs TikTok Shop (~20.89 Nghìn Tỷ VNĐ GMV, 40,840 KOCs).
5. **`data/fastmoss_ai_videos.db`**: Top Video AI TMĐT, kịch bản 6 cảnh CRO và câu lệnh sinh video AI.

---

## 🏛️ 1. Kiến Trúc 5 Cơ Sở Dữ Liệu SQLite Độc Lập

Hệ thống phân tách dữ liệu thành 5 cơ sở dữ liệu độc lập, 100% kích hoạt chế độ **WAL (Write-Ahead Logging)** và `PRAGMA busy_timeout = 30000`:

```
data/
├── products.db                   # [11 Bảng] Dữ liệu PDP Shopee/TikTok Shop, SKU Variants & Seed Reviews
├── fastmoss_products.db          # [7 Bảng] Hotlist Snapshots, Benchmark Videos, Viability, SKU Shares, Related Graph
├── fastmoss_category_trends.db   # [5 Bảng] 500 Danh mục xu hướng & 500 Thẻ Hashtag Topics, Market Pulse
├── fastmoss_mcn_agencies.db      # [3 Bảng] 300 MCN Agency & Mạng lưới KOCs TikTok Shop
└── fastmoss_ai_videos.db         # [5 Bảng] Top Video AI TMĐT, Kịch bản & Prompts
```

---

## 📑 2. Lược Đồ Chi Tiết Các Bảng Dữ Liệu (Schema)

### A. Cơ sở dữ liệu: `data/products.db` (Kho E-Commerce Gốc - Zero Clutter)
* **`products`**: Sản phẩm Shopee và TikTok Shop gốc (ID, Tên, Giá, Đánh giá, Lượt bán, Shop).
* **`product_variants`**: Danh sách biến thể SKU (Màu sắc, phân loại, giá bán).
* **`product_specifications`**: Thông số kỹ thuật chi tiết của sản phẩm.
* **`product_reviews`**: 10+ Đánh giá xã hội (Social Proof) có lọc từ khóa giải quyết nỗi đau và hình ảnh/video thực tế.
* **`ai_marketing_insights`**: Kịch bản PAS/AIDA, Target Audience, Hook ý tưởng cho AI Video.
* **`shops` & `shop_vouchers`**: Dữ liệu gian hàng và mã giảm giá.
* **`search_sessions` & `search_results`**: Lịch sử tìm kiếm và quét sản phẩm đa sàn.

---

### B. Cơ sở dữ liệu: `data/fastmoss_products.db` (Tình Báo Sản Phẩm FastMoss)
* **`fastmoss_products`**: Danh mục sản phẩm hotlist và sản phẩm được phân tích từ FastMoss.
* **`fastmoss_hotlist_snapshots`**: Ảnh chụp thứ hạng hotlist theo từng phiên cào.
* **`fastmoss_benchmark_videos`**: Video đối thủ có doanh thu cao nhất (Views, 28-day Sales, Ad Spend, ROAS, Hook).
* **`fastmoss_affiliate_viability`**: Tỷ lệ áp đảo doanh số giữa KOC Affiliate vs Shop tự bán.
* **`fastmoss_sku_analytics`**: Thị phần % phân bổ doanh số của từng biến thể SKU.
* **`fastmoss_related_graph`**: Đồ thị sản phẩm thường mua kèm (Cross-sell / Bundles).

---

### C. Cơ sở dữ liệu: `data/fastmoss_category_trends.db` (Xu Hướng Ngành & Hashtags)
* **`category_trend_analytics`**: 500 Ngành hàng xu hướng (Thứ hạng, Độ nóng `heat_index`, Lượt xem `impressions`, Trạng thái tăng trưởng `growth_trend`).
* **`category_trend_snapshots`**: Lịch sử chi tiết từng lần cào, sản phẩm quảng cáo chạy tốt nhất và ROAS đối thủ.
* **`hashtag_trend_analytics`**: 500 Thẻ Hashtags thịnh hành (Thứ hạng, Lượt xem, Số lượng video, Trạng thái `EXPLODING` / `HIGH_GROWTH`).
* **`hashtag_trend_snapshots`**: Dữ liệu chi tiết từng thẻ, KOC tiêu biểu và URL video thịnh hành.

---

### D. Cơ sở dữ liệu: `data/fastmoss_mcn_agencies.db` (Bảng Xếp Hạng MCN & Agency)
* **`mcn_analytics`**: 300 MCN Agency (Thứ hạng, Tên MCN, Phân hạng `TIER_1_MEGA` / `TIER_2_GROWTH`, Số KOC quản lý, Lượng Follower, Doanh số 28 ngày qua).
* **`mcn_snapshots`**: Dữ liệu ảnh chụp theo từng phiên, tỷ lệ video & livestream bán hàng.

---

## 🎯 3. Top Công Thức Truy Vấn SQL Giá Trị Cao (SQL Recipes)

### 📌 Recipe 1: Tìm Sản Phẩm Hotlist Có Hoa Hồng Cao & GMV Khủng
```sql
-- Database: data/fastmoss_products.db
SELECT rank_position AS Hang, product_name AS San_Pham, 
       category AS Nganh, commission_rate || '%' AS Hoa_Hong,
       ROUND(gmv_28d / 1000000.0, 0) || ' Tr ₫' AS GMV_28d,
       win_score AS Win_Score
FROM fastmoss_hotlist_snapshots
WHERE session_id = (SELECT session_id FROM fastmoss_hotlist_snapshots ORDER BY id DESC LIMIT 1)
ORDER BY gmv_28d DESC
LIMIT 10;
```

### 📌 Recipe 2: Tìm Video Đối Thủ Có ROAS > 5.0x Để Học Công Thức Hook
```sql
-- Database: data/fastmoss_products.db
SELECT author_name AS KOC, roas_28d AS ROAS, sales_count_28d AS Don_28d, 
       ROUND(revenue_28d / 1000000.0, 1) || ' Tr ₫' AS Doanh_Thu,
       ai_hook_analysis AS Cong_Thuc_Hook
FROM fastmoss_benchmark_videos
WHERE roas_28d >= 5.0
ORDER BY roas_28d DESC;
```

### 📌 Recipe 3: Tìm Top 10 Ngành Hàng Đang Bùng Nổ
```sql
-- Database: data/fastmoss_category_trends.db
SELECT 
    latest_rank AS Hang,
    category_name AS Nganh_Hang,
    growth_trend AS Xu_Huong,
    ROUND(latest_heat_index, 0) AS Do_Nong,
    PRINTF('%,d', latest_impressions) AS Luot_Hien_Thi
FROM category_trend_analytics
WHERE growth_trend = 'RAPID_GROWTH'
ORDER BY latest_rank ASC
LIMIT 10;
```
