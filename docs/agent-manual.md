# 📖 CẨM NANG TOÀN DIỆN KHAI THÁC HỆ THỐNG AFFILIATE E-COMMERCE INTELLIGENCE & VIDEO FACTORY AUTOMATION
> **Dành cho AI Agent kế nhiệm & Đội ngũ Kỹ thuật**  
> **Dự án:** `AffLite Master Connector & Affiliate Marketplace Engine`  
> **Vị trí Workspace:** `/Volumes/Agency/Products`  
> **Phiên bản:** `v1.11.0` (30 MCP Tools, 21 Skills, 5 CSDL SQLite Cô Lập, 120 Video AI, Engine Voice Adam)

---

## 🏛️ CHƯƠNG 1: TỔNG QUAN KIẾN TRÚC & PHÂN TÁCH DỮ LIỆU ĐỘC LẬP

Hệ thống được thiết kế theo mô hình **7 Tầng Tự Động Hóa Khép Kín (Closed-Loop 7-Layer Architecture)** với triết lý **Cô lập hoàn toàn dữ liệu FastMoss (0% Clutter)** để bảo vệ kho dữ liệu e-commerce gốc (`products.db`) luôn sạch sẽ và chống phụ thuộc vào dịch vụ bên ngoài:

```mermaid
graph TD
    subgraph TẦNG 1: THU THẬP DỮ LIỆU THỰC CHIẾN
        A1["Active Chrome Profile Crawler (AppleScript/DevTools)"] --> B1["FastMoss Hotlist, Benchmark & AI Videos"]
        A1 --> B2["FastMoss Market Pulse & Category Trends"]
        A1 --> B3["Shopee & TikTok Shop Live PDP & Reviews"]
    end

    subgraph TẦNG 2: 5 CƠ SỞ DỮ LIỆU SQLite ĐỘC LẬP (WAL MODE)
        B3 --> C1[("1. products.db [11 Bảng]<br/>Kho E-Commerce Gốc")]
        B1 --> C2[("2. fastmoss_products.db [7 Bảng]<br/>Tình Báo Hotlist & Benchmark")]
        B2 --> C3[("3. fastmoss_category_trends.db [5 Bảng]<br/>500 Ngành Hàng & Market Pulse")]
        B1 --> C4[("4. fastmoss_mcn_agencies.db [3 Bảng]<br/>300 MCN Agency")]
        B1 --> C5[("5. fastmoss_ai_videos.db [5 Bảng]<br/>120 Video AI & Prompt Patterns")]
    end

    subgraph TẦNG 3: TRÍ TUỆ NHÂN TẠO & ĐỊNH LƯỢNG (ANALYTICS)
        C1 & C2 & C3 & C4 & C5 --> D1["6-Pillar Affiliate Win Index (AWI) & Graceful Degradation"]
        C1 & C2 & C3 & C4 & C5 --> D2["4 Ma Trận Góc Phần Tư Thị Trường"]
        C1 & C2 & C3 & C4 & C5 --> D3["Bóc Tách Kịch Bản Mẫu & Lợi Thế Cạnh Tranh"]
    end

    subgraph TẦNG 4: BIÊN KỊCH CHUẨN CRO & SOCIAL PROOF
        D1 & D2 & D3 --> E1["6 Cảnh Chuẩn CRO (Hook - Pain - Solution - Proof - CTA)"]
        D1 & D2 & D3 --> E2["Trích Xuất Review 5 Sao Làm Bằng Chứng Thị Giác"]
    end

    subgraph TẦNG 5: ÂM HỌC & GIỌNG ĐỌC ADAM (VOICE FACTORY)
        E1 & E2 --> F1["OmniVoice / Vieneu Engine (.runtime/venv)"]
        F1 --> F2["Giọng Adam (Kéo Dài Chữ ~ & Thẻ Cảm Xúc)"]
        F2 --> F3["Hòa Âm SFX Cues & Master EBU R128 (-14 LUFS)"]
    end

    subgraph TẦNG 6: DỰNG HÌNH & KỸ XẢO TỰ ĐỘNG (VIDEOFACTORY)
        E1 & E2 & F3 --> G1["Dự Án VideoFactory (AIEV Scaffold)"]
        G1 --> G2["HyperFrames HTML5 / Remotion 9:16 (1080x1920)"]
        G1 --> G3["FFmpeg Hardware Accelerated Video Assembly"]
    end

    subgraph TẦNG 7: GIAO TIẾP ĐA TÁC NHÂN (MULTI-AGENT INTERFACE)
        G2 & G3 --> H1["CLI Entrypoint: bin/affiliate (alias: afflite)"]
        G2 & G3 --> H2["30 MCP Tools (JSON-RPC)"]
        G2 & G3 --> H3["21 Skills (Claude, Codex, Antigravity, Cursor)"]
    end
```

