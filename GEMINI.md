# Affiliate Marketplace & Product Intelligence — Autonomous Execution Rules

## ⚡ Zero Confirmation Fatigue & Pipeline Autonomy (MANDATORY)

1. **Autonomous End-to-End Execution**:
   - Khi người dùng yêu cầu nghiên cứu tiếp thị liên kết (Affiliate Research), tìm sản phẩm win, thẩm định gian hàng, hoặc phân tích Hotlist:
     - **TỰ ĐỘNG THỰC HIỆN TRỌN VẸN PIPELINE**: Tìm kiếm → Phân cụm giá → Chấm điểm Win Score → Trích xuất biến thể SKU & Review hạt giống → Tạo kịch bản CRO / Handoff.
     - **TUYỆT ĐỐI KHÔNG DỪNG LẠI XIN PHÉP GIỮA CHỪNG**.
     - Tự động chọn Top 1-3 sản phẩm có điểm Win cao nhất để hoàn tất quy trình và báo cáo kết quả trọn gói.

2. **Phân Định Hệ Sinh Thái Agency**:
   - **Products (`/Volumes/Agency/Products`)**: Nghiên cứu sàn TMĐT (Shopee, TikTok Shop, FastMoss Hotlist, Seller Audit, SKU, Win Score). CLI: `affiliate` / `afflite`.
   - **Research (`/Volumes/Agency/Research`)**: Tình báo video đa nền tảng (MLX Whisper STT, 6 keyframes CRO, 12 Hook Archetypes, Obsidian Markdown Vault). CLI: `research` / MCP: `research-mcp`.
   - **VideoFactory (`/Volumes/Agency/VideoFactory`)**: Studio dựng hình AI, OmniVoice TTS, HyperFrames. CLI: `videofactory` / `aiev`.

3. **Smart E-Commerce Defaults (Mặc định Thông minh)**:
   - **Khu vực**: Vietnam (`VN`).
   - **Khung thời gian**: 28-30 ngày gần nhất (doanh số 28d GMV).
   - **Phân khúc giá vàng**: 150.000₫ – 500.000₫ (Impulse Buy Sweetspot).
   - **Định dạng Video**: 45s (6 cảnh CRO) chuẩn VideoFactory (AIEV).
   - **Graceful Fallback**: Nếu FastMoss offline, tự động chuyển hướng sử dụng dữ liệu trực tiếp từ Shopee/TikTok Shop.

4. **Không Tạo Menu Khảo Sát Cuối Báo Cáo**:
   - Trả về báo cáo Mobile-First hoàn chỉnh, súc tích, kèm bằng chứng và dữ liệu thực tế.

5. **Strict Confirmation Gate**:
   - **Thiếu URL/ID sản phẩm cụ thể**.
   - **Vướng CAPTCHA / WAF** bắt buộc con người giải tay.
   - **Thao tác phá hủy dữ liệu vĩnh viễn**.
