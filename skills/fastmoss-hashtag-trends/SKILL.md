---
name: fastmoss-hashtag-trends
description: Crawl and analyze trending TikTok Shop hashtags and topic insights from FastMoss (creativecenter/insightTag) into independent SQLite database.
---

# 🏷️ FastMoss Trending Hashtags & Topic Insights (`fastmoss-hashtag-trends`)
*Thuộc Plugin: **`afflite-master-connector`***

## 1. Tổng Quan

**`fastmoss-hashtag-trends`** tự động thu thập và phân tích các thẻ chủ đề (Hashtags) và xu hướng nội dung bùng nổ trên TikTok Shop từ trang **FastMoss Topic Insights** (`https://www.fastmoss.com/vi/creativecenter/insightTag`):
1. **Dữ Liệu Thu Thập**:
   * Tên thẻ Hashtag (#ReviewCongNghe, #SetupGocLamViec...)
   * Ngành hàng liên quan
   * Xu hướng tăng trưởng (% tăng trưởng, trạng thái `EXPLODING / HIGH_GROWTH / NEW_ENTRY`)
   * Chỉ số độ nóng (Heat Index), Số lượng video sử dụng (Video Count), Tổng lượt xem (Total Views)
   * Top Nhà sáng tạo tiêu biểu và mẫu Video bùng nổ.
2. **Cơ Sở Dữ Liệu SQLite Độc Lập**: Lưu vào `/Volumes/Agency/Products/data/fastmoss_category_trends.db` (bảng `hashtag_trend_snapshots` & `hashtag_trend_analytics`).

---

## 💻 2. Cách Sử Dụng CLI & MCP

```bash
# 1. Thu thập xu hướng hashtag mới nhất:
afflite hashtag-trends --region VN --pages 3

# 2. Xem nhanh bảng xếp hạng hashtag đang hot:
afflite hashtag-trends --report-only

# 3. Chạy bằng script runner chuyên dụng:
python scripts/crawl_fastmoss_hashtag_trends.py --pages 5
```
