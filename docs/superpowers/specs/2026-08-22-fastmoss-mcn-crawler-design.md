# 📐 Thiết Kế Kỹ Thuật: FastMoss MCN & Agency Leaderboard Crawler & Intelligence System

**Ngày lập**: 22-08-2026  
**Mục tiêu**: Thu thập tự động 30 trang danh sách BXH MCN (Agency) TikTok hàng đầu từ FastMoss (`https://www.fastmoss.com/vi/agency/mcn/search?page=1&pagesize=10`), lưu trữ vào SQLite độc lập và tích hợp CLI + MCP Tools.

---

## 1. Kiến Trúc Cơ Sở Dữ Liệu Độc Lập (`data/fastmoss_mcn_agencies.db`)

Cơ sở dữ liệu tách biệt 100%, kích hoạt chế độ `PRAGMA journal_mode = WAL` và `PRAGMA busy_timeout = 30000`:

```
data/
├── products.db                   # PDP sản phẩm, Reviews, VideoFactory
├── fastmoss_category_trends.db   # Category Trends & Hashtag Insights (500 thẻ)
└── fastmoss_mcn_agencies.db      # (MỚI) 300 MCN & TikTok Shop Agencies
```

### Schema Chi Tiết:

1. **`mcn_snapshots`**:
   * `id`: INTEGER PRIMARY KEY AUTOINCREMENT
   * `session_id`: TEXT (vd: `sess_mcn_20260822_020000`)
   * `crawled_at`: TIMESTAMP DEFAULT CURRENT_TIMESTAMP
   * `region`: TEXT (VN, GLOBAL, US, TH...)
   * `page_number`: INTEGER (1 đến 30)
   * `rank_position`: INTEGER (1 đến 300)
   * `mcn_id`: TEXT NOT NULL
   * `mcn_name`: TEXT NOT NULL
   * `logo_url`: TEXT
   * `country`: TEXT
   * `creator_count`: INTEGER (Tổng số Creator trực thuộc)
   * `total_followers`: INTEGER (Tổng số Follower tích lũy)
   * `gmv_28d`: REAL (Doanh số 28 ngày qua)
   * `video_count`: INTEGER
   * `live_count`: INTEGER
   * `raw_json`: TEXT

2. **`mcn_analytics`**:
   * `mcn_id`: TEXT PRIMARY KEY
   * `mcn_name`: TEXT NOT NULL
   * `country`: TEXT
   * `latest_rank`: INTEGER
   * `previous_rank`: INTEGER
   * `rank_delta`: INTEGER
   * `latest_creator_count`: INTEGER
   * `latest_followers`: INTEGER
   * `latest_gmv_28d`: REAL
   * `tier_level`: TEXT (`TIER_1_MEGA`, `TIER_2_GROWTH`, `TIER_3_BOUTIQUE`)
   * `last_crawled_at`: TIMESTAMP

3. **`crawl_sessions`**:
   * `session_id`: TEXT PRIMARY KEY
   * `crawl_type`: TEXT DEFAULT 'MCN'
   * `region`: TEXT
   * `started_at`: TIMESTAMP, `ended_at`: TIMESTAMP
   * `pages_crawled`: INTEGER, `total_records`: INTEGER
   * `status`: TEXT (`SUCCESS`, `PARTIAL`, `ERROR`)

---

## 2. Cơ Chế Điều Khiển Chrome & Giả Lập Người Thật (Human Pacing)

* **Điều hướng tuần tự**: Lặp qua 30 trang `https://www.fastmoss.com/vi/agency/mcn/search?page={p}&pagesize=10`.
* **Cuộn trang tự nhiên**: Cuộn 3–5 nấc (300px–500px/nấc), dừng quan sát số liệu 1.8s–3.2s, thi thoảng cuộn ngược lên 150px.
* **Nghỉ giải lao (Micro-break)**: Nghỉ 6.0s–8.5s sau mỗi 4 trang để tránh spam.

---

## 3. Giao Diện Dòng Lệnh (CLI) & MCP Tools

### A. Lệnh CLI:
```bash
# 1. Cào toàn bộ 30 trang MCN:
afflite mcn-leaderboard --pages 30 --region VN

# 2. Xem báo cáo Top MCN có doanh số cao nhất:
afflite mcn-leaderboard --report-only

# 3. Tìm kiếm Agency theo tên:
afflite mcn-search "DC Media"
```

### B. MCP Tools Mới:
* `crawl_fastmoss_mcn_leaderboard(region, max_pages)`
* `get_mcn_leaderboard(limit, sort_by)`
* `search_mcn_agencies(query)`

---

## 4. Skill Mới Đóng Gói
* **`skills/fastmoss-mcn-crawler/SKILL.md`**: Đăng ký vào Growth Swarm trong `cm-skill-index` và đồng bộ qua Claude & Codex.
