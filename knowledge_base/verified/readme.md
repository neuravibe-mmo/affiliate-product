# Verified Knowledge Base

Trạng thái hiện tại: **3/75 video PUBLISHED** — **1/25 KOC đủ 3 video**.

Không có dữ liệu mô phỏng trong thư mục này. Báo cáo video, creator, niche và
playbook chỉ được tạo bởi `creator-intel export-verified` sau khi toàn bộ cổng
URL/MP4/KOC/giỏ hàng/GMV/đơn/STT/analysis/hash đã đạt.

Kho mock cũ được giữ riêng trong `knowledge_base/quarantine_mock/` để truy vết và
không được dùng làm đối chứng nghiên cứu.

## Research queue hiện tại

- 2 KOC ứng viên, 6 URL TikTok thật có snapshot đơn/GMV từ FastMoss.
- 3 seller/shop đã bị loại và lưu lý do trong queue.
- `@riviulv1`: 3/3 video công nghệ đã có MP4, keyframe, WAV, transcript, CRO và
  trạng thái `PUBLISHED`. Format quan sát: faceless/low-face voiceover tại phòng
  ngủ và góc setup.
- `@him_zhen9`: 3 video FMCG vẫn `BLOCKED_MEDIA`; chưa có transcript hoặc CRO.
- Queue: `data/research_queue/introvert_tech_creator_candidates.json`.

Skill VideoFactory có provenance nằm tại `skills/verified-koc-videofactory/`.
Research queue không thể mở khóa sản xuất; chỉ pattern từ ít nhất 5 video
`PUBLISHED` thuộc tối thiểu 3 KOC mới được tạo bundle.
