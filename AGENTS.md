# Affiliate Marketplace & Product Intelligence — Autonomous Execution Rules

## ⚡ Zero Confirmation Fatigue & Pipeline Autonomy (MANDATORY)

1. **Autonomous End-to-End Execution**:
   - Khi người dùng yêu cầu nghiên cứu tiếp thị liên kết (Affiliate Research), tìm sản phẩm win, thẩm định gian hàng, hoặc phân tích Hotlist:
     - **TỰ ĐỘNG THỰC HIỆN TRỌN VẸN PIPELINE**: Tìm kiếm → Phân cụm giá → Chấm điểm Win Score → Trích xuất biến thể SKU & Review hạt giống → Tạo kịch bản CRO / Handoff.
     - **TUYỆT ĐỐI KHÔNG DỪNG LẠI XIN PHÉP GIỮA CHỪNG**: Không hỏi những câu như *"Tôi đã tìm thấy 5 sản phẩm, bạn muốn tôi cào chi tiết sản phẩm nào?"*.
     - Tự động chọn Top 1-3 sản phẩm có điểm Win cao nhất để hoàn tất quy trình và báo cáo kết quả trọn gói.

2. **Phân Định Trách Nhiệm Với Dự Án `/Volumes/Agency/Research`**:
   - **Products (`/Volumes/Agency/Products`)**: Tập trung nghiên cứu sàn TMĐT (Shopee, TikTok Shop, FastMoss Hotlist, Seller Audit, SKU Variants, Reviews hạt giống, Win Score).
   - **Research (`/Volumes/Agency/Research`)**: Chịu trách nhiệm bóc tách sâu video media (MLX Whisper STT trên Apple Silicon, 6 keyframes CRO, nhận diện 12 Hook Archetypes, lưu trữ SQLite FTS5 và xuất Obsidian Markdown Vault).
   - **VideoFactory (`/Volumes/Agency/VideoFactory`)**: Chịu trách nhiệm dựng hình, tổng hợp giọng nói OmniVoice và render video thành phẩm.

3. **Smart E-Commerce Defaults (Mặc định Thông minh)**:
   - **Khu vực**: Vietnam (`VN`).
   - **Khung thời gian**: 28-30 ngày gần nhất (doanh số 28d GMV).
   - **Phân khúc giá vàng**: 150.000₫ – 500.000₫ (Impulse Buy Sweetspot).
   - **Định dạng Video**: 45s (6 cảnh CRO) chuẩn VideoFactory (AIEV).
   - **Graceful Fallback**: Nếu FastMoss offline, tự động chuyển hướng sử dụng dữ liệu trực tiếp từ Shopee/TikTok Shop.

4. **Không Tạo Menu Khảo Sát Cuối Báo Cáo**:
   - Không chèn các câu hỏi dạng trắc nghiệm *"Bạn muốn làm gì tiếp theo? 1. ... 2. ... 3. ..."* ở cuối mỗi câu trả lời. Trả về kết quả hoàn chỉnh, súc tích và có thể hành động được ngay.

5. **Chỉ Hỏi Lại Khi Thực Sự Cần Thiết (Strict Gating)**:
   - **Thiếu URL/ID sản phẩm cụ thể**: Người dùng yêu cầu phân tích một sản phẩm cụ thể nhưng chưa cung cấp link/ID và không tìm thấy trong database local.
   - **Vướng CAPTCHA / WAF**: Trình duyệt Chrome bị chặn Cloudflare/WAF cần con người xác thực thủ công.
   - **Thao tác phá hủy dữ liệu**: Xóa hoặc reset các file database SQLite (`products.db`, `fastmoss_products.db`, `tiktok_creators.db`).
