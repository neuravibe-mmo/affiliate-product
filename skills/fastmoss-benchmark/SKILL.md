---
name: fastmoss-benchmark
description: Extract high-revenue competitor videos (28-day sales, ad spend, ROAS, plays, URLs), SKU volume shares, seller vs KOC dominance, and related product graphs from FastMoss into dedicated fastmoss_products.db.
---

# 📈 FastMoss Competitor Video & Market Benchmark (`fastmoss-benchmark`)
*Thuộc Plugin: **`afflite-master-connector`***

## 1. Tổng Quan & Vai Trò

**`fastmoss-benchmark`** là kỹ năng chuyên gia thu thập, phân tích và khai thác dữ liệu tình báo đối thủ từ nền tảng **FastMoss** (chuyên trang phân tích dữ liệu TikTok Shop hàng đầu thế giới), lưu trữ hoàn toàn độc lập trong **`data/fastmoss_products.db`**:

1. **Kho Video Bán Hàng 28 Ngày (Top Revenue Videos)**:
   * Trích xuất chính xác URL video TikTok thực tế, tác giả KOC (@username, followers).
   * Doanh số bán ra (28 ngày qua), doanh thu thực tế (28 ngày qua).
   * Chi phí chi tiêu quảng cáo (Ad Spend 28 ngày) và chỉ số hiệu quả hoàn vốn quảng cáo (**ROAS 28 ngày**).
   * Lượt xem (Plays), Lượt thích (Likes), Lượt bình luận (Comments), Tỷ lệ tương tác (Engagement Rate %).
   * Thời gian đăng tải và **Bóc tách công thức Hook mở đầu** để nạp vào AI Copywriter.
2. **Thẩm Định Độc Quyền & Phân Bổ KOC (Affiliate Viability)**:
   * Phân tích xem chính Shop có tự livestream/tự làm video chiếm hết đơn không (`Self-selling revenue share`).
   * Đo lường mức độ tập trung doanh thu ở Top 3 KOL lớn (`Top KOC concentration ratio`).
   * Đếm số lượng KOC vừa và nhỏ vẫn kiếm được đơn hàng đều đặn (`Long-tail creators`).
3. **Phân Tích Mẫu Mã SKU Bán Chạy (SKU Volume Share)**:
   * Xác định chính xác biến thể (màu sắc, combo, kích thước) nào đóng góp >50% doanh số để AI đưa làm tâm điểm trong Scene 1 & 3 của VideoFactory.
4. **Mạng Lưới Đồ Thị Sản Phẩm Mua Kèm (Related Graph Network)**:
   * Thiết lập đồ thị sản phẩm liên quan và điểm tương quan (%) để gợi ý combo cross-sell / up-sell.

---

## 🎯 2. Khi Nào Kích Hoạt Kỹ Năng (Triggers)

* Khi người dùng dán bất kỳ link FastMoss nào: `https://www.fastmoss.com/vi/e-commerce/detail/...` hoặc `https://www.fastmoss.com/vi/e-commerce/search?...`.
* Khi người dùng yêu cầu:
  * *"Phân tích đối thủ trên FastMoss cho link này"*
  * *"Tìm các video bán chạy nhất và câu hook của sản phẩm này trên FastMoss"*
  * *"Xem chỉ số quảng cáo và ROAS của các video đối thủ"*
  * *"Kiểm tra xem sản phẩm này shop có tự bán hay chia cho KOC làm affiliate"*
  * *"Mẫu mã nào của sản phẩm này bán chạy nhất trên TikTok Shop"*

---

## 🛠️ 3. Quy Trình Trích Xuất Dữ Liệu Chi Tiết (Standard Workflow)

