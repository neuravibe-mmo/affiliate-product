# Design Specification: TikTok Shop Product Intelligence Skill (`tiktok-product`)

## 1. Overview
Skill **`tiktok-product`** (thuộc plugin `tiktok-affiliate` / `tiktok-research`) là công cụ tự động hóa bóc tách toàn diện dữ liệu sản phẩm từ **TikTok Shop PDP** (`https://www.tiktok.com/view/product/...`), bao gồm:
1. Thông tin cơ bản: Tên sản phẩm, Giá bán, Lượt bán, Đánh giá sao, Thông tin Seller/Shop.
2. **Bóc tách Biến thể qua Modal "Select Options"**: Tự động kích hoạt nút/drawer *"Select options"* (Chọn phân loại hàng) trên giao diện TikTok Shop để quét toàn bộ các biến thể SKU, giá từng bản và trạng thái tồn kho.
3. **Thu thập Reviews & Creator Videos**: Lọc các đánh giá chất lượng cao (có đính kèm hình ảnh/video thực tế) và liên kết với MCP `tiktok-affiliate` để lấy danh sách video review từ các Top Creator.
4. **Lưu trữ Cấu trúc SQLite**: Lưu toàn bộ vào Database `/Volumes/Agency/Products/data/products.db` với `platform = 'TikTokShop'`.
5. **AI Marketing & Video Hooks**: Sinh sẵn 3 Hooks 3s, kịch bản 45s chuẩn PAS/AIDA và chấm điểm Win Potential Score (thang 10).

---

## 2. Quy Trình Tương Tác & Tự Động Hóa Trình Duyệt (Chrome UI Stream)

```mermaid
sequenceDiagram
    participant User as User / Agent
    participant Chrome as Google Chrome (TikTok Tab)
    participant Driver as tiktok_extractor.py
    participant DB as SQLite (products.db)

    User->>Driver: Kích hoạt với link TikTok Shop
    Driver->>Chrome: Mở link sản phẩm hoặc focus tab có sẵn
    Driver->>Chrome: Bóc tách Title, Base Price, Sales, Shop Info
    Driver->>Chrome: Click vào drawer/button "Select options" (Mở modal phân loại)
    Driver->>Chrome: Duyệt và trích xuất danh sách SKU (Màu, Loại, Giá từng SKU)
    Driver->>Chrome: Cuộn xuống phần Reviews & Creator Videos
    Driver->>Chrome: Thu thập 10+ Reviews thực tế có media
    Driver->>DB: UPSERT vào products, product_variants, product_reviews
    Driver->>User: Trả về Báo cáo Tổng hợp + File JSON + Kịch bản Video AI
```

---

## 3. Cấu Trúc Dữ Liệu Sản Phẩm & Biến Thể (Schema Mapping)

### Bảng `products`:
* `id`: `tiktok_prod_1729463065317050819`
* `platform`: `'TikTokShop'`
* `product_name`: `PHOTOOLEX Đèn RGB Mini Nam Châm 360°, Đèn Tạo Hiệu Ứng Ánh Sáng...`
* `url`: `https://www.tiktok.com/view/product/1729463065317050819`
* `brand`: `PHOTOOLEX`
* `shop_name`: `Photoolex Official Store`
* `sale_price_min / max`: Giá dao động theo phân loại
* `total_sold`: Lượt bán tích lũy trên TikTok Shop
* `rating_score`: 4.8★ - 5.0★
* `win_potential_score`: 9.4 / 10

### Bảng `product_variants` (Bóc tách từ "Select options"):
* Phân loại theo màu sắc (Đen / Trắng / Hồng)
* Phân loại theo gói combo (Đèn đơn lẻ / Đèn + Kẹp điện thoại / Đèn + Chân đế Mini Tripod)
* Giá bán & trạng thái tồn kho cho từng biến thể

### Bảng `product_reviews`:
* 10+ đánh giá thực tế đã qua chọn lọc (loại bỏ review rác).
* Gắn nhãn Pain Point: *Setup ánh sáng quay video thiếu sáng*, *Màu da bị bợt*, *Cần đèn nhỏ gọn bỏ túi*, *Hút dính nam châm tiện lợi*.
* Gắn nhãn Video Creator TikTok đính kèm.

---

## 4. Kế Hoạch Triển Khai (Components to Build)

1. **`tiktok_extractor.py`**: Module bóc tách chuyên dụng cho TikTok Shop (hỗ trợ click drawer "Select options", cuộn lấy reviews và creator media).
2. **`SKILL.md` cho `tiktok-product`**: Đặt tại `~/.gemini/config/plugins/tiktok-affiliate/skills/tiktok-product/` và `~/.gemini/config/skills/tiktok-product/`.
3. **Cập nhật `cm-skill-index`**: Đăng ký `tiktok-product` vào nhóm Growth Swarm.
4. **Kiểm thử thực tế**: Chạy test trực tiếp với link đèn Photoolex RGB Mini và xác nhận dữ liệu trong SQLite `products.db`.
