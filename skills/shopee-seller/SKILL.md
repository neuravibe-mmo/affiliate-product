---
name: shopee-seller
description: Use when analyzing Shopee sellers/shops, extracting store metrics, auditing shop rating pages, evaluating fulfillment reliability, tracking shop vouchers, calculating AI Seller Health Score, and linking with shopee-product in SQLite.
---

# 🏪 Shopee Seller & Store Intelligence (`shopee-seller`)
*Thuộc Plugin: **`shopee-research`***

## Overview

**`shopee-seller`** là kỹ năng chuyên sâu để nghiên cứu và thẩm định chất lượng các **Gian hàng / Nhà bán hàng trên Shopee** (Shopee Mall, Shop Yêu Thích+):
1. **Store Profile Audit**: Trích xuất toàn bộ chỉ số vận hành của Shop: Số lượng Follower, Số lượng sản phẩm đang bán, Đánh giá trung bình sao (4.x/5.0), Tỷ lệ phản hồi chat & tốc độ trả lời khách hàng, Thời gian hoạt động (năm tham gia).
2. **Shop Health Score (Chỉ số Sức khỏe Gian hàng)**: Thuật toán chấm điểm độ tin cậy của Shop từ 0 đến 100 điểm dựa trên 4 trụ cột: Chất lượng đánh giá (35đ), Dịch vụ CSKH (25đ), Danh hiệu Mall/Yêu thích (20đ), và Quy mô gian hàng (20đ).
3. **Voucher & Khuyến Mãi**: Bóc tách danh sách mã giảm giá, voucher độc quyền của shop để đưa vào lời kêu gọi hành động (CTA) trong video tiếp thị liên kết.
4. **Top Best-Sellers**: Thống kê danh sách các sản phẩm bán chạy nhất của gian hàng để tìm kiếm cơ hội bán kèm (Cross-sell / Bundle).
5. **Lưu trữ Cấu trúc SQLite**: Lưu trực tiếp vào các bảng `shops`, `shop_vouchers`, `shop_rating_analytics` trong database `products.db`.

---

## 🎯 Khi Nào Sử Dụng (Triggers)

* Khi người dùng yêu cầu: *"Research shop này trên Shopee", "Đánh giá gian hàng Ugreen có uy tín không", "Xem shop này có voucher gì và sản phẩm nào bán chạy nhất"*.
* Khi vừa chạy `shopee-search` và cần thẩm định độ uy tín của các gian hàng đứng đầu kết quả tìm kiếm trước khi chọn làm tiếp thị liên kết.
* Khi cần kiểm tra thông tin bảo hành, độ tin cậy để bổ sung vào kịch bản review.

---

## 🏗️ Quy Trình Thẩm Định 3 Bước

```mermaid
flowchart TD
    A[Shop URL / Shop ID / Username] --> B[1. Store Metrics Extraction\nFollowers + Rating + Response Rate + Vouchers]
    B --> C[2. AI Seller Health Calculation\nThang điểm 100 theo 4 trụ cột uy tín]
    C --> D[3. Persist to SQLite & Link to Products\nLưu shops & shop_vouchers]
```

### Bước 1: Trích xuất chỉ số gian hàng
```bash
python3 ~/.gemini/config/plugins/shopee-research/skills/shopee-seller/scripts/seller_auditor.py
```

### Bước 2: Bảng Tiêu Chí Điểm Sức Khỏe Shop (AI Health Score / 100)

| Trụ cột đánh giá | Trọng số | Tiêu chí đạt điểm tối đa |
|:---|:---:|:---|
| **Chất lượng đánh giá (Rating Satisfaction)** | **35 điểm** | Điểm sao >= 4.9★ và tỷ lệ đánh giá tốt > 95%. |
| **Dịch vụ khách hàng (Customer Service)** | **25 điểm** | Tỷ lệ phản hồi chat >= 98%, trả lời "trong vài phút". |
| **Danh hiệu gian hàng (Shop Prestige)** | **20 điểm** | Gian hàng chính hãng Shopee Mall (20đ) hoặc Shop Yêu Thích+ (15đ). |
| **Quy mô & Thâm niên (Longevity & Scale)** | **20 điểm** | Hoạt động >= 3 năm và lượng người theo dõi >= 100k followers. |

---

## 🗄️ Truy Vấn Dữ Liệu Gian Hàng Bằng SQL

```sql
-- Lấy top các gian hàng có điểm sức khỏe cao nhất:
SELECT shop_name, is_official_shop, follower_count, rating_star, response_rate, seller_health_score 
FROM shops 
ORDER BY seller_health_score DESC;

-- Lấy danh sách voucher giảm giá của shop để làm CTA video:
SELECT s.shop_name, v.voucher_code, v.discount_value, v.min_spend, v.max_discount 
FROM shop_vouchers v
JOIN shops s ON v.shop_id = s.shop_id;
```

---

## 🔗 Liên Kết Với Bộ Plugin
* **`shopee-search`**: Nhận danh sách shop từ kết quả tìm kiếm để lọc ra các Shop có Health Score >= 80đ.
* **`shopee-product`**: Liên kết sản phẩm đang phân tích với dữ liệu gian hàng trong bảng `shops`.
