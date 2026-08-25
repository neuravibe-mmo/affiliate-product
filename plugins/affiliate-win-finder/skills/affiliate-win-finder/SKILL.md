---
name: affiliate-win-finder
description: Tìm và thẩm định Top 10 sản phẩm tiếp thị liên kết tại Việt Nam bằng FastMoss, TikTok Shop và Shopee.
---

# Affiliate Win Finder

Plugin chạy trên macOS với Chrome và lưu dữ liệu cục bộ tại `~/Library/Application Support/AffiliateWinFinder/data` (hoặc `AFFILIATE_WIN_FINDER_DATA_DIR`).

Khi người dùng yêu cầu tìm sản phẩm affiliate, gọi `discover_winning_products` với từ khóa tiếng Việt và tối đa 10 kết quả.

- Chỉ mô tả một sản phẩm là **WIN** khi kết quả có `status: success` và `verdict: WIN`.
- Nếu nhận `partial_failure` hoặc `no_qualified_candidates`, nêu rõ nguồn nào thiếu/lỗi hoặc chưa đạt chuẩn; không suy luận rằng sản phẩm thắng.
- Với sản phẩm người dùng chọn, gọi `get_winning_product_details` để trình bày SKU, hook, dữ liệu bán hàng, hoa hồng và link chứng cứ.
- Dùng `get_market_opportunity` khi cần xác định quadrant thị trường, kênh nên ưu tiên và vùng giá chuyển đổi.
- Dùng `get_ai_video_patterns` khi cần đề xuất hook/video mẫu có ROAS cao theo ngành hàng.
- Không bịa link affiliate. Link nguồn là bằng chứng nghiên cứu; người dùng vẫn cần xác nhận chương trình affiliate khả dụng trên sàn.
