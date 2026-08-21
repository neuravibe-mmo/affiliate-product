# Design Specification: TikTok Shop Search & Seller Intelligence Skills (`tiktok-search` & `tiktok-seller`)

## 1. Overview
Hệ sinh thái kỹ năng **TikTok Shop** thuộc plugin **`tiktok-affiliate`** mở rộng thêm 2 skill cốt lõi:
1. **`tiktok-search`**: Tìm kiếm đa từ khóa, quét kết quả tìm kiếm trên `shop.tiktok.com/vn`, phân cụm giá, tính điểm tiềm năng video affiliate (Affiliate Win Score) và lưu trữ SQLite.
2. **`tiktok-seller`**: Thẩm định toàn diện gian hàng/nhà bán hàng trên TikTok Shop (Điểm đánh giá shop, Tỷ lệ hủy đơn, Tỷ lệ giao hàng đúng hạn, Phản hồi chat, Mã giảm giá shop và Top sản phẩm bán chạy).

---

## 2. Thiết Kế Chi Tiết Kỹ Năng `tiktok-search`

### A. Luồng Xử Lý:
```mermaid
flowchart LR
    A[Seed Idea: Đèn quay TikTok] --> B[AI Keyword & Hashtag Expander\nSinh 6-8 từ khóa ngách + #hashtag]
    B --> C[Chrome Automation / shop.tiktok.com/vn/search\nQuét toàn bộ thẻ sản phẩm theo Sales]
    C --> D[Price Tiering & Affiliate Win Scoring\nBudget <150k / Sweetspot 150k-500k / High >500k]
    D --> E[Lưu SQLite search_sessions & search_results\nĐịnh danh platform = 'TikTokShop']
```

### B. Công Thức Chấm Điểm Affiliate Win Score (Thang 10):
$$\text{Win Score} = (\text{Lượt Bán} \times 0.35) + (\text{Rating Sao} \times 0.25) + (\text{Vùng Giá Vàng 150k-500k} \times 0.20) + (\text{Uy Tín Shop \& Trend} \times 0.20)$$

---

## 3. Thiết Kế Chi Tiết Kỹ Năng `tiktok-seller`

### A. Chỉ Số Thẩm Định Gian Hàng (Store Health Pillars):
1. **Chất lượng đánh giá (Shop Rating)**: Điểm sao từ 4.8★ - 5.0★ (35 điểm).
2. **Hiệu suất vận hành (Fulfillment Reliability)**: Tỷ lệ giao hàng đúng hạn >98%, Tỷ lệ hủy đơn do shop <1.5% (25 điểm).
3. **Chăm sóc khách hàng (Customer Service)**: Tỷ lệ phản hồi tin nhắn >95% trong vài phút (20 điểm).
4. **Quy mô & Voucher (Catalog & Discounts)**: Số lượng người theo dõi, thâm niên hoạt động và mã giảm giá hỗ trợ Affiliate CTA (20 điểm).

$$\text{Shop Health Score} = \text{Pillar 1} + \text{Pillar 2} + \text{Pillar 3} + \text{Pillar 4} \quad (\text{Thang 100})$$

---

## 4. Tương Thích & Lưu Trữ SQLite Database

Toàn bộ dữ liệu được chuẩn hóa và ghi vào `/Volumes/Agency/Products/data/products.db`:
* Bảng `search_sessions` & `search_results`: Lưu lịch sử tìm kiếm và danh sách sản phẩm tiềm năng.
* Bảng `shops` & `shop_vouchers`: Lưu thông tin gian hàng và các voucher giảm giá.
* Tương thích 100% với bảng `products`, `product_variants`, `product_reviews` đã có.

---

## 5. Kế Hoạch Triển Khai & Kiểm Thử
1. **Module `tiktok_search_engine.py`**: Quản lý bung từ khóa, cào kết quả từ `shop.tiktok.com/vn`, phân nhóm và chấm điểm.
2. **Module `tiktok_seller_auditor.py`**: Thẩm định gian hàng, tính điểm Health Score và trích xuất voucher.
3. **Đóng gói SKILL.md**:
   * `~/.gemini/config/plugins/tiktok-affiliate/skills/tiktok-search/SKILL.md`
   * `~/.gemini/config/plugins/tiktok-affiliate/skills/tiktok-seller/SKILL.md`
   * Cập nhật `cm-skill-index` (Growth Swarm).
4. **Kiểm thử liên hoàn**: Chạy test toàn bộ luồng từ Search -> Seller Audit -> Product Extraction -> Query Analysis.
