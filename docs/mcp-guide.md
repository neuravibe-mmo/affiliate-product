# 🤖 Hướng Dẫn Tích Hợp Máy Chủ MCP Server (`affiliate-marketplace-mcp`)

> **Model Context Protocol (MCP)** là giao thức mở cho phép các trợ lý AI (Google Antigravity, Claude Code, Cursor, Codex, OpenClaw) gọi trực tiếp các công cụ tiếp thị liên kết đa sàn qua kết nối JSON-RPC 2.0 an toàn.

---

## ⚡ 1. Danh Sách 9 Công Cụ MCP Native (`tools/list`)

```mermaid
graph LR
    subgraph MCP Server: affiliate-marketplace-mcp
        T1[search_affiliate_products]
        T2[audit_seller]
        T3[extract_product_intelligence]
        T4[get_seed_reviews]
        T5[create_videofactory_project]
        T6[generate_video_storyboard]
        T7[query_marketplace_database]
        T8[marketplace_doctor]
        T9[marketplace_repair]
    end

    AI[AI Assistant / Agent] -->|JSON-RPC Request| T1 & T2 & T3 & T4 & T5 & T6 & T7 & T8 & T9
```

| Tên Tool | Mô Tả Chức Năng | Input Schema (Tham Số) | Output (Kết Quả Trả Về) |
|---|---|---|---|
| `search_affiliate_products` | Tìm kiếm sản phẩm tiềm năng đa sàn, bung từ khóa và xếp hạng theo Win Score. | `query` (str, bắt buộc), `platform` (`all` \| `shopee` \| `tiktok`) | Danh sách sản phẩm, giá bán, lượt bán, điểm Win. |
| `audit_seller` | Thẩm định uy tín gian hàng (Shopee Mall / TikTok Official), tỷ lệ hủy đơn, tỷ lệ giao đúng hạn, voucher. | `shop` (str), `platform` (`shopee` \| `tiktok`) | Điểm Seller Health Score (0-100), chi tiết chỉ số vận hành. |
| `extract_product_intelligence` | Bóc tách thông số kỹ thuật PDP, 5 SKU từ drawer *Select options* và 10+ reviews có video/ảnh. | `url` (str) | Toàn bộ biến thể, giá từng SKU, reviews gắn thẻ nỗi đau. |
| `get_seed_reviews` | Lọc reviews hạt giống theo Pain Points & Objections để làm bằng chứng kịch bản video. | `product_id` (str), `has_media_only` (bool), `limit` (int) | Danh sách review kèm link ảnh/video thực tế. |
| `create_videofactory_project` | Đóng gói trọn gói thư mục dự án VideoFactory (AIEV) chuẩn `meta.json` và kịch bản 6 cảnh. | `product_id` (str), `voice_engine` (`VieNeu-TTS` \| `Gemini`) | Đường dẫn thư mục dự án & URL Web Preview. |
| `generate_video_storyboard` | Sinh kịch bản 6 cảnh 45s (PAS/AIDA) và câu lệnh sinh ảnh/video chuẩn Veo 3.1. | `product_id` (str) | Chi tiết 6 cảnh (Visual prompt, Lời thoại tiếng Việt). |
| `query_marketplace_database` | Truy vấn nhanh các bảng dữ liệu trong kho SQLite `products.db`. | `query_type` (`products` \| `variants` \| `reviews` \| `shops` \| `video_projects`), `limit` (int) | Dữ liệu bảng theo yêu cầu dạng JSON. |
| `marketplace_doctor` | Chẩn đoán toàn diện sức khỏe hệ thống (Database, VideoFactory, Chrome Session, MCP configs). | `{}` (không tham số) | Báo cáo tình trạng Pass/Fail của từng thành phần. |
| `marketplace_repair` | Tự động sửa chữa bảng SQLite, phân quyền thư mục và đồng bộ file MCP cho tất cả client. | `{}` (không tham số) | Danh sách hành động đã sửa chữa thành công. |

---

## 🔧 2. Cấu Hình Từng Bước Cho Các AI Client

### A. Cho Google Antigravity CLI
Mở file `~/.gemini/antigravity-cli/mcp_config.json` và thêm cấu hình:

```json
{
  "mcpServers": {
    "affiliate-marketplace": {
      "command": "affiliate-marketplace-mcp"
    }
  }
}
```

---

### B. Cho Claude Desktop App
* **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
* **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "affiliate-marketplace": {
      "command": "affiliate-marketplace-mcp"
    }
  }
}
```

---

### C. Cho Cursor IDE
Mở file `~/.cursor/mcp.json` hoặc vào **Cursor Settings > Features > MCP Servers > Add New**:
* **Name**: `affiliate-marketplace`
* **Type**: `command`
* **Command**: `affiliate-marketplace-mcp`

---

## 💬 3. Mẫu Câu Lệnh (Prompts) Giao Việc Cho AI Agent

Sau khi cấu hình xong MCP, bạn có thể nói chuyện bằng ngôn ngữ tự nhiên với AI:

### Mẫu 1: Tìm kiếm & Sàng lọc sản phẩm Win
> *"Hãy tìm kiếm cho tôi 5 sản phẩm ngách 'đèn quay video tiktok' có điểm Affiliate Win Score cao nhất trên TikTok Shop và kiểm tra xem shop bán có uy tín không?"*

### Mẫu 2: Bóc tách sản phẩm & Lên kịch bản video
> *"Bóc tách toàn bộ thông số và biến thể SKU của link sản phẩm Shopee này: `https://shopee.vn/...` Sau đó trích xuất 5 đánh giá thực tế của khách hàng và viết kịch bản 6 cảnh 45s cho tôi."*

### Mẫu 3: Đóng gói dự án VideoFactory tự động
> *"Tạo ngay một dự án VideoFactory hoàn chỉnh cho sản phẩm `tiktok_prod_1729463065317050819` với giọng đọc VieNeu-TTS tiếng Việt để tôi xem thử trên Web Preview."*

### Mẫu 4: Chẩn đoán & Tự sửa chữa hệ thống
> *"Chạy lệnh kiểm tra bác sĩ cho hệ thống affiliate marketplace xem có bảng nào trong database bị thiếu không, nếu có hãy tự sửa giúp tôi."*