---

## 🗄️ CHƯƠNG 2: BẢN ĐỒ 5 CƠ SỞ DỮ LIỆU SQLITE (`/Volumes/Agency/Products/data/`)

Toàn bộ 5 cơ sở dữ liệu đều hoạt động độc lập, bật chế độ `PRAGMA journal_mode = WAL;` và `PRAGMA busy_timeout = 30000;`. Quá trình di chuyển sang CSDL riêng biệt đã đạt **100% toàn vẹn dữ liệu (0% mất mát)**:

```
/Volumes/Agency/Products/data/
├── products.db                   # [11 Bảng] Kho E-Commerce Gốc (Shopee & TikTok Shop Live PDP, Reviews)
├── fastmoss_products.db          # [7 Bảng] Tình Báo Sản Phẩm FastMoss (Hotlist, Benchmark Videos, SKU Shares)
├── fastmoss_category_trends.db   # [5 Bảng] 500 Danh mục xu hướng & 500 Thẻ Hashtag Topics, Market Pulse
├── fastmoss_mcn_agencies.db      # [3 Bảng] 300 MCN Agency & Mạng lưới KOCs TikTok Shop
└── fastmoss_ai_videos.db         # [5 Bảng] 120 Video AI TMĐT, Kịch bản 6 cảnh CRO & Prompts
```

### 1. `products.db` (Kho Dữ Liệu Gốc E-Commerce — 11 Bảng Thuần Khiết)
* **Vị trí**: `/Volumes/Agency/Products/data/products.db`
* **Trạng thái**: Đã dọn dẹp sạch toàn bộ sản phẩm tổng hợp FastMoss (Zero Clutter). Bảo tồn nguyên vẹn 100% dữ liệu gốc: Live PDP, SKU variants, Seed Reviews 5 sao, Shops.
* **11 Bảng**:
  1. `products`: Sản phẩm gốc (Shopee, TikTok Shop).
  2. `product_specifications`: Thông số kỹ thuật bóc tách bằng AI.
  3. `product_variants`: Các SKU, phân loại màu sắc, dung lượng và giá.
  4. `product_reviews`: Kho đánh giá của người mua thật (`pain_point_tag`, `is_seed_social_proof`).
  5. `product_media`: Hình ảnh, video gốc PDP.
  6. `shops`: Hồ sơ uy tín nhà bán hàng.
  7. `shop_rating_analytics`: Chỉ số vận hành shop (giao trễ, đánh giá tiêu cực).
  8. `product_affiliate_viability`: Điểm AWI (Affiliate Win Index) theo 6 trụ cột.
  9. `search_keywords`: Lịch sử mở rộng từ khóa.
  10. `search_results`: Kết quả tìm kiếm sản phẩm.
  11. `crawl_sessions`: Nhật ký thu thập dữ liệu live.

### 2. `fastmoss_products.db` (Tình Báo Sản Phẩm FastMoss — 7 Bảng)
* **Vị trí**: `/Volumes/Agency/Products/data/fastmoss_products.db`
* **Dữ liệu di chuyển (100% toàn vẹn)**: 730/730 Hotlist snapshots, 501/501 FastMoss products, 17/17 benchmark videos, 8/8 affiliate viability, 24/24 SKU analytics, 9/9 related products graph.
* **7 Bảng**:
  1. `fastmoss_products`: Thông tin sản phẩm FastMoss (tên, giá, doanh số, rank).
  2. `fastmoss_hotlist_snapshots`: Snapshot 500 sản phẩm Hotlist (doanh thu 28 ngày, hoa hồng, win score).
  3. `fastmoss_benchmark_videos`: 17 video đối thủ triệu view (ROAS, ad spend, formula hook).
  4. `fastmoss_affiliate_viability`: Tỷ lệ KOC vs Tự bán, phân bổ hoa hồng.
  5. `fastmoss_sku_analytics`: Tỷ trọng % doanh thu theo biến thể bán chạy (80/20 rule).
  6. `fastmoss_related_products`: Ma trận đồ thị sản phẩm liên quan.
  7. `fastmoss_crawl_sessions`: Nhật ký các phiên cào Hotlist.

