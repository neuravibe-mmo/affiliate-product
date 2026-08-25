---
name: afflite-master
description: Unified multi-platform affiliate research orchestrator for Shopee, TikTok Shop, FastMoss Intelligence, and TikTok Creator Intelligence. Use to search winning products, audit merchants & KOC creators, benchmark competitor videos, curate seed reviews, and generate CRO AI video storyboards.
---

# 🚀 AffLite Master Orchestrator (`afflite-master`)
*Plugin Tổng Hợp: **`affiliate-marketplace`***

## 1. Tổng Quan & Kiến Trúc Điều Phối

**`afflite-master`** là trung tâm điều phối và tự động hóa toàn diện quy trình tiếp thị liên kết (Affiliate E-Commerce & Creator Intelligence) đa nền tảng cho **Shopee**, **TikTok Shop**, **FastMoss**, và **TikTok Creator Intelligence**:

1. **Multi-Platform Search & Clustering**: Tìm kiếm sản phẩm đồng thời trên Shopee và TikTok Shop, phân cụm giá và chấm điểm Affiliate Win Score.
2. **Merchant Credibility & Shop Audit**: Thẩm định sức khỏe gian hàng Shopee Mall và nhà bán hàng TikTok Shop (tỷ lệ giao hàng đúng hạn, tỷ lệ hủy đơn, voucher shop).
3. **TikTok Creator & KOC Intelligence (`tiktok-affiliate`)**: Quét bảng xếp hạng Creator (5 tiêu chí, 8 ngành hàng), bóc tách 7 chiều hồ sơ KOC, phân tích video giỏ hàng bán chạy, giải mã công thức viral Hook và tạo kịch bản 6 cảnh CRO chuẩn VideoFactory.
4. **FastMoss Market & Competitor Benchmark**: Trích xuất video doanh thu 28 ngày, chi phí Ads, ROAS, tỷ lệ tự bán của shop, Hotlist sản phẩm win, xu hướng ngành hàng và bảng xếp hạng MCN/Agency.
5. **Deep PDP & SKU Options Extraction**: Bóc tách tự động toàn bộ biến thể SKU qua drawer *"Select options"*, thông số kỹ thuật và 10-15 reviews thực tế có video/ảnh.
6. **AI Video Prompt & Storyboard Engine**: Tự động chuyển đổi dữ liệu sản phẩm và công thức Hook của KOC thành kịch bản video 45s (6 cảnh CRO) và gói dữ liệu sẵn sàng render cho **VideoFactory (AIEV)**.
7. **Hệ Thống Đa Cơ Sở Dữ Liệu SQLite WAL**: Quản lý độc lập và tối ưu tại `data/products.db`, `data/fastmoss_products.db`, `data/fastmoss_category_trends.db`, `data/fastmoss_mcn_agencies.db`, `data/fastmoss_ai_videos.db`, và `data/tiktok_creators.db`.

---

## 🎯 2. Sơ Đồ Hệ Thống Kỹ Năng Thành Phần

```mermaid
graph TD
    Master[afflite-master CLI Orchestrator] --> ShopeeGroup[Shopee Research Suite]
    Master --> TikTokGroup[TikTok Shop Suite]
    Master --> CreatorGroup[TikTok Creator Intelligence]
    Master --> FastMossGroup[FastMoss Intelligence Suite]
    
    ShopeeGroup --> S1[shopee-search]
    ShopeeGroup --> S2[shopee-seller]
    ShopeeGroup --> S3[shopee-product]
    
    TikTokGroup --> T1[tiktok-search]
    TikTokGroup --> T2[tiktok-seller]
    TikTokGroup --> T3[tiktok-product]
    
    CreatorGroup --> C1[tiktok-affiliate: Leaderboards]
    CreatorGroup --> C2[tiktok-affiliate: 7D Profile & Demographics]
    CreatorGroup --> C3[tiktok-affiliate: Video Hooks & Storyboard]
    
    FastMossGroup --> F1[fastmoss-benchmark]
    FastMossGroup --> F2[fastmoss-hotlist-crawler]
    FastMossGroup --> F3[fastmoss-category-trends]
    FastMossGroup --> F4[fastmoss-mcn-crawler]
    FastMossGroup --> F5[fastmoss-top-ai-videos]
    
    Master --> WinVal[aff-winning-validator]
    Master --> VF[VideoFactory AIEV / aff-video-product]
    Master --> MultiDB[(SQLite Databases: products, fastmoss, creators)]
```

