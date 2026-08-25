---
name: verified-koc-videofactory
description: Nghiên cứu ngách và kịch bản TikTok Shop Affiliate KOC Việt Nam từ dữ liệu thật, rồi đóng gói brief VideoFactory có provenance. Dùng khi người dùng muốn học format faceless lồng giọng Adam hoặc vlog ít lộ mặt, tổng hợp pattern KOC, hoặc sản xuất video hàng loạt mà không được phép bịa ID, số bán, claim, transcript hay CTA.
---

# Verified KOC VideoFactory

Skill này có hai chế độ tách biệt: nghiên cứu và sản xuất. Không dùng research
queue để viết kịch bản; chỉ video `PUBLISHED` trong verified DB mới được mở khóa
pattern sản xuất.

## 1. Nghiên cứu bằng Browser MCP

- Dùng Browser MCP trên phiên FastMoss đã đăng nhập; không dùng Computer Use,
  trình duyệt Playwright riêng, cookie hoặc token do người dùng cung cấp.
- Tuyển creator theo `references/persona-and-browser.md`.
- Lưu URL TikTok canonical, ID 19 chữ số, caption gốc, snapshot đơn/GMV, kỳ đo,
  thời điểm và tệp bằng chứng. Không suy đoán format từ caption.
- Nếu TikTok/FastMoss không phát media, gặp CAPTCHA/WAF hoặc mất phiên, ghi trạng
  thái block chính xác và dừng batch đó. Không viết transcript, CRO hay kịch bản
  thay thế.
- Có thể kiểm tra queue mà không mở khóa sản xuất:

```bash
python -m afflite.cli creator-intel collect \
  --queue data/research_queue/introvert_tech_creator_candidates.json
```

## 2. Ingest và phân tích verified

Tiếp tục bằng `creator-intel ingest-verified` theo manifest thật. Mỗi video phải
có MP4, bằng chứng KOC, bằng chứng gắn sản phẩm/giỏ hàng và snapshot commerce.
FFmpeg/STT/CRO phải dẫn về media thật; thiếu media thì giữ `BLOCKED_MEDIA`.

Không chạy các luồng legacy `creator-intel seed`, `creator-intel script`,
`creator-storyboard` hoặc `afflite make-video` cho kho verified vì các luồng đó
không bảo đảm provenance.

## 3. Chọn pattern đủ điều kiện

```bash
python -m afflite.cli creator-intel list-patterns \
  --verified-db data/verified_creator_intelligence.db \
  --niche Tech
```

Chỉ dùng pattern được lệnh này trả về: ít nhất 5 video `PUBLISHED` thuộc ít nhất
3 KOC, cùng niche và cùng hook archetype. Nếu danh sách rỗng, báo thiếu bằng
chứng và không tạo kịch bản.

## 4. Soạn brief có provenance

Đọc `references/provenance-contract.md` trước khi viết brief. Dùng schema
`schemas/evidence-videofactory-brief.schema.json`.

- Chọn `FACELESS_VOICEOVER` cho cảnh quay tay/sản phẩm/setup và voice profile
  `Adam`; chọn `LOW_FACE_VLOG` cho vlog đời thường ít phụ thuộc nói trực diện.
- Lời thoại mới phải ghi `AI_ADAPTED_FROM_VERIFIED_PATTERN`; không mạo nhận là
  transcript của KOC.
- Mỗi cảnh dẫn ít nhất một transcript, analysis hoặc keyframe thật bằng Video ID
  và timestamp.
- Mọi claim sản phẩm lấy từ tệp nguồn cục bộ có SHA-256. Mọi số liệu trong lời
  thoại/subtitle phải khai báo `claim_keys`; CTA cũng phải dẫn fact.
- Không dùng GMV, đơn hàng hay view của KOC làm claim bán hàng cho sản phẩm mới.

## 5. Đóng gói cho VideoFactory

```bash
python -m afflite.cli creator-intel build-videofactory \
  --brief data/production_briefs/<brief>.json \
  --verified-db data/verified_creator_intelligence.db
```

Khi gate đạt, bundle nằm trong
`videofactory_projects/verified_generated/<project_id>/` gồm `project.json`,
`scenes_manifest.json`, `tts/voiceover.json` và `provenance.json`. Trạng thái chỉ
là `brief_ready`; việc render là bước riêng của VideoFactory.

## 📱 6. Tiêu Chuẩn Trình Bày Nghiên Cứu Mobile-First & Xác Minh Link Video Thật

Khi báo cáo tổng hợp KOC hoặc trích xuất pattern kịch bản:
- **Executive Summary Đầu Trang**: 3 dòng tóm tắt đắt giá nhất (Vị thế, Hiệu suất thực tế, Vũ khí chuyển đổi).
- **Kèm Link Video Thật Để Double-Check**: Mọi video được phân tích hoặc dùng làm benchmark phải có link TikTok canonical `https://www.tiktok.com/@{handle}/video/{video_id}` có thể click được.
- **Tự Động Kiểm Tra Link Tồn Tại**: Phải chủ động kiểm tra HTTP 200 / Video ID 19 số trong SQLite verified DB trước khi trả về. Nếu video đã bị xóa/ẩn/private, phải ghi chú rõ `[Video đã ẩn/xóa/private]`.
- **Tránh Bảng Rộng**: Dùng danh sách gạch đầu dòng, thẻ card dọc, in đậm từ khóa để dễ đọc trên điện thoại.
- **Trích Dẫn Lời Thoại Thật (Verbatim Quotes)**: Ghi rõ timestamp và câu nói nguyên bản từ MLX Whisper.
- **Thực thi Trọn Vẹn**: Cung cấp đầy đủ kết luận, không bắt người dùng dừng lại trả lời các câu hỏi lựa chọn hiển nhiên.


## Fail closed & Anti-Fake Policy

Mọi trường bắt buộc bị thiếu, URL/ID lệch, URL video giả lập/không tồn tại, nguồn/hash sai, pattern chưa đủ 5/3, citation không khớp timestamp hoặc claim không có fact đều phải trả lỗi. Tuyệt đối KHÔNG tự bịa URL, ID, giá, ưu đãi, lượt bán, thông số, CTA, SFX hay lời thoại.
