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

## 💻 3. Các Lệnh CLI Thông Dụng (`afflite`)

```bash
# 1. Tìm kiếm sản phẩm tiềm năng đa sàn:
bin/afflite search all "chuột công thái học"
bin/afflite search shopee "bàn phím cơ"
bin/afflite search tiktok "đèn quay tiktok"

# 2. Thẩm định gian hàng / nhà bán hàng:
bin/afflite seller shopee "Ugreen Official Mall"
bin/afflite seller tiktok "Photoolex Official Store"

# 3. Khám phá & phân tích KOC / Creator TikTok Affiliate:
bin/afflite creator-rankings --industry beauty --period week
bin/afflite creator-search "skincare da dầu" --industry beauty
bin/afflite creator-detail "cid_vn_cr_001"
bin/afflite creator-videos "cid_vn_cr_001"
bin/afflite creator-storyboard "cid_vn_cr_001" --product "Serum Centella B5"

# 4. Thẩm định sản phẩm Win & Tình báo FastMoss:
bin/afflite validate "https://www.tiktok.com/view/product/1729463065317050819"
bin/afflite benchmark "https://www.fastmoss.com/vi/e-commerce/detail/1736384311671555227"
bin/afflite hotlist --industry beauty --limit 10
bin/afflite category-trends --limit 10

# 5. Tự động đóng gói dự án video sang VideoFactory (AIEV):
bin/afflite make-video "chuột công thái học ugreen"

# 6. Chẩn đoán hệ thống & Báo cáo:
bin/afflite doctor
bin/afflite creator-doctor
bin/afflite report
```

