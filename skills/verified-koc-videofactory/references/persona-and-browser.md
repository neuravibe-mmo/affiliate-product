# Persona và Browser MCP

## Persona mục tiêu

- Người hướng nội, thiên công nghệ, có thể tự quay tại bàn làm việc hoặc khi đi
  đường.
- Hai format được phép ưu tiên:
  - `FACELESS_VOICEOVER`: quay tay, sản phẩm, màn hình hoặc setup; lồng giọng
    Adam sau khi quay.
  - `LOW_FACE_VLOG`: vlog đời thường ít lộ mặt, sản phẩm xuất hiện tự nhiên và
    có gắn giỏ hàng.
- Không xếp hạng theo follower hay sao chép creator top một cách máy móc. Ưu
  tiên cách quay lặp lại được với một người, ít đạo cụ và ít diễn xuất.

## Quy trình Browser MCP

1. Mở FastMoss trong Browser MCP và xác nhận phiên đã đăng nhập, thị trường VN.
2. Tìm creator cá nhân phù hợp persona; mở profile và lịch sử video commerce.
3. Loại Brand Official, seller/shop bán lẻ, kênh livestream bán hàng là chính,
   hoặc creator không có bằng chứng affiliate.
4. Với mỗi creator, lấy ba video cùng ngành có URL TikTok thật và đơn/GMV quy
   trực tiếp cho video trong cùng một kỳ đo.
5. Mở URL TikTok từ FastMoss để xác nhận handle, caption, sản phẩm gắn kèm và
   media. Chỉ gán format sau khi xem/nghe được video.
6. Lưu screenshot/DOM snapshot và thời điểm thu thập theo Asia/Ho_Chi_Minh.

Nếu media đen/00:00, CAPTCHA, WAF hoặc hết phiên: ghi `BLOCKED_MEDIA`,
`BLOCKED_WAF` hoặc `BLOCKED_AUTH`, dừng batch và báo người dùng. Không chuyển
caption thành transcript và không mô tả format như đã quan sát.
