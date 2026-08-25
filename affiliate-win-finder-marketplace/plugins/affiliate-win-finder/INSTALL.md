# Cài Affiliate Win Finder v0.3.1

Yêu cầu: macOS, Google Chrome và Python 3.9 trở lên. Gói không chứa cookie, đăng nhập hoặc dữ liệu thị trường.

1. Đặt hai file phát hành trong cùng một thư mục, mở Terminal tại thư mục đó rồi kiểm tra checksum: `shasum -a 256 -c affiliate-win-finder-0.3.1.plugin.sha256`.
2. Giải nén file `.plugin` (đây là archive ZIP) vào `~/plugins/affiliate-win-finder`.
3. Thêm hoặc cập nhật plugin qua marketplace cá nhân bằng workflow plugin-creator; không chỉnh tay `marketplace.json`.
4. Đặt `AFFILIATE_WIN_FINDER_DATA_DIR` nếu muốn lưu SQLite ngoài thư mục mặc định `~/Library/Application Support/AffiliateWinFinder/data`.
5. Mở Codex, cài plugin từ marketplace `affiliate-win-finder-local`, rồi bắt đầu task mới để Codex nhận 22 skill và MCP tools mới.

Gói `.plugin` là bản portable để chia sẻ nội bộ. Luồng chia sẻ/enable chính thức trong Codex vẫn dùng Plugin Directory hoặc deeplink của plugin.
