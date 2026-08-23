# 🌐 Affiliate Marketplace Plugin (`affiliate-marketplace`)
> **Hệ Sinh Thái Khép Kín: Nghiên Cứu Sản Phẩm & KOC Creator (Shopee / TikTok Shop / FastMoss) ➔ Thẩm Định Sản Phẩm Win ➔ Tự Động Dựng Video AI Trên VideoFactory (AIEV)**

---

## 📦 1. Cấu Trúc Dự Án (`/Volumes/Agency/Products`)

```
/Volumes/Agency/Products/
├── plugin.json                     # Plugin manifest đăng ký 22 skills & MCP server (38 tools)
├── bin/
│   ├── afflite                     # Master CLI toàn cục
│   └── affiliate-marketplace-mcp   # Entrypoint máy chủ MCP Stdio (JSON-RPC 2.0)
├── skills/                         # Hệ thống 22 Skills chuyên biệt
│   ├── afflite-master/             # Điều phối tổng thể quy trình
│   ├── affiliate-marketplace/      # Master MCP Server & connector
│   ├── tiktok-affiliate/           # TikTok Creator & KOC Intelligence (Zero-Playwright)
│   ├── fastmoss-benchmark/         # Bóc tách video đối thủ, ads & ROAS FastMoss
│   ├── fastmoss-hotlist-crawler/   # Thu thập sản phẩm Hotlist TikTok Shop
│   ├── fastmoss-top-ai-videos/     # Bóc tách kịch bản & prompt video AI FastMoss
│   ├── fastmoss-market-pulse/      # Ma trận 4 góc phần tư & cơ hội thị trường
│   ├── fastmoss-marketing-strategy/# Kênh bán hàng & phân khúc giá
│   ├── fastmoss-category-trends/   # Xu hướng ngành hàng tăng trưởng nhanh
│   ├── fastmoss-hashtag-trends/    # Xu hướng hashtag & chủ đề thịnh hành
│   ├── fastmoss-hashtag-analyzer/  # Đấu trường Video vs Video & Niche Score
│   ├── fastmoss-mcn-crawler/       # Bảng xếp hạng TikTok MCN & Creator Agency
│   ├── fastmoss-sql-intelligence/  # Trợ lý truy vấn SQL đa cơ sở dữ liệu
│   ├── aff-winning-validator/      # Chấm điểm Affiliate Win Index (6 trụ cột)
│   ├── aff-video-product/          # Tự động đóng gói VideoFactory (AIEV)
│   ├── shopee-search/              # Tìm kiếm & mở rộng từ khóa Shopee
│   ├── shopee-seller/              # Thẩm định gian hàng Shopee Mall
│   ├── shopee-product/             # Bóc tách SKU & reviews Shopee
│   ├── tiktok-search/              # Tìm kiếm sản phẩm TikTok Shop
│   ├── tiktok-seller/              # Thẩm định tỷ lệ giao hàng TikTok Shop
│   ├── tiktok-product/             # Bóc tách SKU Select Options TikTok
│   └── cm-browser-crawler/         # Kiến trúc Human-like Crawler qua Active Chrome
├── afflite/                        # Lõi Python Package
│   ├── tiktok_creator_crawler.py   # In-Tab Creator Crawler & Seed Pool (14+ KOCs)
│   ├── tiktok_creators_db.py       # Quản lý CSDL tiktok_creators.db (5 bảng)
│   ├── human_browser.py            # Active Google Chrome Profile & AppleScript bridge
│   ├── fastmoss_extractor.py       # Trích xuất video 28d, ads, ROAS, SKU share
│   ├── winning_validator.py        # Thuật toán thẩm định Đại dương xanh vs Bão hòa
│   ├── video_factory_bridge.py     # Tạo project VideoFactory 6 scenes CRO
│   ├── video_prompts.py            # Sinh kịch bản CRO & Storyboard từ Hook của KOC
│   ├── resilience.py               # Doctor chẩn đoán, auto-repair, auto-reconnect
│   ├── mcp_server.py               # 38 Native MCP Tools (JSON-RPC 2.0)
│   └── db.py                       # Safe SQLite Connection Pool & WAL
├── data/                           # Hệ Thống 6 Cơ Sở Dữ Liệu SQLite WAL
│   ├── products.db                 # Sản phẩm, biến thể, reviews, shops (15 bảng)
│   ├── tiktok_creators.db          # Creator rankings, profiles, metrics, videos (5 bảng)
│   ├── fastmoss_products.db        # Video đối thủ, ads, ROAS, SKU share, Hotlist
│   ├── fastmoss_category_trends.db # Xu hướng ngành hàng, chỉ số nhiệt
│   ├── fastmoss_mcn_agencies.db    # Bảng xếp hạng MCN & Creator Agency
│   └── fastmoss_ai_videos.db       # Kho video AI hàng đầu & công thức prompt
└── assets/                         # Thư viện ảnh sản phẩm HD & review proofs
```

