---
name: shopee-product
description: Use when researching Shopee products, extracting specifications, SKU variants, seller data, scraping and filtering high-converting customer reviews (seed social proof), downloading media, and saving to SQLite for AI video generation.
---

# 🛍️ Shopee Product Intelligence Skill (`shopee-product`)
*Thuộc Plugin: **`shopee-research`***

## Overview

**`shopee-product`** là skill chuyên biệt thuộc bộ plugin **`shopee-research`**, phụ trách toàn bộ chu trình thu thập, phân tích và chuẩn hóa dữ liệu sản phẩm từ **Shopee** (Shopee Mall, Shopee Thường):
1. **Trích xuất thông số & biến thể**: Bóc tách tự động tên, giá gốc, giá sale, % giảm giá, toàn bộ SKU phân loại (màu sắc, tính năng, loại pin, loại kết nối), thông số kỹ thuật và thông tin gian hàng (follower, tổng review, tỷ lệ phản hồi).
2. **Chọn lọc 10+ Reviews hạt giống (Cò mồi Social Proof)**: Lọc sạch review rác, gắn nhãn nỗi đau (Pain Point), sự nghi ngại (Objection), trích xuất thông tin media (video/ảnh review) và chấm điểm hữu ích AI (`ai_usefulness_score`).
3. **Đánh giá Tiềm Năng Sản Phẩm Win (AI Winning Product Potential)**: Công thức 5 tiêu chí chấm điểm từ 1 đến 10 để quyết định xem sản phẩm có tiềm năng bùng nổ doanh số khi chạy ads / affiliate hay không.
4. **Lưu trữ Cấu Trúc SQLite Local**: Ghi dữ liệu vào database SQLite chuẩn (`products.db`) với indexing phục vụ truy vấn SQL tức thì cho các AI Agent hoặc công cụ render video (`affvideo`, `gflow` Veo 3.1).

---

## 🎯 Khi Nào Sử Dụng (Triggers)

Kích hoạt skill này khi người dùng:
* Gửi URL sản phẩm Shopee (ví dụ: `https://shopee.vn/...-i.1020310358.44426785177`)
* Yêu cầu: *"Đọc sản phẩm Shopee này", "Lấy dữ liệu giá và biến thể", "Lọc review làm cò mồi", "Đánh giá sản phẩm win", "Lưu vào SQLite"*
* Cần nguyên liệu đầu vào có review thực tế để sinh kịch bản video AI TikTok / Shorts / Reels.

---

## 🏗️ Quy Trình Thực Thi 4 Bước

```mermaid
flowchart TD
    A[URL Shopee / Chrome Tab] --> B[1. Anti-Bot Safe Extraction\nAppleScript UI Stream]
    B --> C[2. Data Normalization\nSpecs + 5 SKU Variants + Shop Info]
    C --> D[3. Review Curation\nFilter spam -> 10+ High-value Reviews]
    D --> E[4. AI Analysis & SQLite Persistence\nWinning Score + products.db + Media Catalog]
    E --> F[AI Video Ready\nPayload for affvideo / gflow Veo 3.1]
```

### Bước 1: Trích xuất an toàn qua Chrome Session
Sử dụng script AppleScript an toàn để lấy nội dung từ tab Chrome đang mở (profile cá nhân đã đăng nhập) mà không bị Cloudflare / WAF 403 chặn:
```bash
python3 ~/.gemini/config/plugins/shopee-research/skills/shopee-product/scripts/ecom_extractor.py
```

### Bước 2: Chuẩn hóa dữ liệu & Biến thể SKU
Mỗi sản phẩm được chia nhỏ thành các thuộc tính:
* `original_price_min/max` & `sale_price_min/max`
* Danh sách `product_variants`: Màu sắc, Kết nối (Bluetooth/2.4G), Nguồn điện (Pin AA / Type-C), Giá bán lẻ từng phân loại.