### 3. `fastmoss_category_trends.db` (Xu Hướng Ngành Hàng & Market Pulse — 5 Bảng)
* **Vị trí**: `/Volumes/Agency/Products/data/fastmoss_category_trends.db`
* **5 Bảng**:
  1. `category_trend_snapshots`: 500 xu hướng ngành hàng cấp 1 & cấp 2 (Lượt hiển thị, Heat Index).
  2. `hashtag_trend_snapshots`: 500 thẻ chủ đề/hashtag trending (tăng trưởng tuần/tháng).
  3. `market_pulse_snapshots`: 50 danh mục phân loại theo **4 Ma Trận Góc Phần Tư** (`UNEXPLORED_BLUE_OCEAN`, `CORE_ESSENTIAL`, `EMERGING`, `MATURE_STABLE`).
  4. `marketing_strategy_pulse`: Tỷ trọng kênh bán hàng (KOC Affiliate 83.84% vs Tự vận hành 16.16%) & Vùng giá vàng (100k - 250k ₫ chiếm 43.8%).
  5. `crawl_sessions`: Nhật ký thu thập dữ liệu ngành hàng.

### 4. `fastmoss_mcn_agencies.db` (Bảng Xếp Hạng 300 MCN Agency — 3 Bảng)
* **Vị trí**: `/Volumes/Agency/Products/data/fastmoss_mcn_agencies.db`
* **3 Bảng**:
  1. `mcn_agencies`: 300 MCN agency hàng đầu tại Việt Nam và Đông Nam Á.
  2. `mcn_snapshots`: Lịch sử doanh thu 28 ngày, số lượng Creator, tổng lượt followers.
  3. `mcn_crawl_sessions`: Phiên thu thập dữ liệu MCN.

### 5. `fastmoss_ai_videos.db` (Kho 120 Video AI Triệu View — 5 Bảng)
* **Vị trí**: `/Volumes/Agency/Products/data/fastmoss_ai_videos.db`
* **5 Bảng**:
  1. `ai_videos`: 120 video AI đạt doanh số cao nhất (Thứ hạng, ngày đăng, views, đơn bán, doanh thu, ROAS).
  2. `ai_video_categories`: Cây danh mục phân cấp (Parent categories & Sub-menus cấp 2).
  3. `ai_video_patterns`: Cấu trúc kịch bản 6 cảnh chuẩn CRO (Hook 3s, Pain, Solution, Social Proof, CTA) kèm VideoFactory prompt.
  4. `ai_video_snapshots`: Lịch sử biến động.
  5. `ai_video_crawl_sessions`: Nhật ký thu thập video AI.

---

## 💻 CHƯƠNG 3: BẢNG TRA CỨU LỆNH CLI (`bin/afflite`)

Mọi Agent hoặc người dùng đều có thể thực thi thông qua entrypoint duy nhất `bin/afflite`:

### 1. Báo Cáo Phân Tầng & Chẩn Đoán Sức Khỏe (Report & Doctor)
```bash
# Báo cáo phân tầng rõ ràng giữa Dữ liệu Gốc vs Tình Báo FastMoss
bin/afflite report

# Kiểm tra sức khỏe toàn diện 5 CSDL SQLite, Chrome, VideoFactory & MCP
bin/afflite doctor
```

### 2. Nghiên Cứu Thị Trường & Xu Hướng (Market Intelligence)
```bash
# Xem 500 ngành hàng xu hướng từ FastMoss Creative Center
bin/afflite category-trends --sort heat --limit 20
bin/afflite category-trends-search "gia dụng"

# Phân tích 4 Ma trận góc phần tư thị trường (Đại dương xanh, Thiết yếu...)
bin/afflite market-pulse --quadrant blue_ocean --limit 15
bin/afflite market-pulse-search "điện tử"

# Xem phân tích Chiến lược tiếp thị (Kênh KOC vs Tự doanh, Vùng giá vàng)
bin/afflite marketing-strategy

# Khảo sát Thẻ chủ đề / Hashtag bùng nổ
bin/afflite hashtag-trends --limit 20
bin/afflite hashtag-search "nhatam"

# Bảng xếp hạng Top 300 MCN Agency
bin/afflite mcn --sort gmv --limit 15
```

