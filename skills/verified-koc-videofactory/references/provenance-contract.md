# Hợp đồng provenance cho brief VideoFactory

Brief dùng `evidence-videofactory-brief@1` và phải qua validator trong
`afflite.creator_intelligence.videofactory_skill`.

## Pattern source

- Ít nhất 5 Video ID TikTok 19 chữ số, không trùng.
- Ít nhất 3 creator riêng biệt.
- Tất cả video ở trạng thái `PUBLISHED`, cùng niche và `hook_archetype`.
- Mỗi cảnh có citation `{video_id, evidence, timestamp_sec}`; `evidence` chỉ là
  `transcript`, `analysis` hoặc `keyframe`.

## Product facts

Mỗi fact có `key`, `value`, `source_path`, `sha256`. `source_path` là tệp bằng
chứng nằm trong workspace. Hash phải khớp tại thời điểm build. Fact được phép là
spec, vật liệu, kích thước, giá snapshot hoặc điều kiện ưu đãi quan sát được;
không dùng kiến thức nhớ lại của AI.

## Sáu cảnh

Timeline liên tục, tổng 10–90 giây, mỗi cảnh có:

- `scene_num`, `name`, `start_time`, `end_time`;
- `visual_prompt`, `voiceover_vi`, `subtitle`, `sfx`, `motion`;
- `text_origin: AI_ADAPTED_FROM_VERIFIED_PATTERN`;
- `claim_keys` và `citations`.

Voiceover/subtitle có claim số phải dẫn fact. Cảnh 6/CTA luôn phải dẫn ít nhất
một fact để tránh tự bịa giá, voucher hoặc công dụng.

## Ranh giới ý nghĩa

Citation chứng minh cấu trúc sáng tạo đã được quan sát, không chứng minh claim
sản phẩm mới. Product fact chứng minh claim sản phẩm, không chứng minh hiệu quả
chuyển đổi. Cả hai loại nguồn đều cần thiết để tạo brief.
