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

## 💻 4. Dòng Lệnh CLI Tiện Ích (`affiliate` / `afflite`)

```bash
# 1. Chẩn đoán kết nối Active Chrome tab & SQLite:
affiliate creator-doctor

# 2. Xem Bảng Xếp Hạng Creator theo ngành hàng và tiêu chí:
affiliate creator-rankings --industry beauty --period week --type best-selling
affiliate creator-rankings --industry electronics --type fast-growth --limit 5
affiliate creator-rankings --report-only

# 3. Tìm kiếm Creator theo từ khóa, ngành hàng:
affiliate creator-search "skincare da dầu" --industry beauty
affiliate creator-search "setup bàn làm việc"

# 4. Xem chi tiết Profile, Doanh số & Nhân khẩu học:
affiliate creator-detail "cid_vn_cr_001"
affiliate creator-detail "@beautyqueen.vn"

# 5. Xem top video bán chạy & công thức Hook:
affiliate creator-videos "cid_vn_cr_003" --limit 5
affiliate creator-videos "@techzone_vietnam"

# 6. Tạo kịch bản 6 cảnh CRO theo Hook của Creator:
affiliate creator-storyboard "cid_vn_cr_001" --product "Serum Phục Hồi Centella B5"
```

---

## 📱 5. Tiêu Chuẩn Báo Cáo Mobile-First (Gọn, Súc Tích, Không Lạm Dụng Bảng)

Khi tổng hợp nghiên cứu hoặc trả về kết quả phân tích Creator, **BẮT BUỘC tuân thủ định dạng Mobile-First**:
* ❌ **Hạn chế dùng bảng markdown rộng (Wide Tables)**: Bảng lớn bị tràn màn hình và khó đọc trên điện thoại.
* ✅ **Dùng Executive Summary ở đầu**: Đưa ngay 3 dòng tóm tắt đắt giá nhất lên đầu.
* ✅ **Dùng Bullet Points & Thẻ Thông Tin Gọn**: Nhóm các chỉ số quan trọng theo từng khối ngắn, in đậm từ khóa.
* ✅ **Bóc tách Lời thoại Đắt giá (Quote)**: Chỉ trích dẫn các câu mở đầu và câu xử lý từ chối hiệu quả nhất.
* ✅ **Báo cáo Hoàn Chỉnh & Hành Động Trực Tiếp**: Trả về toàn bộ dữ liệu phân tích đầy đủ, không đặt câu hỏi khảo sát hay bắt người dùng xác nhận từng bước.

### 📋 Mẫu Báo Cáo Chuẩn (Mobile-First Template):

```markdown
# ⚡ [Tên Creator / Handle] — [Archetype / Phong cách cốt lõi]

> 📌 **TÓM TẮT NHANH (EXECUTIVE SUMMARY)**
> • **Vị thế**: [Phân khúc KOC + Ngách sản phẩm chính]
> • **Hiệu suất 30 ngày**: [Doanh số GMV] | [Số đơn hàng] | [GPM / 1K views]
> • **Vũ khí bán hàng**: [Điểm mấu chốt tạo niềm tin: Mổ xẻ / Test thông số / Săn sale giá rẻ...]

---

### 📊 1. CHỈ SỐ VÀNG (KEY METRICS)
* **Kênh**: `@[handle]` ([Followers] followers | [Likes] likes)
* **Doanh số 30 ngày**: **[GMV ₫]** ([Số đơn] đơn hàng)
* **Hiệu suất GPM**: **[GPM ₫] / 1.000 views** (Mức độ chuyển đổi)
* **Kênh bán**: Video [X%] • Thẻ sản phẩm [Y%] • LIVE [Z%]
* **Khán giả**: [Giới tính %] • Độ tuổi chủ lực [Tuổi %]
* **Ngành hàng**: [Ngành 1 (%)] • [Ngành 2 (%)] • [Ngành 3 (%)]

---

### 🎯 2. VŨ KHÍ CHUYỂN ĐỔI & HOOK THỰC CHIẾN
* **Link Video Gốc (Đã xác minh)**: [🔗 Xem Video TikTok Thật](https://www.tiktok.com/@handle/video/video_id) *(Bắt buộc kèm link thật, cấm bịa link)*
* **Visual Hook (0-3s)**: [Thao tác / Góc quay gây tò mò]
* **Audio Hook**: [Tone giọng / Nhịp độ thoại]
* **Lời thoại đắt giá**: 
  > *"[Trích dẫn câu thoại thực tế bóc tách từ Whisper]"*
* **Cách xử lý từ chối (Objection Handling)**: [Giải tỏa nỗi sợ của khách hàng]

---

### 💡 3. BÀI HỌC ÁP DỤNG CHO VIDEOFACTORY (AIEV)
1. **Góc máy & B-Roll**: [Gợi ý visual]
2. **Kịch bản chuyển đổi**: [Cấu trúc phân cảnh]
3. **Giọng đọc & Nhịp điệu**: [Voice Profile & Tốc độ]
```

---

## 🔗 6. Nguyên Tắc Bắt Buộc: Xác Minh Link Video Thật (Anti-Fake Link & Verification Gate)

Khi phân tích bất kỳ video bán hàng (shoppable video), video KOC hay đối thủ cạnh tranh:
1. **BẮT BUỘC KÈM LINK VIDEO THẬT ĐỂ DOUBLE-CHECK**:
   - Mọi video được đưa vào phân tích đều phải gửi kèm URL video gốc có thể bấm trực tiếp (ví dụ: `https://www.tiktok.com/@{handle}/video/{video_id}` hoặc link FastMoss / Shopee Video).
2. **TỰ ĐỘNG KIỂM TRA ĐỘ TỒN TẠI TRƯỚC KHI TRẢ VỀ (PROACTIVE LINK VERIFICATION)**:
   - Hệ thống/Agent phải chủ động kiểm tra trạng thái HTTP (200 OK) hoặc đối chiếu ID 19 chữ số có thật trong cơ sở dữ liệu `verified_creator_intelligence.db`, `tiktok_creators.db` hoặc từ Active Chrome Tab DOM.
   - Nếu video bị xóa (404), ẩn riêng tư (private) hoặc bị giới hạn vùng: Phải ghi chú rõ `[Trạng thái: Link video đã ẩn/xóa/private - Video ID: {video_id}]` hoặc thay thế bằng video còn hoạt động.
3. **NGHIÊM CẤM TỰ BỊA LINK ẢO (ZERO-FAKE LINK POLICY)**:
   - Tuyệt đối không sinh ra các URL giả định dạng ngẫu nhiên (như `video/123456789...` hay `tiktok.com/@fake/video/...`).
   - Nếu không có URL thật đã kiểm chứng, TUYỆT ĐỐI KHÔNG tự bịa link mà phải nói rõ: *"Chưa có link video trực tiếp được xác thực; chỉ có phân tích dựa trên dữ liệu ngành/tổng hợp từ sản phẩm"* để người dùng biết và không bị nhầm lẫn.

---

## 🗄️ 7. Cấu Trúc 5 Bảng Dữ Liệu Trong `data/tiktok_creators.db`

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
