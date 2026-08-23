---
name: shopee-search
description: Use when searching Shopee for product ideas, expanding search keywords, scraping and ranking search result listings, grouping products by price tiers, discovering top sellers, and filtering winning affiliate products into SQLite.
---

# 🔎 Shopee Product Search & Affiliate Discovery (`shopee-search`)
*Thuộc Plugin: **`shopee-research`***

## Overview

**`shopee-search`** là công cụ AI nghiên cứu thị trường và tìm kiếm sản phẩm tiềm năng trên **Shopee**:
1. **AI Keyword Expansion**: Từ 1 ý tưởng sản phẩm (seed idea), tự động phân tích và sinh ra 5-8 từ khóa tìm kiếm ngách có ý định mua hàng cao (High-intent buyer keywords).
2. **Shopee Search Automation**: Tự động hóa tìm kiếm trên trình duyệt Chrome, cuộn trang lấy danh sách sản phẩm theo bộ lọc Bán chạy nhất (`sortBy=sales`).
3. **Phân nhóm & Gom cụm (Clustering)**: Tự động gom nhóm sản phẩm theo phân khúc giá (*Budget <200k*, *Mid-Range 200k-600k*, *Premium >600k*) và nhóm tính năng (Bluetooth / Silent / Dọc).
4. **Chấm điểm Tiềm năng Affiliate (Affiliate Win Score)**: Thuật toán chấm điểm theo 4 trọng số: Lượt bán (35%) + Điểm đánh giá (25%) + Vùng giá Impulse Buy 150k-500k (20%) + Uy tín Shopee Mall (20%).
5. **Lưu trữ SQLite**: Lưu toàn bộ phiên tìm kiếm (`search_sessions`) và danh sách kết quả (`search_results`) vào file `products.db` để chuyển tiếp sang `shopee-product` cào chi tiết hoặc `affvideo` tạo video AI.

---

## 🎯 Khi Nào Sử Dụng (Triggers)

* Khi người dùng đưa ra một ý tưởng hoặc ngành hàng (ví dụ: *"tìm kiếm chuột công thái học trên Shopee"*, *"research đồ decor bàn làm việc"*, *"tìm top sản phẩm gia dụng thông minh bán chạy"*).
* Khi cần tìm kiếm nhiều từ khóa liên quan trên Shopee để tổng hợp danh sách sản phẩm tiềm năng nhất.
* Khi cần phân loại sản phẩm theo phân khúc giá và lọc ra top sản phẩm win để làm Affiliate Video.

---

## 🏗️ Quy Trình 4 Bước

```mermaid
flowchart TD
    A[Seed Idea / Ngành Hàng] --> B[1. AI Keyword Expansion\nSinh 5-8 từ khóa ngách]
    B --> C[2. Chrome Search Automation\nQuét Shopee theo sortBy=sales]
    C --> D[3. Price Tier Clustering & Affiliate Win Scoring\nBudget / Mid / Premium + Chấm điểm Win]
    D --> E[4. Persist to SQLite\nLưu search_sessions & search_results]
    E --> F[Top 5 Winning Products\nSẵn sàng cào chi tiết bằng shopee-product]
```

### Bước 1: Bung từ khóa tìm kiếm thông minh
```bash
python3 ~/.gemini/config/plugins/shopee-research/skills/shopee-search/scripts/search_engine.py "chuột công thái học"
```

### Bước 2: Tìm kiếm và trích xuất danh sách trên Shopee
Script tự động duyệt qua các từ khóa mở rộng, mở giao diện Shopee trên Chrome, cuộn tải toàn bộ thẻ sản phẩm và bóc tách thông tin: Tên, Giá, Lượt bán, Rating, Shop Mall, URL.

### Bước 3: Phân nhóm phân khúc & Chấm điểm Win
* **Budget Tier (< 200.000₫)**: Dễ bán số lượng lớn, biên hoa hồng vừa.
* **Mid-Range Tier (200.000₫ – 600.000₫)**: Vùng giá vàng (**Impulse Buy Sweetspot**), tỷ lệ chuyển đổi cao nhất cho video review tiếp thị liên kết.
* **Premium Tier (> 600.000₫)**: Giá trị đơn cao, hoa hồng lớn, cần kịch bản video chuyên sâu.

### Bước 4: Lưu trữ và Truy vấn SQL
```sql
-- Lấy top 5 sản phẩm tiềm năng Win cao nhất trong phiên tìm kiếm:
SELECT product_name, price, total_sold, rating_score, price_tier, affiliate_win_score, url 
FROM search_results 
ORDER BY affiliate_win_score DESC 
LIMIT 5;

-- Gom nhóm số lượng sản phẩm và giá trung bình theo từng phân khúc:
SELECT price_tier, COUNT(*) as total_items, AVG(price) as avg_price, MAX(total_sold) as max_sold 
FROM search_results 
GROUP BY price_tier;
```

---

## 🔗 Liên Kết Với Kỹ Năng Khác
* **`shopee-seller`**: Lấy danh sách Shop ID từ kết quả tìm kiếm để nghiên cứu sâu sức khỏe gian hàng.
* **`shopee-product`**: Chọn Top 1-3 sản phẩm win điểm cao nhất để cào full 5 SKU và 12 review hạt giống.
* **`affvideo`**: Chuyển giao trực tiếp dữ liệu sản phẩm Win sang pipeline sinh kịch bản video AI Veo 3.1.
