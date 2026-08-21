# Design Specification: E-Commerce AI Video Generator Bridge (`aff-video-product`)

## 1. Overview
Skill **`aff-video-product`** (thuộc plugin `afflite-master-connector`) là cầu nối hoàn thiện chu trình khép kín giữa **Nghiên Cứu Sản Phẩm Tiếp Thị Liên Kết** (Shopee / TikTok Shop) và **Hệ Thống Dựng Video Tự Động VideoFactory (AIEV)** tại `/Volumes/Agency/VideoFactory` (`http://video.localhost:8989`):
1. **Đọc Dữ Liệu Sản Phẩm Chuẩn Hoá**: Truy xuất từ SQLite `/Volumes/Agency/Products/data/products.db` (Thông số, 5 SKU, 10-12 review hạt giống có video/ảnh, 3 hooks mở đầu).
2. **Tự Động Sinh Dự Án VideoFactory (AIEV)**: Tạo trọn vẹn thư mục dự án tại `/Volumes/Agency/VideoFactory/video-projects/<slug_san_pham>/`.
3. **Cấu Trúc `meta.json` 6 Phân Cảnh Chuẩn CRO**: Thiết lập timeline chuẩn 45s (9:16 Vertical 1080x1920 @ 30fps) gồm: Hook 3s, Problem, Hero Product Reveal, Tính Năng Độc Quyền / B-Roll Demo, Lời Chứng Thực Đánh Giá Thực Tế (Social Proof), Kêu Gọi Mua Hàng (CTA Flash Sale).
4. **Đồng Bộ Kho Tài Nguyên (Asset Bundle)**: Tự động copy ảnh/video review, ảnh sản phẩm chất lượng cao vào thư mục `assets/` của dự án.
5. **Kịch Bản Giọng Đọc & SFX**: Sinh transcript kèm thẻ dừng nghỉ tự nhiên cho engine VieNeu-TTS / Gemini TTS và danh mục hiệu ứng âm thanh Sound Effects.

---

## 2. Luồng Chuyển Giao Dữ Liệu Khép Kín (Data Flow)

```mermaid
sequenceDiagram
    participant User as Người Dùng / Agent
    participant Afflite as afflite CLI (aff-video-product)
    participant DB as SQLite (products.db)
    participant VF as VideoFactory (/Volumes/Agency/VideoFactory)
    participant UI as VideoFactory Web UI (:8989 / :6868)

    User->>Afflite: afflite make-video <product_id>
    Afflite->>DB: Lấy full specs, reviews có media, hooks, giá
    Afflite->>VF: Tạo /video-projects/<slug_san_pham>/
    Afflite->>VF: Ghi meta.json (6 scenes, TTS transcript, SFX)
    Afflite->>VF: Copy hero.jpg + review proofs vào /assets/
    Afflite->>VF: Ghi index.html & hyperframes.json
    Afflite->>User: Thông báo hoàn tất + Đường dẫn mở trên Web UI
    User->>UI: Mở http://video.localhost:8989 kiểm tra & Render MP4
```

---

## 3. Cấu Trúc Dự Án Video Sinh Ra Trong VideoFactory

Mỗi sản phẩm khi được kích hoạt sẽ tạo thành một folder độc lập chuẩn HyperFrames & Remotion:

```
/Volumes/Agency/VideoFactory/video-projects/<slug_san_pham>/
├── meta.json                     # Cấu hình project, 6 scenes, voiceover, SFX, 1080x1920
├── hyperframes.json              # Khai báo scene HyperFrames
├── index.html                    # Boilerplate kinetic typography & animation
├── assets/
│   ├── hero.jpg                  # Ảnh sản phẩm chất lượng cao
│   ├── review_proof_1.jpg        # Ảnh chụp đánh giá thực tế #1
│   ├── review_proof_2.jpg        # Ảnh chụp đánh giá thực tế #2
│   ├── transcript_tts.txt        # Lời thoại phân đoạn có nhãn giọng đọc
│   └── storyboards.json          # Storyboard chi tiết từng giây
└── renders/                      # Nơi chứa các đoạn render MP4 sau này
```

---

## 4. Tích Hợp CLI Toàn Cục `afflite`

* `afflite make-video <product_id>`: Tự động tạo project VideoFactory từ sản phẩm trong SQLite.
* `afflite video-projects`: Liệt kê tất cả các video projects đã được tạo trong VideoFactory.

---

## 5. Kế Hoạch Triển Khai
1. **Module `afflite/video_factory_bridge.py`**: Xử lý logic tạo project, sinh `meta.json`, `index.html`, copy asset.
2. **Cập nhật `afflite/cli.py`**: Bổ sung lệnh `make-video` và `video-projects`.
3. **Đóng gói `aff-video-product`**:
   * `~/.gemini/config/plugins/afflite-master-connector/skills/aff-video-product/SKILL.md`
   * Mirror sang `~/.gemini/config/skills/aff-video-product/SKILL.md`
   * Đăng ký vào `cm-skill-index` (Growth Swarm).
4. **Kiểm thử thực tế**: Tạo tự động 2 Video Projects trong VideoFactory cho cả sản phẩm Shopee (Chuột Ugreen) và TikTok Shop (Đèn Photoolex RGB).
