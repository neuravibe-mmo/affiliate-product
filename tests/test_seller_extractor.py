import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from scripts.seller_extractor import parse_seller_payload

class TestSellerExtractor(unittest.TestCase):
    def test_parse_seller_payload(self):
        mock_api = {
            "data": {
                "shopid": 1020310358,
                "name": "Ugreen Official Mall",
                "item_count": 627,
                "rating_star": 4.914844,
                "rating_bad": 448,
                "rating_good": 56322,
                "rating_normal": 619,
                "response_rate": 100,
                "response_time": 346,
                "follower_count": 134933,
                "is_official_shop": True,
                "is_shopee_verified": True,
                "shop_location": "Thành phố Hà Nội"
            }
        }
        mock_storefront_text = """
        Ugreen Official Mall
        followers: 134,9k
        following: 9
        Chat Performance: 100% (within minutes)
        joined: 3 years ago
        10% off
        Min. Spend 300k₫ Capped at 80k₫
        10k₫ off
        Min. Spend 849k₫
        """
        mock_rating_text = """
        4.9 out of 5
        bgghhetuhhh
        2026-08-20 10:30 | Variation: Hoa Kỳ cắm đen,Chỉ bộ sạc 45W
        Tốc độ: sạc cũng nhanh
        Chất lượng: tôi sử dụng khoảng 1 tháng là bị hư liền
        breque_store
        2026-08-17 17:21 | Variation: Màu xanh da trời
        Ai có ý định mua thì đọc qua nha... bắt đầu bóc khói lên
        """

        payload = parse_seller_payload(mock_api, mock_rating_text, mock_storefront_text, username="ugreenofficial0.vn")

        self.assertEqual(payload["shop"]["shop_id"], "1020310358")
        self.assertEqual(payload["shop"]["shop_name"], "Ugreen Official Mall")
        self.assertEqual(payload["shop"]["is_official_shop"], 1)
        self.assertGreaterEqual(payload["shop"]["seller_health_score"], 8.0)
        self.assertGreater(len(payload["vouchers"]), 0)
        self.assertEqual(payload["rating_analytics"]["total_reviews_audited"], 57389)

if __name__ == '__main__':
    unittest.main()