### Bước 3: Lọc & Gắn nhãn Review hạt giống
Thuật toán lọc bỏ review rác (< 10 ký tự, spam emoji) và giữ lại các review có cấu trúc:
* Phân loại review có video / có hình ảnh thực tế.
* Gắn nhãn `pain_point_tag` (ví dụ: mỏi cổ tay, cày code đêm, chuyển đổi đa thiết bị).
* Gắn nhãn `objection_tag` (ví dụ: cần 1-2 ngày quen form cầm).
* Chấm điểm `ai_usefulness_score` (từ 1.0 đến 5.0).

### Bước 4: Lưu trữ SQLite & Chấm điểm Win
Lưu trực tiếp vào file SQLite `/Volumes/Agency/Products/data/products.db` và tính toán điểm **Winning Product Potential** theo 5 trọng số:
* *Pain Point (30%)* + *Visual Hook (25%)* + *Impulse Buy Price (20%)* + *Shop Credibility (15%)* + *Objection Handling (10%)*.

---

## 🗄️ Cấu Trúc SQLite Database Schema

```sql
-- 1. Bảng sản phẩm chính
CREATE TABLE products (
    id TEXT PRIMARY KEY,
    platform TEXT NOT NULL,
    shop_id TEXT,
    item_id TEXT,
    product_name TEXT NOT NULL,
    url TEXT NOT NULL,
    brand TEXT,
    shop_name TEXT,
    shop_followers INTEGER,
    shop_total_ratings INTEGER,
    shop_response_rate TEXT,
    original_price_min REAL,
    original_price_max REAL,
    sale_price_min REAL,
    sale_price_max REAL,
    discount_percentage INTEGER,
    total_sold INTEGER,
    rating_score REAL,
    rating_count INTEGER,
    warranty_months INTEGER,
    win_potential_score REAL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Bảng biến thể SKU
CREATE TABLE product_variants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id TEXT NOT NULL,
    sku_name TEXT NOT NULL,
    connectivity TEXT,
    power_type TEXT,
    color TEXT,
    price REAL,
    stock_status TEXT,
    FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- 3. Bảng Reviews hạt giống
CREATE TABLE product_reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id TEXT NOT NULL,
    username TEXT NOT NULL,
    rating INTEGER NOT NULL,
    review_date TEXT,
    variation_bought TEXT,
    review_text TEXT NOT NULL,
    has_media BOOLEAN DEFAULT 0,
    media_type TEXT, -- 'video', 'image', 'none'
    seller_response TEXT,
    pain_point_tag TEXT,
    objection_tag TEXT,
    ai_usefulness_score REAL,
    FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- 4. Bảng AI Marketing Insights (Kịch bản Video AI)
CREATE TABLE ai_marketing_insights (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id TEXT NOT NULL,
    target_audience TEXT,
    core_problem_solved TEXT,
    primary_usp TEXT,
    hook_drama TEXT,
    hook_curiosity TEXT,
    hook_social_proof TEXT,
    pas_framework_script TEXT,
    aida_framework_script TEXT,
    objections_and_counter TEXT,
    win_factors TEXT,
    FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
);
```

---

## 🛠️ Câu Lệnh CLI Nhanh

```bash
# Khởi tạo hoặc cập nhật Database
python3 ~/.gemini/config/plugins/shopee-research/skills/shopee-product/scripts/sqlite_manager.py

# Xem báo cáo phân tích sản phẩm
python3 /Volumes/Agency/Products/query_analysis.py
```

---

## 🔗 Tích Hợp Hệ Sinh Thái (Integration)
* **`affvideo`**: Lấy reviews có video + `hook_drama` + `pas_framework_script` từ SQLite để render video 6 cảnh chuẩn CRO với Veo 3.1.
* **`cm-cro-methodology`**: Dùng các phản biện trong `objections_and_counter` để viết nội dung Landing Page & Bio Link chuyển đổi cao.
