# Verified TikTok Shop Affiliate Creator Intelligence

Pipeline này chỉ nhận dữ liệu quan sát có đối chứng. Không có seed, fallback ID,
view/GMV mặc định, transcript template hoặc phân tích ánh sáng tự sinh.

## Điều kiện đầu vào cho mỗi video

1. URL canonical TikTok chứa Video ID 19 chữ số và MP4 cùng tên trong
   `data/raw_videos/`.
2. Ảnh bằng chứng profile cho thấy đây là Affiliate KOC, không phải seller hoặc
   Brand Official.
3. Ảnh/record FastMoss hoặc TikTok Affiliate/Creator Center cho thấy giỏ hàng,
   sản phẩm, GMV và số đơn; chỉ số phải có thời điểm và cửa sổ đo.
4. Manifest theo [verified-video-manifest.schema.json](../schemas/verified-video-manifest.schema.json).

## Quy trình

```bash
# Sau khi Browser MCP lưu queue có provenance, kiểm tra queue và nhận diện blocker.
bin/afflite creator-intel collect \
  --queue data/research_queue/introvert_tech_creator_candidates.json

# Xác minh manifest, cắt frame/WAV và chạy MLX Whisper nếu đã cài.
bin/afflite creator-intel ingest-verified --manifest data/manifests/<video-id>.json

# Sau khi kiểm duyệt hình/âm thanh, nạp analysis có timestamp + confidence.
bin/afflite creator-intel ingest-verified \
  --manifest data/manifests/<video-id>.json \
  --analysis-json data/analyses/<video-id>.json

# Xem trạng thái và lỗi bằng chứng.
bin/afflite creator-intel audit-verified

# Chỉ thành công khi đủ cohort 75 video/25 KOC theo phân bổ 5 ngành.
bin/afflite creator-intel export-verified
```

Để bật STT trên Apple Silicon, cài optional dependency trong môi trường dự án:

```bash
uv pip install -e '.[verified]'
```

Model mặc định là `mlx-community/whisper-large-v3-turbo`. Nếu package hoặc model
không tải được, video giữ ở `MEDIA_READY`; pipeline không dùng caption thay lời
thoại.

## Quy tắc lỗi

- CAPTCHA/WAF: `BLOCKED_WAF`, người dùng xử lý thủ công trong tab Browser MCP.
- Chưa đăng nhập/mất phiên FastMoss hoặc TikTok trong Browser MCP: `BLOCKED_AUTH`.
- Thiếu GMV, đơn, giỏ hàng, MP4 hoặc evidence: `BLOCKED_EVIDENCE`.
- Không đưa cookie, token hay mật khẩu vào manifest hoặc log.
- Các báo cáo trong `knowledge_base/verified/` không đọc database legacy.

## Browser MCP và VideoFactory

Thu thập commerce chạy trên phiên Browser MCP đã đăng nhập; CLI không gọi
Computer Use hay Chrome/AppleScript. Skill sản xuất nằm tại
`skills/verified-koc-videofactory/`. Nó chỉ tạo bundle khi pattern có tối thiểu
5 video `PUBLISHED` thuộc 3 KOC và mọi claim sản phẩm có tệp nguồn + SHA-256.
