# Affiliate Marketplace & Video Factory — Autonomous Execution Rules

## ⚡ Zero Confirmation Fatigue & Pipeline Autonomy (MANDATORY)

1. **Autonomous End-to-End Execution**:
   - Khi người dùng yêu cầu nghiên cứu tiếp thị liên kết (Affiliate Research), tìm sản phẩm win, thẩm định gian hàng, phân tích KOC/Creator, render video, tạo kịch bản AI, hoặc bất kỳ tác vụ nào trong workspace `/Volumes/Agency` (bao gồm `Products` và `VideoFactory`):
     - **TỰ ĐỘNG THỰC HIỆN TRỌN VẸN PIPELINE**: Tìm kiếm / Truy vấn → Trích xuất dữ liệu → Đọc/Ghi SQLite → Tạo kịch bản CRO → Render/Build asset VideoFactory.
     - **TUYỆT ĐỐI KHÔNG DỪNG LẠI XIN PHÉP GIỮA CHỪNG**: Không hỏi những câu như "Tôi có nên tiếp tục?", "Bạn có duyệt bước này không?", "Tôi nên chọn sản phẩm nào?".
     - Tự động chọn giải pháp / sản phẩm / kịch bản tối ưu nhất theo smart defaults để hoàn tất và báo cáo kết quả trọn gói.

2. **Smart Engineering & E-Commerce Defaults (Mặc định Thông minh)**:
   - **Khu vực**: Vietnam (`VN`).
   - **Khung thời gian**: 28-30 ngày gần nhất (doanh số 28d GMV).
   - **Phân khúc giá vàng**: 150.000₫ – 500.000₫ (Impulse Buy Sweetspot).
   - **Định dạng Video**: 45s (6 cảnh CRO) chuẩn VideoFactory (AIEV) / OmniVoice / HyperFlow.
   - **Graceful Fallback**: Nếu một nguồn dữ liệu (FastMoss, TikTok API...) offline, tự động chuyển hướng sử dụng dữ liệu cục bộ hoặc nguồn thay thế (Shopee, Local SQLite) mà không làm gián đoạn luồng công việc.

3. **Không Tạo Menu Khảo Sát Cuối Báo Cáo**:
   - Không chèn các câu hỏi khảo sát / menu trắc nghiệm vô bổ ("Bạn muốn làm gì tiếp theo? 1. ... 2. ...") ở cuối câu trả lời.
   - Trả về báo cáo Mobile-First hoàn chỉnh, súc tích, kèm bằng chứng và dữ liệu thực tế.

4. **Strict Confirmation Gate — CHỈ HỎI LẠI KHI**:
   - **Thiếu URL/ID sản phẩm/creator cụ thể**: Người dùng yêu cầu phân tích một đối tượng cụ thể nhưng không có URL/ID và không tìm thấy trong bất kỳ database nào.
   - **Vướng CAPTCHA / WAF**: Trình duyệt Chrome bị chặn Cloudflare/WAF bắt buộc con người giải tay.
   - **Thao tác phá hủy vĩnh viễn dữ liệu (Destructive Actions)**: Lệnh `rm -rf` trên thư mục dữ liệu, `DROP TABLE/DATABASE`, `git push --force`, `git reset --hard`.
