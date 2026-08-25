# 🤖 Hướng Dẫn Tích Hợp Máy Chủ MCP Server (`affiliate-marketplace-mcp`)

> **Model Context Protocol (MCP)** là giao thức mở cho phép các trợ lý AI (Google Antigravity, Claude Code / Claude Desktop, OpenAI Codex, Cursor IDE) gọi trực tiếp 25 công cụ tiếp thị liên kết và tình báo đa sàn qua kết nối JSON-RPC 2.0 Stdio an toàn.

---

## ⚡ 1. Danh Sách 25 Công Cụ MCP Native (`tools/list`)

```mermaid
graph TD
    subgraph MCP["MCP Server: affiliate-marketplace (25 Tools)"]
        subgraph Domain1["TikTok Creator & KOC Intelligence"]
            T1[tikaff_status]
            T2[tikaff_doctor]
            T3[tikaff_rankings_list]
            T4[tikaff_creator_search]
            T5[tikaff_creator_get]
            T6[tikaff_creator_videos]
            T7[tikaff_rankings_export]
            T8[generate_creator_storyboard]
        end
        
        subgraph Domain2["E-Commerce Product Intelligence"]
            T9[search_affiliate_products]
            T10[audit_seller]
            T11[extract_product_intelligence]
            T12[get_seed_reviews]
        end

        subgraph Domain3["FastMoss Market Intelligence"]
            T13[extract_fastmoss_benchmark]
            T14[validate_winning_product]
            T15[get_benchmark_videos]
            T16[get_product_related_graph]
            T17[get_category_trends]
            T18[crawl_category_trends]
            T19[evaluate_product_opportunity]
            T20[get_winning_recommendations]
        end

        subgraph Domain4["Video Automation & System Health"]
            T21[create_videofactory_project]
            T22[generate_video_storyboard]
            T23[query_marketplace_database]
            T24[marketplace_doctor]
            T25[marketplace_repair]
        end
    end
```

### Bảng Chi Tiết 25 Công Cụ:

| # | Tên Tool | Miêu Tả Chức Năng | Tham Số Đầu Vào Chính | Đầu Ra Chính |
|---|---|---|---|---|
| 1 | `tikaff_status` | Kiểm tra trạng thái tab Google Chrome và database Creator. | `{}` | `tab_status`, `db_status`, `indexed_counts` |
| 2 | `tikaff_doctor` | Chẩn đoán toàn diện cầu nối AppleScript và 5 bảng SQLite. | `{}` | `health_status`, `checks_passed`, `recommendations` |
| 3 | `tikaff_rankings_list` | Lấy danh sách BXH KOC theo ngành hàng và mốc thời gian. | `industry`, `period`, `rank_type`, `limit` | Danh sách KOC, thứ hạng, điểm tăng trưởng |
| 4 | `tikaff_creator_search` | Tìm kiếm KOC theo từ khóa ngách, tên hoặc handle. | `keyword`, `industry`, `limit` | Danh sách hồ sơ KOC phù hợp |
| 5 | `tikaff_creator_get` | Bóc tách chi tiết hồ sơ 7 chiều KOC, Sales Tier, Fan Demographics. | `cid` hoặc `handle` | Chi tiết hồ sơ, biểu đồ fan, điểm hợp tác |
| 6 | `tikaff_creator_videos` | Lấy top video bán chạy và bóc tách công thức viral Hook. | `cid`, `limit` | Danh sách video, doanh thu ước tính, Hook pattern |
| 7 | `tikaff_rankings_export` | Xuất dữ liệu bảng xếp hạng KOC ra JSON cấu trúc. | `industry`, `period`, `output_format` | File path hoặc JSON payload bảng xếp hạng |
| 8 | `generate_creator_storyboard` | Tạo kịch bản 6 cảnh CRO chuẩn VideoFactory từ hook KOC. | `cid`, `product_name`, `voice_engine` | Kịch bản 6 cảnh chi tiết kèm visual prompt |
| 9 | `search_affiliate_products` | Tìm kiếm sản phẩm Shopee / TikTok Shop và phân cụm giá. | `query`, `platform`, `limit` | Danh sách sản phẩm, giá bán, lượt bán, điểm Win |
| 10 | `audit_seller` | Thẩm định uy tín gian hàng và tính điểm Seller Health Score. | `shop`, `platform` | Điểm Seller Health Score (0-100), chỉ số vận hành |
| 11 | `extract_product_intelligence` | Bóc tách thông số PDP, biến thể SKU và reviews có media. | `url` | Toàn bộ biến thể, giá từng SKU, reviews phân loại |
| 12 | `get_seed_reviews` | Lọc reviews hạt giống theo Pain Point và Objection. | `product_id`, `has_media_only`, `limit` | Danh sách review kèm link ảnh/video thực tế |
| 13 | `extract_fastmoss_benchmark` | Bóc tách video đối thủ 28d, Ads spend, ROAS, thị phần SKU. | `url` | Doanh thu 28d, ngân sách Ads, video bán chạy nhất |
| 14 | `validate_winning_product` | Chấm điểm Affiliate Win Index 6 trụ cột. | `url` hoặc `query` | Báo cáo radar 6 trục, điểm Win Score / 100 |
| 15 | `get_benchmark_videos` | Lấy danh sách video doanh số cao để học hỏi kịch bản. | `product_id`, `limit` | Video URL, lượt phát, doanh số, duration |
| 16 | `get_product_related_graph` | Lấy đồ thị sản phẩm liên quan phục vụ AI embedding. | `product_id`, `limit` | Danh sách sản phẩm liên quan và độ tương đồng |
| 17 | `get_category_trends` | Lấy dữ liệu xu hướng ngành hàng tăng trưởng. | `limit`, `sort_by` | Bảng xếp hạng ngành hàng và chỉ số nhiệt |
| 18 | `crawl_category_trends` | Thu thập dữ liệu ngành hàng mới từ FastMoss. | `limit` | Số lượng bản ghi ngành hàng đã cập nhật |
| 19 | `evaluate_product_opportunity` | Đánh giá cơ hội sản phẩm theo ma trận 4 góc phần tư. | `product_id` | Ma trận cơ hội, độ bão hòa, khuyến nghị |
| 20 | `get_winning_recommendations` | Đưa ra danh sách đề xuất sản phẩm chiến thắng. | `category`, `limit` | Top sản phẩm có Win Index cao nhất |
| 21 | `create_videofactory_project` | Khởi tạo thư mục dự án VideoFactory (AIEV) chuẩn render. | `product_id`, `voice_engine` | Đường dẫn thư mục dự án & URL Web Preview |
| 22 | `generate_video_storyboard` | Sinh kịch bản 6 cảnh 45s chuẩn CRO cho Veo 3.1 / OmniVoice. | `product_id` | Chi tiết 6 cảnh (Visual prompt, Lời thoại tiếng Việt) |
| 23 | `query_marketplace_database` | Truy vấn an toàn trên 6 cơ sở dữ liệu SQLite. | `query_type`, `database`, `limit` | Dữ liệu bảng theo yêu cầu dạng JSON |
| 24 | `marketplace_doctor` | Chẩn đoán toàn diện trạng thái hệ thống. | `{}` | Báo cáo tình trạng Pass/Fail của từng thành phần |
| 25 | `marketplace_repair` | Tự động sửa chữa và khôi phục hệ thống. | `{}` | Danh sách hành động đã sửa chữa thành công |