### 3. Săn Sản Phẩm Bán Chạy & Top Video AI (Product & AI Video Hunting)
```bash
# Xem 500 sản phẩm Hotlist bán chạy nhất toàn sàn TikTok
bin/afflite hotlist --sort gmv --limit 20
bin/afflite hotlist-search "tẩy rửa"

# Xem video đối thủ benchmark (ROAS, Ads spend, Hook formula)
bin/afflite videos --product-id "<id>"

# Xem đồ thị sản phẩm liên quan
bin/afflite graph --product-id "<id>"

# Xem bảng xếp hạng Top 120 Video AI đạt doanh thu cao nhất
bin/afflite ai-videos --category home_living --sort revenue --limit 12
bin/afflite ai-video-search "bồn vệ sinh"

# Bóc tách kịch bản 6 cảnh & Prompt VideoFactory từ 1 video AI mẫu
bin/afflite ai-video-pattern "ai_vid_okcmeng_cleaner"
```

### 4. Nghiên Cứu Chuyên Sâu PDP & Đánh Giá Khách Hàng (PDP & Reviews)
```bash
# Nghiên cứu từ khóa & mở rộng từ khóa trên Shopee/TikTok Shop
bin/afflite search "bình giữ nhiệt inox 316"

# Audit độ uy tín của Shop / Merchant
bin/afflite seller "https://shopee.vn/ugreen_official_store"

# Bóc tách toàn diện thông số kỹ thuật, SKU và Media của sản phẩm
bin/afflite product "https://shopee.vn/product-url-here"

# Thẩm định sản phẩm theo 6 trụ cột Affiliate Win Index (hỗ trợ Graceful Degradation khi không có FastMoss)
bin/afflite validate "https://shopee.vn/product-url-here"

# Trích xuất và lọc Seed Reviews chất lượng cao (lời khen, nỗi đau, hình ảnh thực)
bin/afflite reviews "https://shopee.vn/product-url-here" --min-score 4.8
```

### 5. Tự Động Hóa Dựng Video (VideoFactory Automation)
```bash
# Khởi tạo dự án VideoFactory hoàn chỉnh từ dữ liệu SQLite
bin/afflite make-video "Dung dịch xịt bồn vệ sinh OKCMENG 500ml"

# Sinh kịch bản phân cảnh Storyboard 6 cảnh chuẩn CRO
bin/afflite storyboard "Dung dịch xịt bồn vệ sinh OKCMENG 500ml"
```

---

## 🛠️ CHƯƠNG 4: DANH MỤC 30 MCP TOOLS CHO AI AGENT (`affiliate-marketplace`)

Tất cả các công cụ dưới đây đã được đăng ký và sẵn sàng cho các AI Agent (Antigravity, Claude, Codex, Cursor) gọi qua JSON-RPC stdio:

