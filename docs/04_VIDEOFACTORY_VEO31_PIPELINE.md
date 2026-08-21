# 🎬 Dây Chuyền Sản Xuất Video AI: VideoFactory & Google Flow (Veo 3.1)

> **Mục tiêu**: Tự động chuyển đổi dữ liệu sản phẩm thành các gói dự án video 45s độ nét cao, chuẩn đồ họa chuyển động HyperFrames và giọng đọc truyền cảm.

---

## 📐 1. Cấu Trúc 6 Cảnh Video CRO (Conversion-Rate Optimized)

```mermaid
gantt
    title Phân Bổ Thời Gian 45 Giây Trong Video Affiliate
    dateFormat  X
    axisFormat %s s

    section Kịch Bản 6 Cảnh
    Cảnh 1: Visual Hook Giật Gân (3s)       :active, 0, 3
    Cảnh 2: Khoét Sâu Nỗi Đau (7s)          : 3, 10
    Cảnh 3: Hero Reveal Sản Phẩm (8s)        : 10, 18
    Cảnh 4: Demo Tính Năng Độc Bản (10s)    : 18, 28
    Cảnh 5: Bằng Chứng Đánh Giá Thật (9s)    : 28, 37
    Cảnh 6: Kêu Gọi Mua Flash Sale (8s)     : 37, 45
```

---

## 🎨 2. Công Thức Viết Prompt Cho Google Flow (Veo 3.1)

Khi tạo video bằng AI Video Generator (Veo 3.1 / Midjourney / Flux), cấu trúc câu lệnh tuân thủ chuẩn 4 thành phần:

$$\text{Prompt} = \text{[Shot Type \& Camera Move]} + \text{[Subject \& Product Focus]} + \text{[Lighting \& Environment]} + \text{[Quality Tags]}$$

### Ví Dụ Thực Tế Cho 6 Cảnh:
1. **Cảnh 1 (Hook)**:
   > `Extreme close-up shot of a smartphone camera recording in a dark room with poor lighting, harsh unflattering shadows, skin looking pale, cinematic lighting frustration, 8k photorealistic.`
2. **Cảnh 2 (Problem)**:
   > `Split screen showing frustrating dim mobile video recording vs bright professional clean studio lighting, high contrast drama.`
3. **Cảnh 3 (Reveal)**:
   > `Smooth gliding macro camera pan around Photoolex mini RGB light, sleek modern gadget turning on with vibrant 360 degree RGB light glowing smoothly, 8k photorealistic.`
4. **Cảnh 4 (USP Demo)**:
   > `Hands-on demonstration showing magnetic back firmly attaching onto metallic shelf, adjusting color temperature from warm 2500K golden hour to crisp 9000K daylight.`
5. **Cảnh 5 (Social Proof)**:
   > `Verified customer 5-star rating overlay with floating golden stars, split-screen live camera skin bright test.`
6. **Cảnh 6 (CTA)**:
   > `Finger tapping the animated shopping cart icon on lower-left corner of the phone screen with discount voucher badge glowing, energetic motion.`

---

## 📁 3. Cấu Trúc Thư Mục Dự Án VideoFactory (AIEV)

Khi chạy lệnh `afflite make-video <product_id>`, thư mục dự án được sinh ra tại:
`/Volumes/Agency/VideoFactory/video-projects/<slug>`

```text
/video-projects/tiktok_photoolex_12345/
├── meta.json                # Metadata 6 cảnh CRO, thông số 1080x1920 30fps
├── hyperframes.json         # Danh sách scene IDs cho HyperFrames Engine
├── index.html               # Mã nguồn chuyển động HTML5/CSS3 HyperFrames
└── assets/
    ├── hero.jpg             # Ảnh đại diện sản phẩm sắc nét
    └── transcript_tts.txt   # Lời thoại phân đoạn theo giây cho VieNeu-TTS
```

---

## 🌐 4. Kiểm Tra Web Preview Thời Gian Thực

Bạn có thể xem trước giao diện động của video trực tiếp trên trình duyệt tại:
```
http://video.localhost:8989/videos/<project_slug>
```
Giao diện cho phép xem trước hiệu ứng gradient, typography, tỷ lệ hiển thị giá giảm và hình ảnh sản phẩm trước khi render bản MP4 hoàn chỉnh.
