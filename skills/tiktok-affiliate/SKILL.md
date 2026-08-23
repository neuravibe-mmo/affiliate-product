---
name: tiktok-affiliate
description: Search TikTok Shop Affiliate creators, leaderboards, deep profiles, and shoppable video hook intelligence via Zero-Playwright Active Chrome Profile bridge and SQLite database.
---

# 🌟 TikTok Affiliate Creator Intelligence (`tiktok-affiliate`)
*Thuộc Plugin: **`affiliate-marketplace`***

## 1. Tổng Quan & Kiến Trúc Zero-Playwright

**`tiktok-affiliate`** là bộ công cụ chuyên sâu về tình báo nhà sáng tạo nội dung (Creator & KOC Intelligence) cho **TikTok Shop Vietnam**:
1. **Kiến Trúc Zero-Playwright**: Trích xuất dữ liệu trực tiếp từ tab Google Chrome Profile đang hoạt động (qua AppleScript & In-Tab DOM Extraction) mà không cần cài đặt Playwright hay Chromium riêng biệt, phòng tránh 100% rủi ro bị chặn/khóa bot từ TikTok Shop.
2. **Kho Dữ Liệu Seed Pool Sẵn Sàng**: Tích hợp sẵn 14+ Creator Affiliate hàng đầu Việt Nam trải dài trên 8 ngành hàng, đảm bảo truy vấn tức thì kể cả khi chạy offline hoặc chế độ `report_only`.
3. **Phân Tích 7 Chiều Sức Khỏe KOC**: Doanh số 28 ngày, Doanh thu trung bình theo Video & Livestream, Phân khúc bán hàng (Diamond/Gold/Silver/Bronze), Cơ cấu nhân khẩu học người xem (giới tính, độ tuổi, thành phố), Tỷ lệ hoa hồng trung bình, Điểm hợp tác (Collaboration Index) và Điểm uy tín (Health Score).
4. **Bóc Tách Công Thức Hook Video Bán Chạy**: Giải mã các video có doanh số cao nhất của từng Creator để trích xuất mẫu Hook mở đầu, kết nối trực tiếp với **VideoFactory (AIEV)** để tạo kịch bản 6 cảnh CRO chuẩn điện ảnh.
5. **Cơ Sở Dữ Liệu Chuyên Biệt**: Lưu trữ tập trung và an toàn tại `data/tiktok_creators.db` với 5 bảng dữ liệu SQLite WAL.

---

## 🎯 2. Khi Nào Kích Hoạt Kỹ Năng (Triggers)

* Khi người dùng yêu cầu:
  * *"Tìm danh sách top KOC/Creator tiếp thị liên kết ngành mỹ phẩm/thời trang/điện tử trên TikTok Shop"*
  * *"Xem bảng xếp hạng creator bán chạy nhất tuần này trên TikTok"*
  * *"Phân tích profile và doanh số bán hàng của KOC @beautyqueen.vn"*
  * *"Lấy danh sách video chuyển đổi cao nhất và câu hook của KOC Khang Tech"*
  * *"Kiểm tra độ uy tín và nhân khẩu học fan của nhà sáng tạo này trước khi book affiliate"*
  * *"Tạo kịch bản video AI dựa trên công thức hook của creator"*
  * *"Chẩn đoán kết nối tab TikTok Shop Chrome"*

---

## 🛠️ 3. Danh Mục 8 Native MCP Tools

