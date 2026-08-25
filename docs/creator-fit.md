# Bộ lọc creator phù hợp người hướng nội, thiên công nghệ

Tài liệu này chỉ điều chỉnh cách tuyển mẫu nghiên cứu. Nó không làm giảm các
điều kiện verified về URL TikTok, MP4, giỏ hàng và GMV/đơn hàng.

## Format được ưu tiên

1. `FACELESS_VOICEOVER`: quay tay, sản phẩm, màn hình hoặc góc bàn; lời dẫn được
   thu sau hoặc dùng giọng Adam.
2. `LOW_FACE_VLOG`: vlog đời thường, không phụ thuộc diễn xuất trực diện; sản
   phẩm xuất hiện tự nhiên và có thể gắn giỏ hàng.

Không suy đoán format từ caption. Chỉ gán format sau khi MP4 hoặc video TikTok
phát được và có khung hình đối chứng.

## Thứ tự tuyển creator

1. Creator cá nhân có showcase sản phẩm và lịch sử bán nhiều nhóm sản phẩm.
2. Không phải Brand Official, seller, shop bán lẻ hoặc kênh mang vai trò gian
   hàng.
3. Ưu tiên creator không phụ thuộc livestream, không cần studio/đội quay và có
   bối cảnh lặp lại được tại nhà, bàn làm việc hoặc khi đi đường.
4. Ưu tiên quy mô nhỏ hoặc vừa; follower chỉ là thông tin tham khảo, không phải
   tiêu chí xếp hạng.
5. Mỗi creator chỉ được chọn khi tìm thấy ít nhất ba video cùng ngành mục tiêu,
   mỗi video có doanh số/GMV quy trực tiếp cho video.

## Trạng thái đánh giá format

- `OBSERVED_FACELESS_VOICEOVER`: đã thấy hình ảnh và nghe/đọc transcript chứng
  minh quay sản phẩm rồi lồng tiếng.
- `OBSERVED_LOW_FACE_VLOG`: đã thấy hình ảnh chứng minh format vlog ít phụ thuộc
  nói trực diện.
- `NEEDS_MEDIA_REVIEW`: profile và commerce phù hợp nhưng MP4/video chưa phát
  được; không được mô tả như đã quan sát.
- `REJECTED_SELLER`: bio, handle hoặc hoạt động cho thấy đây là seller/shop.
- `REJECTED_FORMAT`: video phụ thuộc livestream, diễn xuất hoặc production khó
  tái tạo với persona mục tiêu.

## Nguyên tắc dữ liệu

- Con số ở cột doanh số sản phẩm không được dùng thay cho “Doanh số bán hàng qua
  video”.
- Khi trang chi tiết và bảng lịch sử creator khác nhau, giữ nguyên cả hai bằng
  chứng và đánh dấu xung đột; không tự chọn con số thuận lợi hơn.
- Thiếu MP4 thì dừng ở `BLOCKED_MEDIA`; không chạy STT, không viết CRO và không
  xuất bản verified.