---

## 💻 3. Các Lệnh CLI Thông Dụng (`affiliate` / `afflite`)

```bash
# 0. Quản lý phiên đăng nhập & Kiểm tra Bridge:
affiliate status
affiliate login all
affiliate login tiktok

# 1. Tìm kiếm sản phẩm tiềm năng đa sàn:
affiliate search all "chuột công thái học"
affiliate search shopee "bàn phím cơ"
affiliate search tiktok "đèn quay tiktok"

# 2. Thẩm định gian hàng / nhà bán hàng:
affiliate seller shopee "Ugreen Official Mall"
affiliate seller tiktok "Photoolex Official Store"

# 3. Khám phá & phân tích KOC / Creator TikTok Affiliate:
affiliate creator-rankings --industry beauty --period week
affiliate creator-search "skincare da dầu" --industry beauty
affiliate creator-detail "cid_vn_cr_001"
affiliate creator-videos "cid_vn_cr_001"
affiliate creator-storyboard "cid_vn_cr_001" --product "Serum Centella B5"

# 4. Thẩm định sản phẩm Win & Tình báo FastMoss:
affiliate validate "https://www.tiktok.com/view/product/1729463065317050819"
affiliate win-engine audit "chuột ugreen"
affiliate win-engine scan --status "VÀO NGAY"
affiliate benchmark "https://www.fastmoss.com/vi/e-commerce/detail/1736384311671555227"
affiliate hotlist --limit 10
affiliate category-trends --limit 10

# 5. Tự động đóng gói dự án video sang VideoFactory (AIEV):
affiliate make-video "chuột công thái học ugreen"
affiliate video-projects

# 6. Chẩn đoán hệ thống & Báo cáo:
affiliate doctor
affiliate repair
affiliate creator-doctor
affiliate report
```

---

## 📱 4. Tiêu Chuẩn Báo Cáo Mobile-First (Bắt Buộc)

Khi xuất kết quả nghiên cứu Sản phẩm hoặc Creator cho người dùng:
1. **Executive Summary Đầu Trang**: 3 dòng tóm tắt đắt giá nhất (Vị thế, Hiệu suất thực tế, Vũ khí chuyển đổi).
2. **Không Lạm Dụng Bảng Rộng**: Thay thế bằng Bullet Points in đậm, thẻ card ngắn gọn, vừa vặn khung hình điện thoại.
3. **Bóc Tách Lời Thoại Đắt Giá**: Trích dẫn câu hook và câu xử lý từ chối bóc tách từ MLX Whisper.
4. **Proactive Follow-up Prompts**: Luôn kết thúc bằng 3 câu hỏi gợi ý hành động nghiên cứu tiếp theo.

---

## 🔗 5. Nguyên Tắc Bắt Buộc: Xác Minh Link Video Thật (Anti-Fake Link & Verification Gate)

1. **BẮT BUỘC KÈM LINK VIDEO GỐC ĐỂ DOUBLE-CHECK**:
   - Khi phân tích, trích xuất hoặc đề xuất video mẫu (KOC / đối thủ / top GMV), **BẮT BUỘC** phải đính kèm URL video thật có thể click được (TikTok canonical URL: `https://www.tiktok.com/@{handle}/video/{video_id}` hoặc Shopee/FastMoss URL).
2. **TỰ ĐỘNG KIỂM TRA ĐỘ TỒN TẠI TRƯỚC KHI GỬI (PROACTIVE EXISTENCE CHECK)**:
   - Phải tự động kiểm tra trạng thái HTTP 200 hoặc đối chiếu Video ID 19 chữ số có thật trong cơ sở dữ liệu đã verify (`verified_creator_intelligence.db`, `fastmoss_products.db`, `tiktok_creators.db`).
   - Nếu video bị xóa (404), ẩn (private) hoặc khóa: Phải ghi rõ trạng thái `[Video đã ẩn/xóa/private - ID: {id}]`.
3. **NGHIÊM CẤM TỰ BỊA LINK ẢO (ZERO-FAKE LINK POLICY)**:
   - Tuyệt đối không sinh ra URL giả lập ngẫu nhiên. Nếu chưa có link video thật được xác minh, phải nêu rõ: *"Chưa có link video trực tiếp được xác thực; chỉ có phân tích dựa trên dữ liệu ngành/tổng hợp từ sản phẩm"*.

