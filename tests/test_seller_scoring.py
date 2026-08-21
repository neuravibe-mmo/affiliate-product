import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from scripts.seller_scoring import calculate_seller_health_score

class TestSellerScoring(unittest.TestCase):
    def test_official_mall_high_reputation(self):
        shop_data = {
            "is_official_shop": 1,
            "is_preferred_plus": 0,
            "is_shopee_verified": 1,
            "follower_count": 134900,
            "rating_star": 4.91,
            "rating_good": 56322,
            "rating_normal": 619,
            "rating_bad": 448,
            "response_rate": 100,
            "response_time_seconds": 346,
            "cancellation_rate": 0.0,
            "operational_years": 3.0
        }
        rating_analytics = {
            "seller_dispute_attitude": "Professional/Supportive",
            "critical_risk_flags": "None",
            "top_complaints": ["Sạc pin bị nóng", "Hộp móp méo"]
        }
        result = calculate_seller_health_score(shop_data, rating_analytics)
        self.assertGreaterEqual(result["health_score"], 9.0)
        self.assertIn("breakdown", result)
        self.assertEqual(result["risk_level"], "LOW_RISK")

    def test_high_risk_seller_with_complaints(self):
        shop_data = {
            "is_official_shop": 0,
            "is_preferred_plus": 0,
            "is_shopee_verified": 0,
            "follower_count": 500,
            "rating_star": 3.8,
            "rating_good": 100,
            "rating_normal": 50,
            "rating_bad": 80,
            "response_rate": 60,
            "response_time_seconds": 7200,
            "cancellation_rate": 8.5,
            "operational_years": 0.5
        }
        rating_analytics = {
            "seller_dispute_attitude": "Blaming Customer",
            "critical_risk_flags": "Khói/Cháy nổ, Từ chối bảo hành",
            "top_complaints": ["Cục sạc bốc khói", "Hàng giả không đúng mô tả"]
        }
        result = calculate_seller_health_score(shop_data, rating_analytics)
        self.assertLess(result["health_score"], 6.0)
        self.assertEqual(result["risk_level"], "HIGH_RISK")

if __name__ == '__main__':
    unittest.main()
