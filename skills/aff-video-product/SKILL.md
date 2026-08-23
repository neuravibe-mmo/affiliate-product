---
name: aff-video-product
description: Use to transform e-commerce product intelligence (Shopee/TikTok Shop), reviews, and media into ready-to-render VideoFactory (AIEV) project folders with 6 CRO scenes, TTS transcripts, and HyperFrames compositions.
---

# 🎬 Affiliate Product to VideoFactory Bridge (`aff-video-product`)
*Thuộc Plugin: **`afflite-master-connector`***

## Overview

**`aff-video-product`** là kỹ năng cầu nối khép kín biến toàn bộ dữ liệu nghiên cứu sản phẩm tiếp thị liên kết (Shopee / TikTok Shop) thành một **Dự án Video Hoàn Chỉnh trong VideoFactory (AIEV)** tại `/Volumes/Agency/VideoFactory/video-projects/<slug>/`:
1. **Truy xuất dữ liệu SQLite**: Lấy tự động thông số sản phẩm, biến thể, hình ảnh và 10-12 đánh giá thực tế (Social Proof) từ `/Volumes/Agency/Products/data/products.db`.
2. **Khởi tạo Video Project Bundle**: Tạo trọn bộ cấu trúc thư mục dự án gồm `meta.json`, `index.html`, `hyperframes.json`, và `assets/`.
3. **Cấu trúc 6 Scene chuẩn CRO Short-Form (45s, 1080x1920 @ 30fps)**:
   * **Scene 1 (3s)**: Viral Hook drama gây sốc ngăn người xem lướt qua.
   * **Scene 2 (7s)**: Problem & Nỗi đau thực tế (phòng tối, mỏi cổ tay, da bợt).
   * **Scene 3 (8s)**: Hero Product Reveal giới thiệu giải pháp độc quyền.
   * **Scene 4 (10s)**: Demo tính năng cốt lõi (nam châm, 360 màu RGB, silent click).
   * **Scene 5 (9s)**: Social Proof trích dẫn review 5 sao có kiểm chứng.
   * **Scene 6 (8s)**: Call to Action (CTA) Flash Sale & Voucher góc giỏ hàng.
4. **Đồng bộ Web Dashboard**: Mở và quản lý trực quan trên `http://video.localhost:8989` hoặc `http://localhost:6868`.

---

## 🎯 Khi Nào Sử Dụng (Triggers)

* Khi người dùng yêu cầu: *"Tạo video project cho sản phẩm này sang VideoFactory", "Chuyển dữ liệu review thành kịch bản video AI", "Tạo video affiliate cho đèn Photoolex / chuột Ugreen", "aff-video-product"*.
* Khi đã nghiên cứu xong sản phẩm trên Shopee/TikTok Shop và muốn xuất sang VideoFactory để render video hoàn chỉnh.

---

## 🏗️ Lệnh Thực Thi & Quản Lý

```bash
# 1. Tạo video project cho sản phẩm bất kỳ từ SQLite:
afflite make-video "tiktok_prod_1729463065317050819"
afflite make-video "shopee_ugreen_mouse_44426785177"

# 2. Xem danh sách tất cả các video projects đã tạo trong VideoFactory:
afflite video-projects

# 3. Mở Web UI VideoFactory để xem preview hoặc render:
# -> Truy cập: http://video.localhost:8989 hoặc http://localhost:6868
```

---

## 🔗 Liên Kết Hệ Sinh Thái
* **`afflite-master`**: Điều phối tìm kiếm và trích xuất dữ liệu sản phẩm.
* **`VideoFactory / AIEV`**: Nhận bundle dự án để HyperFrames và Remotion lắp ráp timeline và render ra file MP4.
