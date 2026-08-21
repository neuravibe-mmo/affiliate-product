# Design Specification: Marketplace Resilience, Doctor & Auto-Repair Engine

## 1. Overview
Hệ thống **Marketplace Resilience Engine (`afflite/resilience.py`)** cung cấp khả năng tự chẩn đoán, tự sửa lỗi, tự động kết nối lại (Auto-Reconnect with Exponential Backoff) và quản lý ngoại lệ có cấu trúc cho toàn bộ hệ sinh thái Affiliate Marketplace.

---

## 2. Các Thành Phần Cốt Lõi

### A. Hệ Thống Ngoại Lệ (Structured Exceptions)
* `MarketplaceError`: Base exception chuẩn hóa (`error_code`, `message`, `suggestion`).
* `DatabaseConnectionError`: Xử lý lỗi khóa file hoặc mất kết nối SQLite.
* `BrowserExtractionError`: Xử lý lỗi quyền AppleScript hoặc timeout tab trình duyệt.
* `VideoFactoryBridgeError`: Xử lý lỗi đường dẫn hoặc xung đột thư mục dự án.

### B. Cơ Chế Auto-Retry & Kháng Lỗi
* `@retry_with_backoff(max_retries=3)`: Tự động thử lại các thao tác mạng hoặc I/O chập chờn.
* Safe SQLite Connection Pool với timeout và `PRAGMA busy_timeout = 5000`.

### C. Chẩn Đoán Toàn Diện (`afflite doctor` / `marketplace_doctor`)
1. **Database Integrity**: Kiểm tra 8 bảng, quyền ghi, chế độ WAL.
2. **VideoFactory Health**: Kiểm tra thư mục dự án, dung lượng ổ cứng.
3. **Browser Automation**: Kiểm tra kết nối Chrome và quyền Accessibility.
4. **Multi-Agent MCP Registries**: Quét xác nhận trạng thái cài đặt trên 5 nền tảng (Antigravity, Codex, Claude Code, Claude Desktop, Cursor).
5. **Network Reachability**: Kiểm tra ping Shopee & TikTok Shop.

### D. Tự Động Sửa Lỗi (`afflite repair` / `marketplace_repair`)
* Tự động khởi tạo lại bảng SQLite bị thiếu, cấp lại quyền thực thi `chmod +x`, đồng bộ lại cấu hình MCP trên toàn bộ các file `mcp.json`.
