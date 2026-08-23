---
name: fastmoss-marketing-strategy
description: Crawl and analyze FastMoss Marketing Strategy Intelligence (Market Pulse Tab 3: Sales Methods, Creator vs Merchant channels, Price Tiers & Conversion Sweet-Spots) into independent SQLite database (data/fastmoss_category_trends.db).
---

# 📈 FastMoss Marketing Strategy & Sales Channels Intelligence (`fastmoss-marketing-strategy`)
*Thuộc Plugin: **`afflite-master-connector`***

## 1. Tổng Quan

**`fastmoss-marketing-strategy`** phân tích sâu các tri thức thống kê về **Chiến Lược Tiếp Thị & Phương Thức Bán Hàng** từ **FastMoss Market Pulse Tab 3** (`https://www.fastmoss.com/vi/market/market-pulse?tab=3`):

1. **Phương Thức Bán Hàng Chính (Sales Methods Traffic Breakdown)**:
   * **Từ khóa sản phẩm (Shop Search / Mall)**: Chiếm **70.9%** lượt bán (3.49M đơn) ➔ Khách hàng chủ động tìm mua trên sàn.
   * **Video ngắn Affiliate / KOC**: Chiếm **18.4%** lượt bán nhưng có **tốc độ tăng trưởng cao nhất (+15.04% MoM & +38.5% YoY)**.
   * **Livestream bán hàng**: Chiếm **10.6%** lượt bán (+2.98% MoM) ➔ Chốt đơn voucher & flash sale.

2. **Cấu Trúc Kênh Bán Hàng TikTok Shop (Creator vs Merchant)**:
   * **Tài khoản hợp tác KOL/KOC/Affiliate**: Chiếm tới **83.84%** tổng đơn bán (60.04M đơn).
   * **Tài khoản tự vận hành của Shop**: Chiếm **16.16%** (11.57M đơn).
   * 👉 *Kết luận*: Mô hình Affiliate & KOC Network là xương sống quyết định 84% doanh thu TikTok Shop tại Việt Nam.

3. **Phân Khúc Giá & Vùng Chuyển Đổi Vàng (Price Elasticity & Sweet-Spot)**:
   * **100.000₫ – 250.000₫**: **VÙNG CHUYỂN ĐỔI VÀNG (Sweet Spot)** chiếm **43.8%** đơn hàng toàn thị trường.
   * **< 100.000₫**: Sản phẩm mồi / phụ kiện / quyết định mua ngay (41.2% đơn).
   * **> 250.000₫**: Cần KOC uy tín review chi tiết hoặc chốt trong livestream lớn.

---

## 💻 2. Cách Sử Dụng CLI & MCP

```bash
# 1. Xem toàn bộ báo cáo chiến lược tiếp thị từ SQLite:
afflite marketing-strategy --report-only

# 2. Cào mới cập nhật số liệu từ FastMoss:
afflite marketing-strategy --region VN
```
