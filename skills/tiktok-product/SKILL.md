---
name: tiktok-product
description: Use when researching TikTok Shop products, extracting PDP specifications, interacting with 'Select options' drawer for SKU variants, curating customer and creator video reviews, downloading media, and saving to SQLite for AI video generation.
---

# 📱 TikTok Shop Product Intelligence Skill (`tiktok-product`)
*Thuộc Plugin: **`tiktok-affiliate`***

## Overview

**`tiktok-product`** là skill chuyên biệt phụ trách toàn bộ chu trình thu thập, phân tích và chuẩn hóa dữ liệu sản phẩm từ **TikTok Shop PDP** (`https://www.tiktok.com/view/product/...`):
1. **Trích xuất thông số & biến thể qua Modal "Select Options"**: Tự động kích hoạt drawer *"Select options"* (Chọn phân loại) trên TikTok Shop để quét toàn bộ các biến thể SKU (Màu sắc, Combo kèm Tripod/Kẹp, Giá từng phân loại và tồn kho).
2. **Chọn lọc 10+ Reviews hạt giống & Creator Videos**: Lọc sạch review rác, bóc tách các đánh giá có video/ảnh của khách hàng và liên kết với MCP `tiktok-affiliate` để lấy video review của các Top Creator.
3. **Đánh giá Tiềm Năng Sản Phẩm Win (AI Winning Product Potential)**: Tính toán điểm số tiềm năng Win (thang 10) dựa trên nhu cầu sáng tạo nội dung, hiệu ứng thị giác và mức giá Impulse Buy.
4. **Lưu trữ Cấu Trúc SQLite Local**: Ghi dữ liệu vào database SQLite `/Volumes/Agency/Products/data/products.db` với `platform = 'TikTokShop'`.

---

## 🎯 Khi Nào Sử Dụng (Triggers)

* Khi người dùng gửi link sản phẩm **TikTok Shop** (ví dụ: `https://www.tiktok.com/view/product/1729463065317050819...`).
* Khi cần bóc tách các biến thể SKU trong nút *"Select options"*, giá bán và số lượng đã bán trên TikTok Shop.
* Khi cần lấy 10+ review chất lượng cao có video từ TikTok để làm kịch bản AI Video Affiliate (`affvideo` / `gflow`).

---

## 🏗️ Quy Trình Thực Thi 4 Bước

```mermaid
flowchart TD
    A[Link TikTok Shop PDP] --> B[1. Chrome Automation & Select Options\nMở drawer phân loại SKU]
    B --> C[2. SKU & Spec Extraction\nMàu sắc + Combo + Giá từng bản]
    C --> D[3. Review Curation & Creator Video Links\nLọc 10+ reviews có video thực tế]
    D --> E[4. Persist to SQLite products.db\nLưu products, variants, reviews, insights]
```

### Bước 1: Trích xuất tự động qua Chrome
```bash
python3 ~/.gemini/config/plugins/tiktok-affiliate/skills/tiktok-product/scripts/tiktok_product_extractor.py
```

### Bước 2: Bóc tách phân loại từ "Select Options"
Duyệt qua tất cả các lựa chọn biến thể:
* Phân loại màu sắc (Đen / Trắng)
* Phân loại gói combo (Đèn đơn / Kèm Kẹp / Kèm Mini Tripod 360°)
* Giá bán lẻ và trạng thái tồn kho cho từng biến thể

### Bước 3: Lọc Reviews & Video Hạt Giống
Gắn nhãn các nỗi đau thực tế của Creator:
* `Màu da bị bợt khi quay video / livestream`
* `Background phòng đơn điệu, thiếu ánh sáng RGB`
* `Quay ngoại cảnh cần pin trâu và cổng sạc Type-C`
* `Hít dính nam châm tiện lợi không cần chân đế cồng kềnh`

---

## 🗄️ Truy Vấn Dữ Liệu Bằng SQL

```sql
-- Lấy thông tin sản phẩm và điểm Win từ TikTok Shop:
SELECT product_name, brand, shop_name, sale_price_min, sale_price_max, total_sold, rating_score, win_potential_score 
FROM products 
WHERE platform = 'TikTokShop';

-- Lấy danh sách 5 biến thể SKU từ drawer Select Options:
SELECT sku_name, power_type, color, price, stock_status 
FROM product_variants 
WHERE product_id LIKE 'tiktok_%';

-- Lấy top review có video thực tế làm kịch bản:
SELECT username, variation_bought, review_text, pain_point_tag 
FROM product_reviews 
WHERE product_id LIKE 'tiktok_%' AND media_type = 'video';
```

---

## 🔗 Liên Kết Hệ Sinh Thái
* **`affvideo`**: Nhận dữ liệu `ai_marketing_insights` và reviews có video để tạo video TikTok Affiliate 6 cảnh chuẩn CRO.
* **`tikaff_*` (TikAff MCP)**: Kết nối chéo với danh sách creator rankings và creator videos đang quảng bá sản phẩm này.
