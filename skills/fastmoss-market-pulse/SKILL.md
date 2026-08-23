---
name: fastmoss-market-pulse
description: Crawl and analyze FastMoss Market Pulse (Bắt nhịp thị trường Tab 2: Category Quadrants, traffic split, market concentration) into independent SQLite database (data/fastmoss_category_trends.db).
---

# 🌐 FastMoss Market Pulse & 4 Quadrants Analysis (`fastmoss-market-pulse`)
*Thuộc Plugin: **`afflite-master-connector`***

## 1. Tổng Quan

**`fastmoss-market-pulse`** tự động thu thập và phân tích dữ liệu chuyên sâu từ **FastMoss Market Pulse** (`https://www.fastmoss.com/vi/market/market-pulse?tab=2`):
1. **Phân Tích 4 Góc Phần Tư Cơ Hội Thị Trường (4 Market Quadrants)**:
   * 🟢 **`UNEXPLORED_BLUE_OCEAN` (Đại Dương Xanh)**: Tốc độ tăng trưởng cao, quy mô thị trường còn nhỏ ➔ **Cơ hội vàng bùng nổ cho KOC mới & Shop mới**.
   * 🌟 **`CORE_ESSENTIAL` (Thị Trường Thiết Yếu)**: Quy mô cực lớn, tăng trưởng cao ➔ **Địa bàn chiến lược của các Brand lớn**.
   * 🟡 **`EMERGING` (Thị Trường Mới Nổi)**: Tốc độ tăng trưởng thấp, quy mô nhỏ ➔ Cần theo dõi thêm.
   * 🔵 **`MATURE_STABLE` (Thị Trường Trưởng Thành)**: Thị trường khổng lồ nhưng tăng trưởng chậm.
2. **Bóc Tách Cấu Trúc Lưu Lượng (Traffic Breakdown)**:
   * Tỷ lệ % Traffic từ **Video Ngắn** vs **Livestream** vs **Tìm Kiếm / Gian Hàng**.
   * Thị phần Top 50 sản phẩm & Thị phần Top 10 Shop độc quyền.
3. **Lưu Trữ SQLite Độc Lập**: Lưu trữ tại `data/fastmoss_category_trends.db` (Bảng `market_pulse_snapshots` & `market_pulse_analytics`).

---

## 💻 2. Cách Sử Dụng CLI & MCP

```bash
# 1. Thu thập toàn bộ các trang Market Pulse Tab 2:
afflite market-pulse --tab 2 --pages 5 --region VN

# 2. Lọc riêng các ngành hàng thuộc Đại Dương Xanh (Blue Ocean):
afflite market-pulse --quadrant BLUE_OCEAN --report-only

# 3. Tìm kiếm phân tích chiến lược cho ngành hàng cụ thể:
afflite market-pulse-search "máy tính"
afflite market-pulse-search "gia dụng"
```
