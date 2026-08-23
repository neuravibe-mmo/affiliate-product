---
name: tiktok-seller
description: Use when auditing TikTok Shop merchants/sellers, evaluating on-time dispatch rates, cancellation rates, customer service response, extracting shop vouchers, and calculating AI Shop Health Score into SQLite.
---

# 🏪 TikTok Shop Merchant & Seller Auditor (`tiktok-seller`)
*Thuộc Plugin: **`tiktok-affiliate`***

## Overview

**`tiktok-seller`** là kỹ năng chuyên sâu để thẩm định chất lượng và độ uy tín của **Nhà bán hàng trên TikTok Shop** (`shop.tiktok.com/vn/shop/...`):
1. **Fulfillment & Dispatch Metrics**: Đánh giá tỷ lệ giao hàng đúng hạn (On-Time Dispatch Rate > 98%) và tỷ lệ hủy đơn do lỗi nhà bán (Cancellation Rate < 1.5%) để bảo vệ hoa hồng của nhà sáng tạo.
2. **Shop Health Score (Chỉ số Sức khỏe Gian hàng)**: Thuật toán chấm điểm độ tin cậy từ 0 - 100 điểm.
3. **Vouchers & Ưu đãi Shop**: Trích xuất toàn bộ mã giảm giá độc quyền của Shop để chèn vào kịch bản kêu gọi hành động (CTA).
4. **Top Best-Sellers**: Thống kê danh sách sản phẩm bán chạy nhất của gian hàng.
5. **Lưu trữ Cấu trúc SQLite**: Lưu trực tiếp vào các bảng `shops`, `shop_vouchers` trong database `products.db`.

---

## 🎯 Khi Nào Sử Dụng (Triggers)

* Khi người dùng yêu cầu: *"Kiểm tra shop này trên TikTok Shop có uy tín không", "Xem gian hàng Photoolex có voucher giảm giá nào không", "Thẩm định tỷ lệ giao hàng của nhà bán hàng"*.
* Khi cần kiểm tra độ tin cậy của nhà bán hàng trước khi chọn sản phẩm làm Affiliate Video.

---

## 🏗️ Lệnh Thực Thi & Truy Vấn

```bash
python3 ~/.gemini/config/plugins/tiktok-affiliate/skills/tiktok-seller/scripts/tiktok_seller_auditor.py "Photoolex Official Store"
```

```sql
-- Lấy thông tin sức khỏe gian hàng TikTok Shop:
SELECT shop_name, is_official_shop, follower_count, rating_star, response_rate, seller_health_score 
FROM shops 
WHERE shop_id = 'photoolex_official_vn';

-- Lấy danh sách voucher giảm giá của shop:
SELECT s.shop_name, v.voucher_code, v.discount_value, v.min_spend, v.max_discount 
FROM shop_vouchers v
JOIN shops s ON v.shop_id = s.shop_id
WHERE s.shop_id = 'photoolex_official_vn';
```
