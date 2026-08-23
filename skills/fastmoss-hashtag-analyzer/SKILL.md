---
name: fastmoss-hashtag-analyzer
description: Search hashtags/topics in SQLite, evaluate niche competition via Video vs Video battle matrix, calculate Niche Opportunity Score (0-100), and recommend winning AI hooks for TikTok Shop.
---

# ⚔️ FastMoss Hashtag Niche & Video vs Video Analyzer (`fastmoss-hashtag-analyzer`)
*Thuộc Plugin: **`afflite-master-connector`***

## 1. Tổng Quan

**`fastmoss-hashtag-analyzer`** là kỹ năng chuyên gia tìm kiếm, truy vấn và thẩm định mức độ cạnh tranh ngách theo **Hashtag & Video vs Video**:
1. **Tìm kiếm & Truy vấn Mờ (Fuzzy Search)**: Tìm kiếm tức thì trong 500 thẻ xu hướng đã lưu trữ theo từ khóa (vd: "laptop", "chuột", "mỹ phẩm", "#ReviewCongNghe").
2. **Ma Trận Đối Đầu Video vs Video (Battle Matrix)**:
   * **Video Top 1 (Organic Virality)**: Bóc tách lượt view tự nhiên, tỷ lệ tương tác (Engagement %) và công thức Hook thành công.
   * **Video Top 2 (Paid Ads / Spark Ads)**: Đánh giá tỷ lệ đối thủ chạy quảng cáo và cách đối phó.
   * **Video Cơ Hội Cho Bạn (AI Strategy)**: Gợi ý cách KOC mới vượt mặt đối thủ bằng Video 6 cảnh CRO chuẩn VideoFactory.
3. **Chỉ Số Cơ Hội Ngách (Niche Opportunity Score / 100)**:
   * 🟢 **Đại Dương Xanh (Score ≥ 80)**: Lượng view cao, video ít, KOC nhỏ cực kỳ dễ lên xu hướng.
   * 🟡 **Tiềm Năng (Score 65 - 79)**: Cạnh tranh vừa phải, cần Hook độc lạ và âm thanh cảm xúc.
   * 🔴 **Bão Hòa (Score < 65)**: Shop lớn và KOL triệu follow ôm sóng.

---

## 💻 2. Cách Sử Dụng CLI & MCP

```bash
# 1. Tìm kiếm thẻ Hashtag theo từ khóa:
afflite hashtag-search "laptop"
afflite hashtag-search "congnghe"

# 2. Phân tích đối đầu Video vs Video và chấm điểm cơ hội ngách:
afflite hashtag-niche "#GiaDoLaptop"
afflite hashtag-niche "#ReviewCongNghe"
afflite hashtag-niche "#DenRGBMini"
```

### Gọi Qua MCP Tool (Từ Antigravity, Claude, Codex):
```json
{
  "name": "analyze_hashtag_niche",
  "arguments": {
    "tag_name": "#GiaDoLaptop"
  }
}
```
