# 🗄 Cơ Sở Dữ Liệu SQLite & Hướng Dẫn Lập Trình Python API

> **Database File**: `data/products.db` (có thể tùy biến qua `AFFLITE_DB_PATH`)  
> **Chế độ**: SQLite 3 với `PRAGMA foreign_keys = ON;` và `PRAGMA journal_mode = WAL;`.

---

## 📊 1. Sơ Đồ Quan Hệ Thực Thể (Entity-Relationship Diagram)

```mermaid
erDiagram
    products ||--o{ product_variants : "has variants"
    products ||--o{ product_specifications : "has specs"
    products ||--o{ product_reviews : "has seed reviews"
    products ||--o{ product_media : "has media"
    products ||--o| ai_marketing_insights : "has insights"
    shops ||--o{ products : "sells"
    shops ||--o{ shop_vouchers : "offers"
    search_sessions ||--o{ search_results : "contains"

    products {
        string id PK
        string platform "Shopee | TikTokShop"
        string shop_id FK
        string product_name
        float sale_price_min
        float sale_price_max
        int total_sold
        float rating_score
        float win_potential_score
    }

    product_variants {
        int id PK
        string product_id FK
        string sku_name
        string color
        string power_type
        float price
        string stock_status
    }

    product_reviews {
        int id PK
        string product_id FK
        string username
        int rating
        string review_text
        string media_type "video | image | none"
        string pain_point_tag
        float ai_usefulness_score
    }

    shops {
        string shop_id PK
        string shop_name
        string username
        float rating_star
        int follower_count
        float seller_health_score
    }
```

---

## 🐍 2. Hướng Dẫn Lập Trình Python API (Code Examples)

### A. Kết Nối & Truy Vấn Sản Phẩm Win Score Cao
```python
from afflite.db import get_connection

conn = get_connection()
cursor = conn.cursor()

# Lọc top 5 sản phẩm có tiềm năng Win cao nhất
cursor.execute("""
    SELECT id, platform, product_name, sale_price_min, sale_price_max, total_sold, win_potential_score
    FROM products
    WHERE win_potential_score >= 9.0
    ORDER BY win_potential_score DESC
    LIMIT 5
""")

for row in cursor.fetchall():
    print(f"[{row['platform']}] {row['product_name']} - Win: {row['win_potential_score']}/10")

conn.close()
```

---

### B. Tìm Kiếm & Bóc Tách Sản Phẩm Tự Động
```python
from afflite import run_tiktok_search, run_tiktok_product, generate_video_prompt_package

# 1. Tìm kiếm sản phẩm ngách
results = run_tiktok_search("đèn rgb mini nam châm")
print(f"Đã tìm thấy {results['total_found']} sản phẩm.")

# 2. Bóc tách sản phẩm & reviews
prod_data = run_tiktok_product("https://www.tiktok.com/view/product/1729463065317050819")
print(f"Đã lưu sản phẩm {prod_data['product_id']} vào CSDL.")

# 3. Tạo kịch bản 6 cảnh
package = generate_video_prompt_package(prod_data["product_id"])
print(f"Tổng số cảnh kịch bản: {len(package['storyboard_scenes'])}")
```