---

## 🔧 2. Cấu Hình Từng Bước Cho Các AI Client

### A. Cho Google Antigravity
MCP server được nạp tự động qua thư mục cấu hình:
* **Tool Schemas**: `~/.gemini/antigravity/mcp/affiliate-marketplace/*.json` (Đã đồng bộ 25 files JSON).
* **CLI Bridge**: `~/.local/bin/affiliate-marketplace-mcp`

---

### B. Cho Claude Desktop App
File cấu hình: `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "affiliate-marketplace": {
      "command": "/Volumes/Agency/Products/bin/affiliate-marketplace-mcp",
      "args": [],
      "env": {
        "PYTHONPATH": "/Volumes/Agency/Products"
      }
    }
  }
}
```

---

### C. Cho OpenAI Codex
File cấu hình: `~/.codex/mcp.json`

```json
{
  "mcpServers": {
    "affiliate-marketplace": {
      "command": "/Users/todyle/.local/bin/affiliate-marketplace-mcp",
      "args": [],
      "env": {
        "PYTHONPATH": "/Volumes/Agency/Products"
      }
    }
  }
}
```

---

### D. Cho Cursor IDE
Mở file `~/.cursor/mcp.json` hoặc vào **Settings > Features > MCP Servers**:
* **Name**: `affiliate-marketplace`
* **Type**: `command`
* **Command**: `/Users/todyle/.local/bin/affiliate-marketplace-mcp`

---

## 💬 3. Mẫu Câu Lệnh (Prompts) Giao Việc Cho AI Agent

Sau khi cấu hình xong MCP, bạn có thể tương tác trực tiếp bằng ngôn ngữ tự nhiên:

### Mẫu 1: Tìm kiếm KOC & Bóc tách Hook triệu view
> *"Quét bảng xếp hạng Creator ngành Mỹ phẩm trên TikTok Shop, chọn ra KOC có doanh số video cao nhất và tạo cho tôi kịch bản 6 cảnh CRO chuẩn VideoFactory dựa trên hook của họ."*

### Mẫu 2: Thẩm định sản phẩm Win đa sàn
> *"Thẩm định link sản phẩm TikTok Shop này: `https://www.tiktok.com/view/product/...` Hãy tính điểm Affiliate Win Index 6 trụ cột và so khớp với video đối thủ trên FastMoss."*

### Mẫu 3: Đóng gói dự án VideoFactory tự động
> *"Tạo ngay một dự án VideoFactory hoàn chỉnh cho sản phẩm `photoolex_light` với giọng đọc Adam tiếng Việt để tôi xem thử trên Web Preview."*

### Mẫu 4: Chẩn đoán & Tự sửa chữa hệ thống
> *"Chạy kiểm tra bác sĩ `marketplace_doctor` cho toàn bộ 6 database và session Chrome, nếu có lỗi hãy tự động sửa chữa bằng `marketplace_repair`."*