| STT | Tên MCP Tool | Mục Đích Sử Dụng | CSDL Đích |
|:---:|:---|:---|:---|
| 1 | `crawl_fastmoss_hotlist` | Cào bảng xếp hạng 500 sản phẩm Hotlist | `fastmoss_products.db` |
| 2 | `get_hotlist_products` | Truy vấn danh sách sản phẩm Hotlist | `fastmoss_products.db` |
| 3 | `search_hotlist_products` | Tìm kiếm sản phẩm hot theo từ khóa | `fastmoss_products.db` |
| 4 | `crawl_fastmoss_market_pulse` | Cào phân tích 4 Ma trận góc phần tư | `fastmoss_category_trends.db` |
| 5 | `get_market_pulse_categories`| Lấy danh mục theo góc phần tư (Blue Ocean...)| `fastmoss_category_trends.db` |
| 6 | `search_market_pulse` | Tìm kiếm cơ hội ngành hàng | `fastmoss_category_trends.db` |
| 7 | `crawl_fastmoss_marketing_strategy` | Cào chiến lược phân phối & khoảng giá | `fastmoss_category_trends.db` |
| 8 | `get_marketing_strategy_intelligence` | Lấy dữ liệu tỷ trọng kênh & khoảng giá vàng | `fastmoss_category_trends.db` |
| 9 | `crawl_fastmoss_ai_videos` | Cào 120 Video AI doanh số cao nhất | `fastmoss_ai_videos.db` |
| 10 | `get_top_ai_videos` | Lấy danh sách Top Video AI kèm ROAS | `fastmoss_ai_videos.db` |
| 11 | `search_ai_videos` | Tìm kiếm Video AI theo tên/từ khóa | `fastmoss_ai_videos.db` |
| 12 | `extract_ai_video_prompt_pattern` | Trích xuất kịch bản 6 cảnh & Prompt AI | `fastmoss_ai_videos.db` |
| 13 | `crawl_fastmoss_category_trends` | Cào xu hướng 500 danh mục sản phẩm | `fastmoss_category_trends.db` |
| 14 | `get_category_trends` | Lấy xu hướng danh mục theo độ nóng | `fastmoss_category_trends.db` |
| 15 | `search_category_trends` | Tìm kiếm xu hướng danh mục | `fastmoss_category_trends.db` |
| 16 | `crawl_fastmoss_hashtag_trends` | Cào 500 thẻ chủ đề/hashtag TikTok Shop | `fastmoss_category_trends.db` |
| 17 | `get_hashtag_trends` | Lấy danh sách hashtag tăng trưởng cao | `fastmoss_category_trends.db` |
| 18 | `search_hashtag_trends` | Tìm kiếm hashtag theo chủ đề | `fastmoss_category_trends.db` |
| 19 | `crawl_fastmoss_mcn` | Cào bảng xếp hạng 300 MCN Agency | `fastmoss_mcn_agencies.db` |
| 20 | `get_mcn_leaderboard` | Lấy danh sách MCN theo doanh số GMV | `fastmoss_mcn_agencies.db` |
| 21 | `search_mcn` | Tìm kiếm Agency MCN | `fastmoss_mcn_agencies.db` |
| 22 | `search_affiliate_products` | Mở rộng từ khóa & tìm kiếm sản phẩm PDP | `products.db` |
| 23 | `audit_seller` | Đánh giá độ uy tín shop/nhà bán hàng | `products.db` |
| 24 | `extract_product_intelligence` | Trích xuất thông số, SKU, ảnh sản phẩm | `products.db` |
| 25 | `get_seed_reviews` | Lọc đánh giá 5 sao & nỗi đau khách hàng | `products.db` |
| 26 | `create_videofactory_project` | Khởi tạo dự án dựng video VideoFactory | `products.db` |
| 27 | `generate_video_storyboard` | Sinh kịch bản phân cảnh 6 scene CRO | `products.db` |
| 28 | `query_marketplace_database` | Truy vấn SQL tùy chỉnh an toàn (Read-only)| Cả 5 CSDL SQLite |
| 29 | `marketplace_doctor` | Chẩn đoán toàn diện sức khỏe hệ thống | Cả 5 CSDL SQLite |
| 30 | `marketplace_repair` | Tự động sửa chữa kết nối & database lock | Cả 5 CSDL SQLite |

---

## 🎯 CHƯƠNG 5: BẢN ĐỒ 21 KỸ NĂNG CHUYÊN SÂU (`skills/`)

Được đăng ký đầy đủ vào **Growth Swarm** trong `cm-skill-index` để AI Agent tự động định tuyến nhiệm vụ:

