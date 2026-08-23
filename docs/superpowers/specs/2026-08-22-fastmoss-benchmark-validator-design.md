# Design Specification: FastMoss Benchmark & Affiliate Winning Validator (`fastmoss-benchmark` & `aff-winning-validator`)

## 1. Overview
Hệ thống bổ sung 2 kỹ năng chuyên sâu để nâng cấp chu trình nghiên cứu sản phẩm tiếp thị liên kết:
1. **`fastmoss-benchmark`**: Trích xuất dữ liệu đa chiều từ FastMoss gồm: Kho video bán hàng doanh thu cao (28 ngày, Ad Spend, ROAS, Views, URL), phân tích lưu lượng trả phí vs tự nhiên, bản đồ độc quyền nhà bán & phân bố KOC, phân tích mẫu mã SKU bán chạy nhất, và mạng lưới sản phẩm liên quan.
2. **`aff-winning-validator`**: Bộ não đánh giá và đối chứng chéo 3 nguồn (Shopee + TikTok Shop + FastMoss) để tính toán **Affiliate Win Index**, phát hiện cơ hội đại dương xanh (Blue Ocean) vs bão hòa, chọn chính xác SKU bán chạy nhất và chuyển giao mẫu kịch bản video đối thủ vào **VideoFactory (AIEV)**.

---

## 2. Cấu Trúc Bảng Dữ Liệu SQLite (`products.db`)

### 1. `product_benchmark_videos`
* `id` (INTEGER PRIMARY KEY)
* `product_id` (TEXT)
* `video_id` (TEXT)
* `video_url` (TEXT)
* `author_name` (TEXT)
* `author_followers` (INTEGER)
* `sales_count_28d` (INTEGER)
* `revenue_28d` (REAL)
* `ad_spend_28d` (REAL)
* `roas_28d` (REAL)
* `play_count` (INTEGER)
* `like_count` (INTEGER)
* `comment_count` (INTEGER)
* `engagement_rate` (REAL)
* `published_at` (TEXT)
* `ai_hook_analysis` (TEXT)

### 2. `product_affiliate_viability`
* `product_id` (TEXT PRIMARY KEY)
* `is_seller_self_selling` (BOOLEAN)
* `self_selling_revenue_share` (REAL)
* `top_koc_concentration_ratio` (REAL)
* `total_commercial_creators` (INTEGER)
* `longtail_creators_count` (INTEGER)
* `affiliate_opportunity_level` (TEXT: "RẤT CAO" | "TRUNG BÌNH" | "KHÓ CẠNH TRANH" | "KHÔNG NÊN LÀM")
* `opportunity_score` (INTEGER: 0-100)
* `verdict_reason` (TEXT)

### 3. `product_sku_analytics`
* `id` (INTEGER PRIMARY KEY)
* `product_id` (TEXT)
* `sku_id` (TEXT)
* `sku_name` (TEXT)
* `price` (REAL)
* `stock` (INTEGER)
* `sales_volume_share` (REAL)
* `is_best_seller` (BOOLEAN)

### 4. `product_related_graph`
* `id` (INTEGER PRIMARY KEY)
* `target_product_id` (TEXT)
* `related_product_id` (TEXT)
* `related_product_name` (TEXT)
* `category` (TEXT)
* `price` (REAL)
* `correlation_score` (REAL)

---

## 3. Thuật Toán Chấm Điểm Winning Product & Cơ Hội Affiliate

```
Affiliate Win Score = (Sales_Velocity * 0.25)
                    + (Commission_Yield * 0.20)
                    + (Ad_ROAS_Health * 0.15)
                    + (SKU_Clarity * 0.10)
                    + (Creator_Dispersion_Bonus * 0.15)
                    - (Self_Selling_Dominance_Penalty * 0.15)
```

---

## 4. Tích Hợp Vào VideoFactory Bridge
* Tự động lấy **SKU Best-Seller #1** làm hình ảnh xuất hiện đầu tiên trong VideoFactory `meta.json`.
* Trích xuất các **Hook thành công nhất** từ Top Benchmark Videos để làm gợi ý cho AI Copywriter và VieNeu-TTS.
