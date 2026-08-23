---
name: aff-winning-validator
description: Cross-verify multi-source data (Shopee, TikTok Shop, and optional FastMoss) and compute 6-pillar Affiliate Win Index, best-seller SKU, and AI hook recommendations with graceful fallback when FastMoss is absent.
---

# 🏆 Affiliate Winning Product Validator (`aff-winning-validator`)
*Thuộc Plugin: **`afflite-master-connector`***

## Overview

**`aff-winning-validator`** là bộ não thẩm định sản phẩm Win đa sàn, kết hợp đối chứng chéo giữa **Shopee PDP + TikTok Shop PDP + (Tùy chọn) FastMoss Analytics** để chấm điểm **Affiliate Win Index (0-100đ)**:
1. **6 Trụ Cột Đánh Giá**:
   * Tốc độ bán hàng (Sales Velocity)
   * Biên độ hoa hồng (Commission Yield)
   * Hiệu quả quảng cáo video (Ad ROAS Health)
   * Độ rõ ràng SKU bán chạy (SKU Clarity)
   * Điểm thưởng phân tán KOC (Creator Dispersion Bonus)
   * Điểm phạt tự bán (Self-Selling Dominance Penalty)
2. **Cơ Chế Kháng Phụ Thuộc (Graceful Degradation)**:
   * **Khi có dữ liệu FastMoss**: Tích hợp phân tích ROAS video, đồ thị mua kèm và thị phần biến thể bán chạy.
   * **Khi KHÔNG có FastMoss (hết hạn / không dùng FastMoss)**: Tự động đánh giá dựa trên các chỉ số e-commerce gốc (lượt bán, đánh giá review, hoa hồng, uy tín shop) mà không bị gián đoạn quy trình.
3. **Xác Định Mẫu Mã Tâm Điểm**: Đề xuất chính xác SKU bán chạy nhất cho Scene 1 & Scene 3 của VideoFactory.
4. **Trích Xuất Công Thức Hook AI**: Gợi ý các kịch bản Hook chuyển đổi cao dựa trên Top video bán chạy hoặc Pain Points của người mua thực tế.

---

## 💻 Cách Sử Dụng

```bash
# Thẩm định sản phẩm Win bất kỳ (Shopee, TikTok Shop hoặc FastMoss ID/URL):
afflite validate "1736384311671555227"
afflite validate "tiktok_prod_1729463065317050819"
afflite validate "giá đỡ laptop"
```
