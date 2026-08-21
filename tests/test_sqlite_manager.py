import unittest
import sqlite3
import os
import tempfile
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from scripts.seller_sqlite_manager import init_seller_db, save_seller_data, get_seller_profile

class TestSellerSQLiteManager(unittest.TestCase):
    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.db_path = self.temp_db.name
        self.temp_db.close()

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_init_db_creates_tables(self):
        init_seller_db(self.db_path)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall()]
        conn.close()

        self.assertIn("shops", tables)
        self.assertIn("shop_rating_analytics", tables)
        self.assertIn("shop_vouchers", tables)

    def test_save_and_retrieve_seller_data(self):
        init_seller_db(self.db_path)
        payload = {
            "shop": {
                "shop_id": "1020310358",
                "username": "ugreenofficial0.vn",
                "shop_name": "Ugreen Official Mall",
                "url": "https://shopee.vn/ugreenofficial0.vn",
                "is_official_shop": 1,
                "is_preferred_plus": 0,
                "is_shopee_verified": 1,
                "follower_count": 134900,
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
                "seller_health_score": 9.4
            },
            "rating_analytics": {
                "total_reviews_audited": 57400,
                "star_5_count": 56322,
                "star_4_count": 619,
                "star_3_count": 180,
                "star_2_count": 90,
                "star_1_count": 178,
                "reviews_with_media_count": 12500,
                "reviews_with_comments_count": 28400,
                "product_quality_score": 4.9,
                "seller_service_score": 5.0,
                "delivery_speed_score": 4.8,
                "top_praises": ["Giao hàng siêu nhanh", "Đóng gói cẩn thận", "Hàng chính hãng"],
                "top_complaints": ["Sạc pin bị nóng", "Hộp móp méo"],
                "seller_dispute_attitude": "Professional/Supportive",
                "critical_risk_flags": "None"
            },
            "vouchers": [
                {
                    "voucher_code": "UGREEN10P",
                    "discount_value": "Giảm 10%",
                    "min_spend": 300000.0,
                    "max_discount": 80000.0,
                    "voucher_type": "Shop Voucher",
                    "usage_percentage": 98,
                    "expiry_date": "31.08.2026",
                    "target_scope": "All Products"
                }
            ]
        }

        save_seller_data(payload, self.db_path)
        profile = get_seller_profile("1020310358", self.db_path)

        self.assertIsNotNone(profile)
        self.assertEqual(profile["shop"]["shop_name"], "Ugreen Official Mall")
        self.assertEqual(profile["shop"]["follower_count"], 134900)
        self.assertEqual(len(profile["vouchers"]), 1)
        self.assertEqual(profile["vouchers"][0]["voucher_code"], "UGREEN10P")
        self.assertEqual(profile["rating_analytics"]["product_quality_score"], 4.9)

if __name__ == '__main__':
    unittest.main()
