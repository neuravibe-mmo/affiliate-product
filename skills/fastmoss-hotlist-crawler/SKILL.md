---
name: fastmoss-hotlist-crawler
description: Crawl and rank winning e-commerce products from FastMoss Hotlist (ranks, sold volume, 28d GMV, commission rates, win scores) into SQLite fastmoss_products.db with human-like browser pacing.
---

# 🔥 FastMoss Trending & Hotlist Products Crawler (`fastmoss-hotlist-crawler`)
*Thuộc Plugin: **`afflite-master-connector`***

## 1. Tổng Quan

**`fastmoss-hotlist-crawler`** tự động thu thập và đồng bộ danh sách các sản phẩm đang bán chạy nhất và có tỷ lệ tăng trưởng cao nhất trên TikTok Shop từ **FastMoss E-Commerce Hotlist** (`https://www.fastmoss.com/vi/e-commerce/hotlist?page=1&pagesize=10`):
1. **Dữ Liệu Thu Thập**:
   * Thứ hạng sản phẩm Hotlist (`#1` đến `#100+`)
   * Tên sản phẩm, ngành hàng, tên shop
   * Khoảng giá bán (Min - Max VNĐ)
   * Tổng số lượng đã bán & Doanh số GMV 28 ngày qua
   * Tỷ lệ hoa hồng Affiliate (%)
   * Điểm tiềm năng chiến thắng (Affiliate Win Score / 10)
2. **Lưu Trữ Độc Lập An Toàn**: Lưu trữ độc lập vào bảng `fastmoss_products` và `fastmoss_hotlist_snapshots` trong `/Volumes/Agency/Products/data/fastmoss_products.db`, **không làm nhiễu `products.db`**, sẵn sàng cho:
   * Thẩm định 6 trụ cột `afflite validate`
   * Tự động sản xuất video 6 cảnh CRO `afflite make-video`

---

## 💻 2. Cách Sử Dụng CLI & MCP

```bash
# 1. Thu thập 10 trang sản phẩm hotlist (100 sản phẩm):
afflite hotlist --pages 10 --region VN

# 2. Xem danh sách sản phẩm hot theo doanh số 28 ngày:
afflite hotlist --sort sales --limit 15 --report-only

# 3. Tìm kiếm sản phẩm hotlist theo từ khóa:
afflite hotlist-search "laptop"
afflite hotlist-search "đèn rgb"

# 4. Tạo video AI tức thì cho sản phẩm hot vừa tìm thấy:
afflite make-video "PHOTOOLEX Đèn RGB Mini"
```
