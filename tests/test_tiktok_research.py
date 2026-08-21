import unittest
import tempfile
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from tiktok_research.tiktok_search_engine import search_and_rank_tiktok_products, expand_tiktok_keywords, calculate_tiktok_win_score
from tiktok_research.tiktok_seller_auditor import audit_tiktok_shop, calculate_tiktok_shop_health_score
from tiktok_research.tiktok_product_extractor import extract_tiktok_product_via_chrome

class TestTikTokResearch(unittest.TestCase):
    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.db_path = self.temp_db.name
        self.temp_db.close()

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_expand_keywords(self):
        kw = expand_tiktok_keywords("đèn rgb")
        self.assertGreater(len(kw), 3)
        self.assertIn("đèn rgb", kw)

    def test_calculate_win_score(self):
        score = calculate_tiktok_win_score(sold=15000, rating=4.9, price=250000, is_official=True)
        self.assertGreaterEqual(score, 9.0)

    def test_seller_health_score(self):
        score = calculate_tiktok_shop_health_score(rating_star=4.9, on_time_dispatch_rate=99.0, cancellation_rate=0.5, response_rate=98.0, followers=50000)
        self.assertGreaterEqual(score, 90.0)

    def test_product_extractor_persists(self):
        res = extract_tiktok_product_via_chrome(db_path=self.db_path)
        self.assertEqual(res["platform"], "TikTokShop")
        self.assertGreater(res["variants_count"], 0)
        self.assertGreater(res["curated_reviews_count"], 0)

if __name__ == '__main__':
    unittest.main()
