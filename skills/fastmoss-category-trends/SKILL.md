---
name: fastmoss-category-trends
description: Crawl and analyze TikTok Shop product category trends from FastMoss with human-like pacing, storing into an independent SQLite database (data/fastmoss_category_trends.db).
---

# 📊 FastMoss Product Category Trends Crawler & Analyzer (`fastmoss-category-trends`)
*Thuộc Plugin: **`afflite-master-connector`***

## 1. Tổng Quan

**`fastmoss-category-trends`** tự động thu thập và phân tích xu hướng danh mục sản phẩm bùng nổ trên TikTok Shop từ trang **FastMoss Creative Center** (`https://www.fastmoss.com/vi/creativecenter/product-category-trends?region=VN`):
1. **Cơ sở dữ liệu SQLite Độc lập (`data/fastmoss_category_trends.db`)**: Tách biệt hoàn toàn với `products.db`, lưu trữ chi tiết lịch sử ảnh chụp snapshot và bảng biến thiên thứ hạng (Rank Delta & Heat Delta).
2. **Giả Lập Hành Vi Người Thật (Human Pacing)**:
   * Jitter delay ngẫu nhiên (2.2s - 4.8s) khi chuyển trang.
   * Micro-break giải lao (5.0s - 7.5s) sau mỗi 3-5 trang.
3. **Báo Cáo Xu Hướng Bùng Nổ Ngay Trên Terminal**:
   * Phân loại: **RAPID_GROWTH (Tăng trưởng nhanh)**, **NEW_ENTRY (Mới lọt top)**, **STABLE (Ổn định)**.
   * Hiển thị chỉ số độ nóng, lượt xem, lượt like, comment và sản phẩm mẫu có ROAS quảng cáo cao nhất.

---

## 💻 2. Cách Sử Dụng CLI & MCP

```bash
# 1. Thu thập xu hướng danh mục mới nhất:
afflite category-trends --region VN --pages 3

# 2. Xem nhanh bảng xếp hạng xu hướng hiện tại mà không cần cào lại:
afflite category-trends --report-only

# 3. Chạy bằng script độc lập:
python scripts/crawl_fastmoss_category_trends.py --pages all
```
