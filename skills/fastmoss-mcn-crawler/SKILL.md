---
name: fastmoss-mcn-crawler
description: Crawl and analyze TikTok MCN & Creator Agency leaderboards (ranks, creators, followers, 28d GMV) from FastMoss with human-like pacing into independent SQLite database (data/fastmoss_mcn_agencies.db).
---

# 🏢 FastMoss MCN & Agency Leaderboard Crawler (`fastmoss-mcn-crawler`)
*Thuộc Plugin: **`afflite-master-connector`***

## 1. Tổng Quan

**`fastmoss-mcn-crawler`** tự động thu thập và phân tích dữ liệu bảng xếp hạng các mạng lưới **MCN (Multi-Channel Network) & Agency TikTok Shop** hàng đầu từ FastMoss (`https://www.fastmoss.com/vi/agency/mcn/search?page=1&pagesize=10`):
1. **Dữ Liệu Thu Thập**:
   * Thứ hạng & Tên MCN Agency (DC Media, Melive, Vulaci, Yeah1...)
   * Phân cấp MCN: `TIER_1_MEGA` (>100 Tỷ đ), `TIER_2_GROWTH` (>40 Tỷ đ), `TIER_3_BOUTIQUE`
   * Quy mô Creator trực thuộc & Tổng lượng Follower
   * Doanh số / GMV 28 ngày qua (Tỷ VNĐ)
   * Số lượng video & livestream bán hàng đã thực hiện
2. **Cơ Sở Dữ Liệu SQLite Độc Lập**: Lưu trữ tại `/Volumes/Agency/Products/data/fastmoss_mcn_agencies.db` (WAL mode).

---

## 💻 2. Cách Sử Dụng CLI & MCP

```bash
# 1. Thu thập toàn bộ 30 trang MCN (300 Agencies) với nhịp độ người thật:
afflite mcn-leaderboard --pages 30 --region VN

# 2. Xem bảng xếp hạng MCN có doanh số cao nhất:
afflite mcn-leaderboard --sort gmv --limit 20 --report-only

# 3. Tìm kiếm Agency theo tên:
afflite mcn-search "Melive"
afflite mcn-search "DC Media"
```
