---
name: fastmoss-top-ai-videos
description: Crawl, analyze and extract prompt patterns from FastMoss Top AI Videos (media-source/top-ai-videos) by product category and revenue rank with offline thumbnail assets and independent SQLite storage (data/fastmoss_ai_videos.db).
---

# 🤖 FastMoss Top AI Videos Intelligence & Pattern Learning (`fastmoss-top-ai-videos`)
*Thuộc Plugin: **`afflite-master-connector`***

## 1. Tổng Quan

**`fastmoss-top-ai-videos`** tự động thu thập, bóc tách và phân tích các video AI bán hàng đạt doanh số và lượt xem cao nhất từ **FastMoss Top AI Videos** (`https://www.fastmoss.com/vi/media-source/top-ai-videos?page=1&pagesize=12&rank_type=2`):

1. **Phân Nhóm Theo Loại Sản Phẩm & Sub-menus**:
   * `all` (Tất cả), `home_living` (Gia dụng & Tẩy rửa, Sáp thơm, Bình giữ nhiệt), `food_beverage` (Chè, Mắm mực, Đồ ăn vặt), `fashion_apparel` (Thời trang nam, Váy nữ), `electronics_gadgets` (Đèn LED, Củ sạc GaN, Chuột), `beauty_personal_care` (Serum, Mỹ phẩm), `stationery_hobby` (Hộp bút, Blindbox).
2. **Thu Thập Toàn Diện 10 Phân Trang Mỗi Nhóm**:
   * Ngày xuất bản, Tên sản phẩm gắn giỏ, ID video, Lượt hiển thị (Views), Lượt bán, Doanh thu GMV (đến hàng tỷ đồng), Điểm hoàn vốn ROAS (3.0 - 5.2).
3. **Tải Thumbnail Offline**: Lưu tự động về `data/thumbnails/ai_videos/{video_id}.jpg`.
4. **Phân Tích Kịch Bản 6 Cảnh Để Tái Tạo Tương Tự Bằng AI**:
   * Trích xuất cấu trúc kịch bản CRO: Hook 3s ➔ Nỗi đau (Problem) ➔ Giải pháp (Solution Demo) ➔ Social Proof ➔ Kêu gọi hành động (CTA).
   * Tự động sinh Prompt chuẩn để đưa vào **VideoFactory AI** render video tức thì.
5. **Cơ Sở Dữ Liệu SQLite Riêng Độc Lập**: `/Volumes/Agency/Products/data/fastmoss_ai_videos.db`.

---

## 💻 2. Cách Sử Dụng CLI & MCP

```bash
# 1. Thu thập 10 trang Top AI Videos (120 video) theo danh mục:
afflite ai-videos --category all --pages 10 --download-thumbs
afflite ai-videos --category home_living --pages 10
afflite ai-videos --category beauty_personal_care --pages 10

# 2. Xem bảng xếp hạng video AI theo Doanh thu / ROAS:
afflite ai-videos --sort revenue --limit 15 --report-only
afflite ai-videos --sort roas --limit 15 --report-only

# 3. Tìm kiếm video AI theo sản phẩm / từ khóa:
afflite ai-video-search "bồn vệ sinh"
afflite ai-video-search "áo thun"

# 4. Trích xuất kịch bản và Prompt VideoFactory từ video mẫu:
afflite ai-video-pattern "ai_vid_okcmeng_cleaner"

# 5. Tự động render video AI tương tự với VideoFactory:
afflite make-video "Dung dịch xịt bồn vệ sinh OKCMENG 500ml"
```