```
Growth Swarm Skills Portfolio:
├── 1. afflite-master              ← Điều phối viên tổng lực Affiliate E-commerce
├── 2. affiliate-marketplace       ← MCP Server & Database Gateway (5 DBs)
├── 3. cm-browser-crawler          ← Crawler trên profile Chrome sống (Human-like Pacing)
├── 4. fastmoss-hotlist-crawler    ← Săn 500 sản phẩm Hotlist bán chạy nhất
├── 5. fastmoss-top-ai-videos      ← Khảo sát kịch bản & tải thumbnail 120 Video AI
├── 6. fastmoss-market-pulse       ← Phân tích 4 Ma trận góc phần tư thị trường
├── 7. fastmoss-marketing-strategy ← Phân tích kênh KOC & vùng giá vàng
├── 8. fastmoss-category-trends    ← Phân tích 500 xu hướng ngành hàng
├── 9. fastmoss-hashtag-trends     ← Phân tích 500 xu hướng hashtag
├── 10. fastmoss-hashtag-analyzer  ← Đánh giá cạnh tranh ngách video vs video
├── 11. fastmoss-mcn-crawler       ← Khảo sát bảng xếp hạng 300 MCN Agency
├── 12. fastmoss-sql-intelligence  ← Hướng dẫn công thức truy vấn chéo 5 SQLite
├── 13. fastmoss-benchmark         ← Phân tích video đối thủ, ROAS & chi tiêu quảng cáo
├── 14. aff-winning-validator      ← Thẩm định 6 trụ cột AWI (Graceful Degradation)
├── 15. aff-video-product          ← Đóng gói dự án VideoFactory (AIEV)
├── 16. shopee-search              ← Săn sản phẩm tiềm năng trên Shopee
├── 17. shopee-seller              ← Audit độ uy tín gian hàng Shopee Mall / Yêu thích
├── 18. shopee-product             ← Bóc tách PDP, thông số & review Shopee
├── 19. tiktok-search              ← Khảo sát sản phẩm viral trên TikTok Shop
├── 20. tiktok-seller              ← Audit độ uy tín nhà bán TikTok Shop
└── 21. tiktok-product             ← Bóc tách PDP, SKU options & video review TikTok
```

---

## 🔄 CHƯƠNG 6: QUY TRÌNH 6 BƯỚC HOÀN THIỆN MỘT CỖ MÁY BÁN HÀNG AFFILIATE

Khi một AI Agent nhận nhiệm vụ tạo chiến dịch bán hàng tiếp thị liên kết mới, hãy thực hiện theo đúng 6 bước chuẩn hóa này:

```
[BƯỚC 1: QUÉT THỊ TRƯỜNG & TÌM NGÁCH ĐẠI DƯƠNG XANH]
  ├── Gọi: `bin/afflite market-pulse --quadrant blue_ocean`
  └── Chọn ngách có Dung lượng lớn + Tăng trưởng > 20% + Ít cạnh tranh.

[BƯỚC 2: SĂN SẢN PHẨM WINNER TRONG VÙNG GIÁ VÀNG]
  ├── Gọi: `bin/afflite hotlist-search "<từ_khóa>"`
  └── Lọc sản phẩm thuộc khoảng giá 100k - 250k ₫, hoa hồng 18% - 25%, đơn bán > 3.000.

[BƯỚC 3: ĐỐI SOÁT PDP & TRÍCH XUẤT ĐÁNH GIÁ 5 SAO (SEED PROOF)]
  ├── Gọi: `bin/afflite product "<url>"` và `bin/afflite reviews "<url>"`
  └── Lọc ra 3 nỗi đau lớn nhất và 3 lời khen tạo bằng chứng lòng tin.

[BƯỚC 4: LẬP KỊCH BẢN 6 CẢNH CHUẨN CRO & GẮN TAG CẢM XÚC]
  ├── Cảnh 1 (0-3s): Hook giật mình / Thị giác sốc [hook] [sfx:whoosh]
  ├── Cảnh 2 (3-8s): Nỗi đau & Điểm ức chế [excited] [sfx:fizz]
  ├── Cảnh 3-4 (8-20s): Trình diễn giải pháp sủi bọt/bóng loáng [sfx:sparkle]
  ├── Cảnh 5 (20-26s): 3 Thẻ review 5 sao của khách hàng thật (Social Proof)
  └── Cảnh 6 (26-32s): Kêu gọi hành động khẩn cấp Mua 2 tặng 1 [cta] [sfx:kaching]

[BƯỚC 5: TỔNG HỢP GIỌNG ĐỌC ADAM & MASTER ÂM LƯỢNG EBU R128]
  ├── Sử dụng: `/Volumes/Agency/VideoFactory/bin/voice-factory synth -p adam-trained-centroid`
  ├── Kỹ thuật: Kéo dài chữ (`đừ~ng`, `sạ~ch`, `nhì~n`, `mươ~i`) tạo nhịp cuốn hút.
  └── Chuẩn hóa âm thanh đạt -14 LUFS (chuẩn TikTok Shop).

[BƯỚC 6: RENDER VIDEO MP4 9:16 & ĐÓNG GÓI XUẤT BẢN]
  ├── Xuất video MP4 1080x1920 @ 30fps H.264 qua FFmpeg.
  └── Tải lên TikTok Shop kèm hashtag chiến lược và ghim giỏ hàng.
```

