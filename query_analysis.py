import sqlite3
import json
import os
from pathlib import Path

DB_PATH = os.environ.get("AFFLITE_DB_PATH") or str(Path(__file__).resolve().parent / "data" / "products.db")
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("="*75)
print("📦 TỔNG HỢP SẢN PHẨM TIỀM NĂNG E-COMMERCE (SHOPEE & TIKTOK SHOP)")
print("="*75)
cursor.execute("""
SELECT id, platform, product_name, brand, shop_name, sale_price_min, sale_price_max,
       discount_percentage, total_sold, rating_score, rating_count, win_potential_score
FROM products
ORDER BY win_potential_score DESC
""")
prods = cursor.fetchall()
for p in prods:
    plat_icon = "📱 [TikTok Shop]" if p['platform'] == 'TikTokShop' else "🛒 [Shopee]"
    print(f"\n{plat_icon} {p['product_name']}")
    print(f"  • Thương hiệu: {p['brand']} | Gian hàng: {p['shop_name']}")
    print(f"  • Giá bán: {p['sale_price_min']:,.0f}đ - {p['sale_price_max']:,.0f}đ (Giảm {p['discount_percentage']}%)")
    print(f"  • Lượt bán: {p['total_sold']:,} | Điểm đánh giá: {p['rating_score']}★ ({p['rating_count']} reviews)")
    print(f"  • Điểm Tiềm Năng Win: {p['win_potential_score']}/10 🏆")

print("\n" + "="*75)
print("🎨 CHI TIẾT CÁC BIẾN THỂ SKU (BÓC TÁCH TỪ SELECT OPTIONS / PHÂN LOẠI)")
print("="*75)
cursor.execute("""
SELECT p.platform, v.product_id, v.sku_name, v.color, v.power_type, v.price, v.stock_status
FROM product_variants v
JOIN products p ON v.product_id = p.id
ORDER BY p.platform, v.price ASC
""")
variants = cursor.fetchall()
for v in variants:
    print(f"  [{v['platform']}] {v['sku_name']} | Màu: {v['color']} | Nguồn: {v['power_type']} | Giá: {v['price']:,.0f}đ ({v['stock_status']})")

print("\n" + "="*75)
print("⭐ TOP REVIEWS CÒ MỒI CÓ MEDIA (SEED SOCIAL PROOF)")
print("="*75)
cursor.execute("""
SELECT p.platform, r.username, r.rating, r.variation_bought, r.review_text, r.pain_point_tag, r.media_type, r.ai_usefulness_score
FROM product_reviews r
JOIN products p ON r.product_id = p.id
WHERE r.media_type != 'none'
ORDER BY r.ai_usefulness_score DESC, r.rating DESC
LIMIT 6
""")
reviews = cursor.fetchall()
for i, r in enumerate(reviews, 1):
    print(f"\n  Review #{i} [{r['platform']}] | {r['username']} ({r['rating']}★) - [{r['variation_bought']}] | Media: {r['media_type']}")
    print(f"    Nỗi đau: {r['pain_point_tag']}")
    print(f"    Nội dung: \"{r['review_text']}\"")
    print(f"    AI Usefulness: {r['ai_usefulness_score']}/5.0")

conn.close()
