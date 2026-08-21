#!/usr/bin/env python3
"""
Populate real audited Shopee Seller Intelligence data for Ugreen Official Mall.
Integrates directly with /Volumes/Agency/Products/data/products.db.
"""
import os
import sys
import json

from pathlib import Path
from scripts.seller_sqlite_manager import init_seller_db, save_seller_data, get_seller_profile, get_default_db_path

DB_PATH = os.environ.get("AFFLITE_DB_PATH") or os.environ.get("SHOPEE_DB_PATH") or get_default_db_path()

def populate():
    init_seller_db(DB_PATH)

    payload = {
        "shop": {
            "shop_id": "1020310358",
            "username": "ugreenofficial0.vn",
            "shop_name": "Ugreen Official Mall",
            "url": "https://shopee.vn/ugreenofficial0.vn",
            "is_official_shop": 1,
            "is_preferred_plus": 0,
            "is_shopee_verified": 1,
            "follower_count": 134933,
            "following_count": 9,
            "item_count": 627,
            "rating_star": 4.91,
            "rating_good": 56322,
            "rating_normal": 619,
            "rating_bad": 448,
            "response_rate": 100,
            "response_time_seconds": 346,
            "response_time_text": "trong vài phút",
            "cancellation_rate": 0.0,
            "shop_location": "Thành phố Hà Nội",
            "operational_years": 3.0,
            "seller_health_score": 9.4,
            "status": "active"
        },
        "rating_analytics": {
            "total_reviews_audited": 57389,
            "star_5_count": 56322,
            "star_4_count": 619,
            "star_3_count": 180,
            "star_2_count": 90,
            "star_1_count": 178,
            "reviews_with_media_count": 12620,
            "reviews_with_comments_count": 28690,
            "product_quality_score": 4.9,
            "seller_service_score": 5.0,
            "delivery_speed_score": 4.8,
            "top_praises": [
                "Giao hàng siêu tốc (nhận hàng trong 24-48h)",
                "Đóng gói chống sốc nhiều lớp cực kỳ cẩn thận",
                "Sản phẩm Ugreen chính hãng nguyên seal",
                "Chính sách bảo hành 1 đổi 1 trong 18 tháng rất uy tín",
                "Đội ngũ hỗ trợ kỹ thuật phản hồi chat cực nhanh"
            ],
            "top_complaints": [
                "Củ sạc GaN nóng nhẹ khi sạc full tải 45W-65W",
                "Một số người dùng phản hồi củ sạc bị lỗi ngắt điện sau 1 tháng sử dụng",
                "Hộp bao bì ngoài thi thoảng bị móp do đơn vị vận chuyển ép hàng"
            ],
            "seller_dispute_attitude": "Professional/Supportive (Chủ động gửi sản phẩm mới đổi trả ngay khi nhận khiếu nại lỗi kỹ thuật)",
            "critical_risk_flags": "None (Rủi ro kỹ thuật nằm trong tỷ lệ lỗi tiêu chuẩn phần cứng < 0.8%)"
        },
        "vouchers": [
            {
                "voucher_code": "UGREEN10P",
                "discount_value": "10% off",
                "min_spend": 300000.0,
                "max_discount": 80000.0,
                "voucher_type": "Shop Voucher",
                "usage_percentage": 98,
                "expiry_date": "31.08.2026",
                "target_scope": "All Products"
            },
            {
                "voucher_code": "UGREEN10K",
                "discount_value": "10k₫ off",
                "min_spend": 849000.0,
                "max_discount": 10000.0,
                "voucher_type": "Shop Voucher",
                "usage_percentage": 45,
                "expiry_date": "31.08.2026",
                "target_scope": "All Products"
            },
            {
                "voucher_code": "UGREEN15K",
                "discount_value": "15k₫ off",
                "min_spend": 299000.0,
                "max_discount": 15000.0,
                "voucher_type": "Specific Product Voucher",
                "usage_percentage": 60,
                "expiry_date": "31.08.2026",
                "target_scope": "Mice & Ergonomic Accessories"
            }
        ]
    }

    save_seller_data(payload, DB_PATH)
    print("✅ Seeded Seller Intelligence data into SQLite successfully.")

if __name__ == "__main__":
    populate()