---

## 🧪 CHƯƠNG 7: BẰNG CHỨNG NGHIỆM THU & KIỂM THỬ (100% PASSED)

* **Bộ Kiểm Thử Tự Động (Unit Test Suite)**: **33/33 tests OK** (25 core tests + 8 plugin tests).
* **Kiểm Tra Sức Khỏe Toàn Diện (`affiliate doctor`)**:
  ```
  Overall Health: ✅ OPTIMAL_HEALTH (5/5 checks passed)
    ✅ [PASS] Native Database Integrity & WAL (products.db) (1.2ms)
    ✅ [PASS] FastMoss Intelligence Databases (fastmoss_*.db) (0.6ms)
    ✅ [PASS] VideoFactory Engine (AIEV) (0.1ms)
    ✅ [PASS] Chrome Automation & UI Stream (85.0ms)
    ✅ [PASS] Multi-Agent MCP Registries (1.9ms)
  ```
* **Báo Cáo Phân Tầng Dữ Liệu (`affiliate report`)**:
  ```
  1. KHO DỮ LIỆU SẢN PHẨM E-COMMERCE GỐC (NATIVE PRODUCTS.DB — ZERO CLUTTER):
     🛒 [TikTokShop] PHOTOOLEX Đèn RGB Mini Nam Châm 360°... (Win: 9.4/10)
     🛒 [Shopee] UGREEN Chuột Dọc Ergonomic 4000DPI... (Win: 8.8/10)
     📦 Biến thể SKU gốc: 10 | ⭐ Reviews hạt giống: 22 | 🏪 Gian hàng: 2

  2. TÌNH BÁO THỊ TRƯỜNG FASTMOSS (FASTMOSS DEDICATED DATABASES):
     🔥 Hotlist Snapshots: 730 | 📦 FastMoss Products: 501 | 🎬 Benchmark Videos: 17
     📁 Cơ sở dữ liệu: fastmoss_products.db, fastmoss_category_trends.db, fastmoss_mcn_agencies.db, fastmoss_ai_videos.db
  ```

---

## 🧭 CHƯƠNG 8: NGUYÊN TẮC DÀNH CHO AI AGENT KẾ NHIỆM (AGENT HANDOFF RULES)

1. **Nguyên tắc phân giải Resolver**: Luôn tìm kiếm trong `products.db` trước. Chỉ khi không thấy mới tra cứu sang `fastmoss_products.db`.
2. **Nguyên tắc Graceful Degradation**: Module `winning_validator.py` phải luôn tính toán được điểm AWI mượt mà kể cả khi không có dữ liệu FastMoss (fallback sang PDP specs và reviews Shopee/TikTok).
3. **Tuyệt đối không dùng isolated browser**: Luôn ưu tiên crawler gắn trực tiếp vào Active Chrome Profile thông qua AppleScript / DevTools MCP (theo skill `cm-browser-crawler`).
4. **Luôn sử dụng đường dẫn tuyệt đối**:
   * Dữ liệu SQLite: `/Volumes/Agency/Products/data/*.db`
   * Thư mục ảnh thumbnail: `/Volumes/Agency/Products/data/thumbnails/ai_videos/`
   * Dự án VideoFactory: `/Volumes/Agency/Products/videofactory_projects/` và `/Volumes/Agency/VideoFactory/video-projects/`
   * Engine giọng nói: `/Volumes/Agency/VideoFactory/bin/voice-factory` (Python env: `/Volumes/Agency/VideoFactory/.runtime/venv/bin/python`)
5. **Quản lý khóa SQLite (Concurrency Safety)**: Luôn đặt `timeout=30.0` khi kết nối SQLite để tránh lỗi `database is locked`.
6. **An toàn chính sách TikTok Shop**: Tuyệt đối không sinh kịch bản cam kết hiệu quả y tế/chữa bệnh hoặc dùng từ cấm trị mụn/trắng da cấp tốc; ưu tiên các ngành hàng thiết yếu sạch chính sách 100% như **Gia dụng & Tẩy rửa, Tiện ích LED/Công nghệ, Bình giữ nhiệt, Văn phòng phẩm**.
