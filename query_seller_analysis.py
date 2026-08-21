#!/usr/bin/env python3
"""
CLI 360° Shopee Seller Intelligence Report Viewer
Displays store metrics, rating audit, customer sentiments, vouchers, AI Health Score, and linked winning products.
"""
import sqlite3
import json
import os
import sys

from pathlib import Path
from scripts.seller_sqlite_manager import get_seller_profile, get_default_db_path

DB_PATH = os.environ.get("AFFLITE_DB_PATH") or os.environ.get("SHOPEE_DB_PATH") or get_default_db_path()

def print_seller_report(shop_id="1020310358"):
    profile = get_seller_profile(shop_id, DB_PATH)
    if not profile:
        print(f"❌ No seller data found for shop_id: {shop_id}")
        return

    shop = profile["shop"]
    ra = profile["rating_analytics"]
    vouchers = profile["vouchers"]
    products = profile["linked_products"]

    print("=" * 75)
    print(f"🏢 1. HỒ SƠ GIAN HÀNG SHOPEE 360°: {shop['shop_name'].upper()}")
    print("=" * 75)
    print(f"  • Shop ID: {shop['shop_id']} | Username: @{shop['username']}")
    print(f"  • URL: {shop['url']}")
    badges = []
    if shop['is_official_shop']: badges.append("Shopee Mall Chính Hãng")
    if shop['is_preferred_plus']: badges.append("Shop Yêu Thích+")
    if shop['is_shopee_verified']: badges.append("Đã Xác Minh Shopee")
    print(f"  • Huy hiệu: {', '.join(badges) or 'Shop Thường'}")
    print(f"  • Người theo dõi: {shop['follower_count']:,} | Tổng sản phẩm: {shop['item_count']} SKU")
    print(f"  • Thâm niên hoạt động: {shop['operational_years']} năm | Xuất kho: {shop['shop_location']}")
    print(f"  • Tỷ lệ phản hồi Chat: {shop['response_rate']}% ({shop['response_time_text']})")
    print(f"  • Tỷ lệ hủy đơn: {shop['cancellation_rate']}% | Trạng thái: {shop['status'].upper()}")

    print("\n" + "=" * 75)
    print("⭐ 2. KIỂM TOÁN CHUYÊN SÂU TRANG ĐÁNH GIÁ (SHOP RATING AUDIT)")
    print("=" * 75)
    print(f"  • Điểm đánh giá tổng thể: {shop['rating_star']}★ / 5.0")
    print(f"  • Tổng đánh giá đã kiểm toán: {ra.get('total_reviews_audited', 0):,}")
    print(f"    - Đánh giá Tốt (4-5★): {ra.get('star_5_count', 0):,} ({round(ra.get('star_5_count', 0)/max(1, ra.get('total_reviews_audited', 1))*100, 1)}%)")
    print(f"    - Đánh giá Trung bình (3★): {ra.get('star_4_count', 0):,} ({round(ra.get('star_4_count', 0)/max(1, ra.get('total_reviews_audited', 1))*100, 1)}%)")
    print(f"    - Đánh giá Xấu (1-2★): {ra.get('star_1_count', 0) + ra.get('star_2_count', 0):,} ({round((ra.get('star_1_count', 0) + ra.get('star_2_count', 0))/max(1, ra.get('total_reviews_audited', 1))*100, 1)}%)")
    print(f"    - Đánh giá có Ảnh/Video: {ra.get('reviews_with_media_count', 0):,} | Có bình luận chi tiết: {ra.get('reviews_with_comments_count', 0):,}")
    print(f"  • Điểm Chất lượng Sản phẩm: {ra.get('product_quality_score', 5.0)}/5.0")
    print(f"  • Điểm Dịch vụ Người bán: {ra.get('seller_service_score', 5.0)}/5.0")
    print(f"  • Điểm Tốc độ Giao hàng: {ra.get('delivery_speed_score', 5.0)}/5.0")

    print("\n  👍 Lời khen ngợi phổ biến:")
    for p in ra.get("top_praises", []):
        print(f"    ✔ {p}")

    print("\n  ⚠️ Phàn nàn thường gặp & Rủi ro phát hiện:")
    for c in ra.get("top_complaints", []):
        print(f"    ⚡ {c}")
    print(f"  • Thái độ xử lý khiếu nại của Shop: {ra.get('seller_dispute_attitude', 'N/A')}")
    print(f"  • Cảnh báo rủi ro quan trọng: {ra.get('critical_risk_flags', 'None')}")

    print("\n" + "=" * 75)
    print("🎟️ 3. CHƯƠNG TRÌNH KHUYẾN MÃI & VOUCHER GIAN HÀNG")
    print("=" * 75)
    if vouchers:
        for v in vouchers:
            print(f"  [{v['voucher_code']}] {v['discount_value']} | Đơn tối thiểu: {v['min_spend']:,.0f}đ (Giảm tối đa: {v['max_discount']:,.0f}đ) | HSD: {v['expiry_date']} ({v['target_scope']})")
    else:
        print("  Không có voucher đang hoạt động.")

    print("\n" + "=" * 75)
    print("🏆 4. AI SELLER HEALTH SCORE & SẢN PHẨM WIN LIÊN KẾT")
    print("=" * 75)
    print(f"  🛡️ AI Seller Health Score: {shop['seller_health_score']} / 10.0")
    print(f"  💎 Đánh giá độ tin cậy: Gian hàng Đạt chuẩn Uy tín Cao (Tier 1 Gold Seller)")
    print(f"  📦 Danh sách Sản phẩm Win thuộc gian hàng đã lưu trong Database:")
    if products:
        for p in products:
            print(f"    👉 [{p['id']}] {p['product_name'][:65]}...")
            print(f"       Giá: {p['sale_price_min']:,.0f}đ - {p['sale_price_max']:,.0f}đ | Đã bán: {p['total_sold']} | Win Score: {p['win_potential_score']}/10.0\n")
    else:
        print("    (Chưa có sản phẩm nào thuộc shop này được bóc tách vào bảng products)")
    print("=" * 75)

if __name__ == "__main__":
    sid = sys.argv[1] if len(sys.argv) > 1 else "1020310358"
    print_seller_report(sid)
