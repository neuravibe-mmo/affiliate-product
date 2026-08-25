# 🚀 Hướng Dẫn Bắt Đầu Nhanh (Getting Started Guide)

> **Mục tiêu**: Cài đặt và vận hành cỗ máy Affiliate Marketplace Connector trong vòng **5 phút**.

---

## 📋 1. Yêu Cầu Hệ Thống (Prerequisites)

* **Hệ điều hành**: macOS (khuyến nghị cho Chrome AppleScript bridge), Linux hoặc Windows (WSL2).
* **Python**: Phiên bản **3.9+** (đã kiểm thử tương thích 3.9, 3.10, 3.11, 3.12, 3.13, 3.14).
* **Git** & **Pip** / **uv**.
* **Google Chrome**: Dùng để bóc tách biến thể Select Options và reviews có media.

---

## 💻 2. Cài Đặt Từng Bước (Step-by-Step Installation)

### Bước 1: Clone Repository
```bash
git clone https://github.com/tody-agent/affiliate-marketplace-connector.git
cd affiliate-marketplace-connector
```

### Bước 2: Cài Đặt Dưới Dạng Gói CLI (Editable Mode)
```bash
pip install -e .
```

Sau khi cài đặt xong, bạn có thể kiểm tra các lệnh console đã được đăng ký:
```bash
afflite --help
shopee-cli doctor
```

---

## ⚙️ 3. Cấu Hình Biến Môi Trường (Tùy Chọn)

Mặc định hệ thống tự động lưu trữ dữ liệu tại thư mục `data/products.db` bên trong repo. Nếu bạn muốn chuyển database hoặc thư mục xuất video, hãy thêm vào file `~/.zshrc` hoặc `~/.bashrc`:

```bash
# Đường dẫn file SQLite lưu trữ dữ liệu tập trung
export AFFLITE_DB_PATH="/Volumes/Agency/Products/data/products.db"

# Thư mục xuất các dự án VideoFactory (AIEV)
export VIDEOFACTORY_PROJECTS_DIR="/Volumes/Agency/VideoFactory/video-projects"
```

---

## 🧪 4. Chạy Thử 3 Lệnh Cơ Bản Đầu Tiên

```mermaid
sequenceDiagram
    autonumber
    actor User as Bạn (MMO Creator)
    participant CLI as afflite CLI
    participant Engines as Shopee & TikTok Engines
    participant DB as SQLite products.db
    participant VF as VideoFactory Folder

    User->>CLI: afflite search all "chuột công thái học"
    CLI->>Engines: Quét dữ liệu 2 sàn & tính Win Score
    Engines->>DB: Lưu search_sessions & search_results
    DB-->>CLI: Trả về Top 3 sản phẩm Win Score > 9.0
    CLI-->>User: In bảng xếp hạng trực quan

    User->>CLI: afflite make-video <product_id>
    CLI->>DB: Lấy specs, variants, 10+ seed reviews
    CLI->>VF: Tạo meta.json, index.html, hero.jpg, transcript_tts.txt
    VF-->>User: Sẵn sàng Web Preview tại http://video.localhost:8989
```

### 1. Quét tìm sản phẩm Win:
```bash
afflite search all "chuột công thái học"
```

### 2. Xem báo cáo tổng hợp các sản phẩm đã phân tích:
```bash
afflite report
```

### 3. Đóng gói ngay 1 dự án VideoFactory 45s:
```bash
afflite make-video "tiktok_prod_1729463065317050819"
```

---

## 🩺 5. Kiểm Tra Sức Khỏe Hệ Thống

Để đảm bảo kết nối CSDL, quyền ghi file và phiên Chrome đang hoạt động hoàn hảo:
```bash
afflite doctor
```

Kết quả trả về:
```text
🩺 AFFLITE SYSTEM DIAGNOSTIC (DOCTOR)
  • Overall Status: OPTIMAL_HEALTH
  • Database: PASS (10 tables verified, WAL mode active)
  • VideoFactory Bridge: PASS (Write permissions OK)
  • Chrome Stream: PASS (Chrome session ready)
```

---

## ➡️ Bước Tiếp Theo
* [Tích Hợp MCP Server Cho AI Assistant](02_MCP_INTEGRATION_GUIDE.md)
* [Tư Duy MMO Kiếm Tiền Tự Động & Scale 50-100 Kênh](03_MMO_SCALE_AUTOMATION_PLAYBOOK.md)
* [Quy Trình Tạo Video Chuẩn Veo 3.1 & VideoFactory](04_VIDEOFACTORY_VEO31_PIPELINE.md)