| MCP Tool Name | Chức Năng Chính | Tham Số Đầu Vào |
|---|---|---|
| `tikaff_status` | Kiểm tra kết nối Google Chrome active tab và trạng thái database `tiktok_creators.db`. | Không |
| `tikaff_doctor` | Chẩn đoán toàn diện hệ thống: AppleScript bridge, quyền truy cập tab, và tính toàn vẹn 5 bảng SQLite. | Không |
| `tikaff_rankings_list` | Lấy danh sách bảng xếp hạng Creator theo tiêu chí, ngành hàng và mốc thời gian. | `ranking_type`, `industry`, `period`, `limit`, `pages`, `report_only` |
| `tikaff_creator_search` | Tìm kiếm Creator theo từ khóa tên, handle, bio hoặc ngách sản phẩm. | `query`, `industry`, `limit`, `report_only` |
| `tikaff_creator_get` | Bóc tách chi tiết 7 chiều profile, sales tier, và nhân khẩu học của Creator. | `cid`, `report_only` |
| `tikaff_creator_videos` | Lấy danh sách video gắn giỏ hàng có lượt xem và doanh thu cao nhất kèm mẫu Hook AI. | `cid`, `limit`, `report_only` |
| `tikaff_rankings_export` | Xuất dữ liệu bảng xếp hạng sang định dạng JSON có cấu trúc. | `ranking_type`, `industry`, `period`, `limit` |
| `generate_creator_storyboard` | Tạo kịch bản video 6 cảnh CRO chuẩn VideoFactory kế thừa Hook bán chạy của Creator. | `cid`, `product_name` |

---

## 💻 4. Dòng Lệnh CLI Tiện Ích (`afflite`)

```bash
# 1. Chẩn đoán kết nối Active Chrome tab & SQLite:
bin/afflite creator-doctor

# 2. Xem Bảng Xếp Hạng Creator theo ngành hàng và tiêu chí:
bin/afflite creator-rankings --industry beauty --period week --type best-selling
bin/afflite creator-rankings --industry electronics --type fast-growth --limit 5
bin/afflite creator-rankings --report-only

# 3. Tìm kiếm Creator theo từ khóa, ngành hàng:
bin/afflite creator-search "skincare da dầu" --industry beauty
bin/afflite creator-search "setup bàn làm việc"

# 4. Xem chi tiết Profile, Doanh số & Nhân khẩu học:
bin/afflite creator-detail "cid_vn_cr_001"
bin/afflite creator-detail "@beautyqueen.vn"

# 5. Xem top video bán chạy & công thức Hook:
bin/afflite creator-videos "cid_vn_cr_003" --limit 5
bin/afflite creator-videos "@techzone_vietnam"

# 6. Tạo kịch bản 6 cảnh CRO theo Hook của Creator:
bin/afflite creator-storyboard "cid_vn_cr_001" --product "Serum Phục Hồi Centella B5"
```

---

## 🗄️ 5. Cấu Trúc 5 Bảng Dữ Liệu Trong `data/tiktok_creators.db`

```mermaid
erDiagram
    tiktok_creators ||--o| tiktok_creator_metrics : "has metrics"
    tiktok_creators ||--o{ tiktok_creator_videos : "publishes"
    tiktok_creators ||--o{ tiktok_creator_rankings : "ranked in"
    tiktok_creator_sessions ||--o{ tiktok_creator_rankings : "logs"

    tiktok_creators {
        string cid PK
        string handle
        string nickname
        string avatar_url
        string region
        string bio
        int verified_status
        json main_categories
        int followers
        int video_count
        int live_count
        string mcn_name
        json contact_info
    }

    tiktok_creator_metrics {
        string cid PK, FK
        string sales_tier "Diamond | Gold | Silver | Bronze"
        float avg_gmv_per_live
        float avg_gmv_per_video
        float total_gmv_28d
        int total_units_sold_28d
        float engagement_rate
        json audience_gender_ratio
        string audience_top_age
        json audience_top_cities
        float collaboration_index
        float health_score
        float commission_rate_avg
    }

    tiktok_creator_videos {
        string video_id PK
        string cid FK
        string video_url
        string title
        string cover_url
        int play_count
        int like_count
        float estimated_sales_vnd
        int estimated_units_sold
        string linked_product_id
        string linked_product_name
        string ai_hook_pattern
    }

    tiktok_creator_rankings {
        int id PK
        string session_id
        string rank_type
        string industry
        string period
        int rank_position
        string creator_cid FK
        string creator_name
        string handle
        int followers
        float sales_gmv_vnd
        float growth_rate
    }

    tiktok_creator_sessions {
        string session_id PK
        string action_type
        json filters
        int items_count
        string status
        timestamp started_at
        timestamp ended_at
    }
```