```mermaid
sequenceDiagram
    participant User as Người Dùng / Agent
    participant Skill as fastmoss-benchmark
    participant Chrome as Google Chrome (FastMoss Tab)
    participant DB as SQLite (fastmoss_products.db)
    participant VF as VideoFactory Bridge

    User->>Skill: afflite benchmark <url_or_id>
    Skill->>Chrome: Quét tab FastMoss đang mở / Gửi request
    Chrome-->>Skill: Bóc tách Video 28d, Ads, SKU share, KOC ratio
    Skill->>DB: Ghi vào fastmoss_benchmark_videos, fastmoss_sku_analytics, fastmoss_affiliate_viability
    Skill->>VF: Cung cấp SKU bán chạy nhất & Video Hook mẫu
    Skill->>User: Trả về Báo cáo Tình Báo Đối Thủ Đầy Đủ
```

---

## 💻 4. Lệnh Sử Dụng Qua CLI & MCP

### A. Dòng Lệnh Terminal Toàn Cục:
```bash
# 1. Bóc tách toàn diện dữ liệu từ Link FastMoss hoặc ID:
afflite benchmark "https://www.fastmoss.com/vi/e-commerce/detail/1736384311671555227"

# 2. Xem danh sách các video bán chạy nhất kèm chỉ số Ads, ROAS và công thức Hook:
afflite videos "1736384311671555227"

# 3. Xem mạng lưới sản phẩm liên quan:
afflite graph "1736384311671555227"

# 4. Thẩm định chỉ số Winning Product:
afflite validate "1736384311671555227"
```

### B. Gọi Qua MCP Tool (Từ Antigravity, Claude, Codex, Cursor):
```json
{
  "name": "extract_fastmoss_benchmark",
  "arguments": {
    "url_or_id": "https://www.fastmoss.com/vi/e-commerce/detail/1736384311671555227"
  }
}
```

---

## 🗄️ 5. Các Bảng SQLite Được Cập Nhật Tự Động Trong `fastmoss_products.db`
* `fastmoss_benchmark_videos`: Chứa URL video, lượt bán 28d, doanh thu 28d, Ads spend 28d, ROAS 28d, views, hook.
* `fastmoss_affiliate_viability`: Chứa tỷ lệ shop tự bán, tỷ lệ tập trung Top KOC, số KOC ra đơn.
* `fastmoss_sku_analytics`: Chứa chi tiết mẫu mã, giá bán, kho hàng, % đóng góp doanh số.
* `fastmoss_related_graph`: Chứa đồ thị sản phẩm liên quan kèm điểm tương quan %.

---

## 🔗 6. Nguyên Tắc Bắt Buộc: Xác Minh Link Video Thật (Anti-Fake Link & Verification Gate)

1. **BẮT BUỘC KÈM LINK VIDEO THẬT ĐỂ DOUBLE-CHECK**:
   - Mọi video benchmark trích xuất từ FastMoss/TikTok phải trả về URL video gốc có thể click được (`https://www.tiktok.com/@{handle}/video/{video_id}` hoặc link FastMoss canonical).
2. **TỰ ĐỘNG KIỂM TRA ĐỘ TỒN TẠI TRƯỚC KHI TRẢ VỀ (PROACTIVE LINK VERIFICATION)**:
   - Hệ thống/Agent phải chủ động kiểm tra trạng thái HTTP 200 / Video ID 19 chữ số trong cơ sở dữ liệu `fastmoss_products.db` hoặc từ Active Chrome Tab DOM.
   - Nếu video bị gỡ (404), ẩn (private) hoặc khóa: Phải ghi rõ trạng thái `[Video đã ẩn/xóa/private - ID: {id}]`.
3. **NGHIÊM CẤM TỰ BỊA LINK ẢO (ZERO-FAKE LINK POLICY)**:
   - Tuyệt đối không sinh ra URL giả định dạng ngẫu nhiên. Nếu chưa có link video thật được xác minh, phải nêu rõ: *"Chưa có link video trực tiếp được xác thực; chỉ có phân tích dựa trên dữ liệu ngành/tổng hợp từ sản phẩm"*.
