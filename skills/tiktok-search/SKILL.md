---
name: tiktok-search
description: Use when searching TikTok Shop for viral product ideas, expanding TikTok search keywords and hashtags, ranking search results, grouping by price tiers, and discovering high-converting affiliate products into SQLite.
---

# 🔍 TikTok Shop Search & Viral Product Discovery (`tiktok-search`)
*Thuộc Plugin: **`tiktok-affiliate`***

## Overview

**`tiktok-search`** là công cụ AI nghiên cứu thị trường và tìm kiếm sản phẩm tiềm năng bán chạy trên **TikTok Shop** (`shop.tiktok.com/vn`):
1. **AI Keyword & Hashtag Expander**: Từ 1 ý tưởng sản phẩm thô, tự động phân tích và sinh ra 6-8 từ khóa tìm kiếm & hashtag viral có nhu cầu mua sắm cao.
2. **TikTok Shop Search Automation**: Tự động hóa quét kết quả tìm kiếm trên `shop.tiktok.com/vn/search` theo bộ lọc Bán chạy nhất.
3. **Phân nhóm phân khúc giá**: Tự động gom cụm thành 3 nhóm (*Budget <150k*, *Impulse Buy Sweetspot 150k-500k*, *High-Ticket >500k*).
4. **Affiliate Win Scoring**: Chấm điểm tiềm năng Win theo 4 trọng số: Lượt bán (35%) + Đánh giá sao (25%) + Vùng giá Impulse Buy (20%) + Uy tín Shop Mall (20%).
5. **Lưu trữ SQLite**: Lưu toàn bộ phiên tìm kiếm (`search_sessions`) và danh sách kết quả (`search_results`) vào file `products.db` với `platform = 'TikTokShop'`.

---

## 🎯 Khi Nào Sử Dụng (Triggers)

* Khi người dùng yêu cầu: *"Tìm sản phẩm đèn quay TikTok bán chạy", "Research ngành hàng phụ kiện livestream trên TikTok Shop", "Lọc top sản phẩm win làm affiliate video"*.
* Khi cần tìm kiếm đa từ khóa và gom nhóm sản phẩm theo phân khúc giá trên TikTok Shop.

---

## 🏗️ Lệnh Thực Thi & Truy Vấn

```bash
python3 ~/.gemini/config/plugins/tiktok-affiliate/skills/tiktok-search/scripts/tiktok_search_engine.py "đèn quay tiktok"
```

```sql
-- Lấy top 5 sản phẩm TikTok Shop có điểm Win cao nhất:
SELECT product_name, price, total_sold, rating_score, price_tier, affiliate_win_score, url 
FROM search_results 
WHERE session_id LIKE 'tiktok_%'
ORDER BY affiliate_win_score DESC 
LIMIT 5;
```
