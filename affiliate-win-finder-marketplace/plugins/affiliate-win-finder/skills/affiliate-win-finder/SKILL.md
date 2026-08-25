---
name: affiliate-win-finder
description: Tìm và thẩm định tới Top 100 sản phẩm affiliate VN, ưu tiên cơ hội cho creator mới.
---

# Affiliate Win Finder (Legacy entrypoint)

Plugin chạy trên macOS với Chrome và lưu dữ liệu cục bộ tại `~/Library/Application Support/AffiliateWinFinder/data` (hoặc `AFFILIATE_WIN_FINDER_DATA_DIR`).

Khi người dùng yêu cầu bất kỳ công việc affiliate nào, ưu tiên `$affiliate-using` và gọi `run_affiliate_job`. Trả tới Top 100, xếp trước sản phẩm có `new_creator_fit: RECOMMENDED`.

- Chỉ mô tả một sản phẩm là **WIN** khi kết quả có `status: success` và `verdict: WIN`.
- Nếu nhận `partial_failure` hoặc `no_qualified_candidates`, nêu rõ nguồn nào thiếu/lỗi hoặc chưa đạt chuẩn; không suy luận rằng sản phẩm thắng.
- Với sản phẩm người dùng chọn, gọi `get_winning_product_details` để trình bày SKU, hook, dữ liệu bán hàng, hoa hồng và link chứng cứ.
- Dùng các skill JTBD chuyên biệt khi người dùng yêu cầu trực tiếp PDP, seller, creator hoặc FastMoss dataset.
- Không bịa link affiliate. Link nguồn là bằng chứng nghiên cứu; người dùng vẫn cần xác nhận chương trình affiliate khả dụng trên sàn.
