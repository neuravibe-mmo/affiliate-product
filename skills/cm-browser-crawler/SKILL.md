---
name: cm-browser-crawler
description: Build human-like browser crawlers that attach directly to an active Google Chrome profile (via AppleScript/DevTools MCP) without Playwright or new isolated browsers. Handles smooth scrolling, reading pauses, micro-breaks, DOM extraction, and SQLite WAL storage.
---

# 🌐 CodyMaster Browser Crawler (`cm-browser-crawler`)
*Kỹ năng kiến trúc, thiết lập tự động & đóng gói động cơ cào dữ liệu qua Google Chrome (Active Profile / Zero-Playwright)*

---

## 📦 1. Danh Sách Kỹ Năng, MCP Server & Connector Phụ Thuộc (Dependency Stack)

Để mang sang máy tính khác chạy ngay lập tức mà không gặp lỗi, hệ thống được thiết kế theo chuẩn **Zero External Dependencies** (Không cần cài thư viện pip ngoài):

### A. MCP Server & Connectors:
* **`affiliate-marketplace` MCP Server**: Chạy tại `bin/affiliate-marketplace-mcp` qua giao thức chuẩn `stdio`.
* **Cơ chế Connector Trình Duyệt**:
  * **macOS (Mặc định)**: Tận dụng `osascript` (AppleScript + System Events) có sẵn 100% trên hệ điều hành để điều khiển Google Chrome profile chính.
  * **Cross-Platform (Linux / Windows)**: Sử dụng Chrome DevTools Protocol (`--remote-debugging-port=9222`) hoặc plugin `chrome-devtools`.

### B. Các Kỹ Năng (Skills) Tương Hỗ Trong Hệ Sinh Thái:
1. **`cm-browser-crawler`**: Skill kiến trúc & thiết lập môi trường cào dữ liệu tự động.
2. **`fastmoss-category-trends`**: Worker cào 500 ngành hàng xu hướng.
3. **`fastmoss-hashtag-trends`**: Worker cào 500 thẻ chủ đề TikTok.
4. **`fastmoss-hashtag-analyzer`**: Thẩm định ngách Video vs Video & Cơ hội đại dương xanh.
5. **`fastmoss-mcn-crawler`**: Worker cào 300 MCN Agency & Talent Networks.
6. **`fastmoss-sql-intelligence`**: Truy vấn & khai thác 3 cơ sở dữ liệu SQLite.
7. **`aff-video-product`**: Tự động chuyển đổi dữ liệu cào được thành kịch bản VideoFactory 6 cảnh.

---

## ⚡ 2. Cơ Chế Tự Động Cài Đặt Khi Đem Sang Máy Tính Khác (1-Click Auto Setup)

Khi sao chép mã nguồn sang một máy tính mới, bạn chỉ cần chạy **1 lệnh duy nhất**:

```bash
# Tự động kiểm tra, khởi tạo database, đăng ký MCP server và đồng bộ skills:
bin/afflite setup
# hoặc:
bin/afflite setup-crawler
```

### Quy Trình 5 Bước Tự Động Hóa Của Lệnh `afflite setup`:
1. **Kiểm tra Python & SQLite3**: Xác nhận Python >= 3.9 và hỗ trợ chế độ ghi nhanh WAL.
2. **Kiểm tra Google Chrome**: Kiểm tra xem Chrome đã được cài đặt và cấp quyền Accessibility / Apple Events chưa.
3. **Khởi tạo 3 Database SQLite Độc Lập**: Tự động tạo thư mục `data/` và cấu trúc bảng cho:
   * `data/products.db`
   * `data/fastmoss_category_trends.db`
   * `data/fastmoss_mcn_agencies.db`
4. **Tự Động Đăng Ký MCP Server**: Tự động ghi cấu hình vào tất cả các phần mềm AI trên máy:
   * Google Antigravity: `~/.gemini/antigravity-cli/mcp_config.json`
   * Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json`
   * Claude Code: `~/.claude/mcp.json`
   * OpenAI Codex: `~/.codex/config.json`
   * Cursor IDE: `~/.cursor/mcp.json`
5. **Tự Động Đồng Bộ Toàn Bộ Skills**: Copy toàn bộ 16 skills vào các thư mục Agent trên máy mới.

---

## 🩺 3. Chẩn Đoán & Tự Động Khắc Phục Lỗi (Self-Healing)

Nếu gặp bất kỳ vấn đề nào về quyền hoặc database bị khóa:

```bash
# 1. Chẩn đoán toàn diện sức khỏe hệ thống:
bin/afflite doctor

# 2. Tự động sửa chữa và cấp lại cấu hình:
bin/afflite repair
```

---

## 🏛️ 4. Kiến Trúc 5 Tầng Của `cm-browser-crawler`

```
┌─────────────────────────────────────────────────────────────┐
│ TẦNG 1: Active Chrome Tab Discovery & Focus (AppleScript)   │
│ - Tự động tìm tab khớp với URL đích và kích hoạt cửa sổ    │
└──────────────────────────────┬──────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────┐
│ TẦNG 2: Human-like Pacing Engine (afflite/human_browser.py) │
│ - Cuộn chuột mượt 300px-500px/nấc + Delay ngẫu nhiên        │
│ - Dừng đọc số liệu (1.8s-3.2s) + Cuộn nhẹ lên (Glance Up)  │
│ - Nghỉ giải lao (Micro-break 5.5s-8.5s sau mỗi 3-4 trang)   │
└──────────────────────────────┬──────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────┐
│ TẦNG 3: DOM Content Extraction (Selection / Clipboard / JS) │
│ - Focus trang, trích xuất text/HTML sạch                    │
│ - Parse dữ liệu số theo định dạng VN (1,72 k, 7,30 Tr ₫...) │
└──────────────────────────────┬──────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────┐
│ TẦNG 4: Independent SQLite Storage (WAL Mode)               │
│ - Bảng Snapshots (Lịch sử từng trang)                       │
│ - Bảng Analytics (Tổng hợp, phân cấp, delta thứ hạng)      │
│ - Bảng Crawl Sessions (Theo dõi tiến độ, status)            │
└──────────────────────────────┬──────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────┐
│ TẦNG 5: Packaging into Skill, CLI Subcommand & MCP Tools    │
│ - CLI: afflite <subcommand> [--pages N] [--report-only]    │
│ - MCP: crawl_<entity>, get_<entity>, search_<entity>        │
└─────────────────────────────────────────────────────────────┘
```
