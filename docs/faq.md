# 🩺 Chẩn Đoán Hệ Thống & Câu Hỏi Thường Gặp (Diagnostics & FAQ)

---

## 🩺 1. Cẩm Nang Xử Lý Sự Cố (Doctor & Auto-Repair)

Khi gặp bất kỳ sự cố nào về kết nối database, quyền ghi file VideoFactory, hoặc phiên Chrome, bạn chỉ cần chạy công cụ chẩn đoán:

```bash
# Kiểm tra phiên làm việc & đăng nhập
affiliate status
affiliate login all

# Kiểm tra sức khỏe toàn diện
affiliate doctor

# Tự động khắc phục sự cố (Auto-Healing)
affiliate repair
```

### Các Thành Phần Được Kiểm Tra:
1. **Chrome Profile Bridge & Sessions**: Kiểm tra kết nối AppleScript, profile window (`Ultra` hoặc chỉ định), và phiên đăng nhập TikTok Shop, FastMoss, Shopee.
2. **SQLite Database**: Kiểm tra 6 cơ sở dữ liệu SQLite, chế độ WAL và tính toàn vẹn Foreign Keys.
3. **VideoFactory Bridge**: Kiểm tra thư mục `/video-projects` và quyền ghi file `meta.json`.
4. **MCP Configuration**: Kiểm tra đăng ký `affiliate-marketplace-mcp` trên các AI clients.

---

## ❓ 2. 10 Câu Hỏi Thường Gặp (FAQ)

### Q1: Tôi sử dụng lệnh `affiliate` hay `afflite`?
> Cả 2 lệnh đều hoạt động 100% tương đương nhau. `affiliate` là lệnh chính thức, còn `afflite` là alias tiện lợi được hỗ trợ toàn diện.

### Q2: Quản lý phiên đăng nhập TikTok Shop / FastMoss / Shopee như thế nào?
> Bạn chỉ cần chạy `affiliate login all` (hoặc `affiliate login tiktok`). Hệ thống sẽ tự động mở đúng Chrome Profile (`Ultra` hoặc `--chrome-profile`), phát hiện phiên làm việc và hướng dẫn bạn đăng nhập nếu phiên hết hạn hoặc gặp CAPTCHA.

### Q3: Thư mục dự án VideoFactory (AIEV) được tạo ra bao gồm những gì?
> Khi chạy `affiliate make-video <product_id>`, thư mục dự án được sinh tự động tại `/Volumes/Agency/VideoFactory/video-projects/<slug>` bao gồm:
> - `meta.json`: Định dạng JSON tiêu chuẩn VideoFactory với 6 cảnh quay CRO.
> - `hyperframes.json` & `index.html`: Cấu trúc đồ họa chuyển động HTML5/CSS3 HyperFrames 1080x1920 30fps.
> - `assets/hero.jpg`: Ảnh gốc sắc nét của sản phẩm.
> - `assets/transcript_tts.txt`: Lời thoại giọng đọc tiếng Việt theo từng mốc giây để đưa vào VieNeu-TTS / OmniVoice.

### Q4: Làm thế nào để thay đổi file SQLite `products.db` khi chạy trên máy khác?
> Bạn chỉ cần gán biến môi trường:
> ```bash
> export AFFLITE_DB_PATH="/duong_dan_moi/products.db"
> ```
> Toàn bộ CLI và MCP Server sẽ tự động trỏ đến đường dẫn mới mà không cần sửa code.

### Q5: Điểm Affiliate Win Score và Seller Health Score được tính theo công thức nào?
> - **Affiliate Win Score (0 - 10)**: Tính dựa trên 4 trọng số: Lượt bán đã kiểm chứng (35%), Điểm đánh giá sao (25%), Vùng giá chốt đơn nhanh Impulse Buy 150k-500k (20%), và Gian hàng Shopee Mall / Official Shop (20%).
> - **Seller Health Score (0 - 100)**: Đánh giá dựa trên: Đánh giá trung bình sao (35đ), Tỷ lệ giao hàng đúng hạn (25đ), Tỷ lệ hủy đơn thấp dưới 1% (20đ), Tốc độ phản hồi chat & lượng Followers (20đ).

### Q6: Có hỗ trợ câu lệnh sinh video cho Google Flow (Veo 3.1) không?
> Có. Kịch bản 6 cảnh trong `video-prompt` và `make-video` được thiết kế đặc biệt với các visual prompts chi tiết (Extreme close-up, 3D panning, 8k photorealistic, lighting setup) tương thích 100% với Google Flow (gflow CLI Veo 3.1).

### Q7: Tôi có thể tùy biến giọng đọc TTS trong VideoFactory không?
> Có. Mặc định hệ thống xuất kịch bản chuẩn hóa cho **VieNeu-TTS** (model tiếng Việt cực tự nhiên trên Apple Silicon MPS) và hỗ trợ switch sang Gemini Voice Engine thông qua tham số `voice_engine`.

### Q8: Hệ thống có bị giới hạn số lượng sản phẩm lưu trong database không?
> Không. SQLite với chế độ WAL (Write-Ahead Logging) có thể lưu trữ hàng triệu sản phẩm, hàng trăm nghìn reviews mà vẫn đảm bảo tốc độ truy vấn dưới 10ms.

### Q9: Làm sao để tích hợp máy chủ MCP vào Claude Code và Antigravity?
> Bạn chỉ cần cấu hình dòng lệnh `affiliate-marketplace-mcp` trong file `mcp_config.json` như hướng dẫn trong tài liệu [MCP Integration Guide](mcp-guide.md).

### Q10: Khi sàn thay đổi giao diện web thì việc bóc tách có bị lỗi không?
> Hệ thống áp dụng cơ chế bóc tách đa tầng (Multi-layered Parsing) kết hợp cả DOM Selectors và JSON-LD Structured Data nhúng sẵn trên trang. Nếu có sự cố, bạn chỉ cần chạy `affiliate doctor` để chẩn đoán.