---

## 🚀 2. Hướng Dẫn Sử Dụng Nhanh (CLI)

```bash
# 1. Chẩn đoán toàn diện hệ thống & kết nối Chrome:
bin/afflite doctor
bin/afflite creator-doctor
bin/afflite repair

# 2. Khám phá & Tình báo TikTok Affiliate Creator:
bin/afflite creator-rankings --industry beauty --period week --type best-selling
bin/afflite creator-search "skincare da dầu" --industry beauty
bin/afflite creator-detail "cid_vn_cr_001"
bin/afflite creator-videos "cid_vn_cr_001" --limit 5
bin/afflite creator-storyboard "cid_vn_cr_001" --product "Serum B5 Centella"

# 3. Thẩm định sản phẩm Win đa sàn:
bin/afflite validate "https://www.tiktok.com/view/product/1729463065317050819"
bin/afflite validate "chuột ugreen"

# 4. Tình báo Đối Thủ & Thị Trường FastMoss:
bin/afflite benchmark "https://www.fastmoss.com/vi/e-commerce/detail/1736384311671555227"
bin/afflite videos "1736384311671555227"
bin/afflite hotlist --industry electronics --limit 10
bin/afflite category-trends --limit 10
bin/afflite mcn-leaderboard --limit 10

# 5. Tự động đóng gói dự án video sang VideoFactory (AIEV):
bin/afflite make-video "đèn photoolex"
```

---

## 🌐 3. Danh Mục MCP Tools Tiêu Biểu (38 Tools)

1. **TikTok Creator Intelligence (`tikaff_*`)**:
   - `tikaff_status`: Kiểm tra trạng thái Chrome active tab và database.
   - `tikaff_doctor`: Chẩn đoán AppleScript bridge và tính toàn vẹn 5 bảng SQLite.
   - `tikaff_rankings_list`: Lấy bảng xếp hạng KOC theo ngành hàng và mốc thời gian.
   - `tikaff_creator_search`: Tìm kiếm KOC theo tên, handle, bio hoặc từ khóa ngách.
   - `tikaff_creator_get`: Bóc tách chi tiết 7 chiều profile, sales tier, và fan demographics.
   - `tikaff_creator_videos`: Lấy danh sách video gắn giỏ hàng có doanh số cao nhất và viral hook.
   - `tikaff_rankings_export`: Xuất dữ liệu bảng xếp hạng sang JSON có cấu trúc.
   - `generate_creator_storyboard`: Tạo kịch bản 6 cảnh CRO chuẩn VideoFactory từ hook của KOC.

2. **E-Commerce Product Intelligence**:
   - `search_affiliate_products`: Tìm kiếm sản phẩm Shopee & TikTok Shop.
   - `audit_seller`: Thẩm định độ uy tín gian hàng và tỷ lệ giao hàng.
   - `extract_product_intelligence`: Bóc tách thông số và SKU variants từ sàn.
   - `get_seed_reviews`: Lấy reviews hạt giống có video/ảnh làm bằng chứng xã hội.

3. **FastMoss Market Intelligence**:
   - `extract_fastmoss_benchmark`: Bóc tách video đối thủ, ads, ROAS, SKU share.
   - `validate_winning_product`: Chấm điểm Affiliate Win Index (6 trụ cột).
   - `get_benchmark_videos`: Lấy danh sách video doanh thu cao để học tập hook.
   - `get_product_related_graph`: Lấy đồ thị sản phẩm liên quan cho AI embedding.
   - `get_category_trends` / `crawl_category_trends`: Xu hướng ngành hàng tăng trưởng.

4. **VideoFactory & System Automation**:
   - `create_videofactory_project`: Tự động tạo thư mục dự án VideoFactory (AIEV).
   - `generate_video_storyboard`: Sinh kịch bản 6 cảnh 45s chuẩn CRO.
   - `query_marketplace_database`: Truy vấn 6 cơ sở dữ liệu SQLite an toàn.
   - `marketplace_doctor` / `marketplace_repair`: Chẩn đoán và tự động phục hồi hệ thống.

