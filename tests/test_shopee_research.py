import unittest
import tempfile
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from shopee_research.search_engine import search_and_rank_products, expand_keywords, calculate_affiliate_win_score, classify_price_tier
from shopee_research.seller_auditor import audit_shop, calculate_seller_health_score
from shopee_research.product_extractor import extract_and_save_product

class TestShopeeResearch(unittest.TestCase):
    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.db_path = self.temp_db.name
        self.temp_db.close()

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_expand_keywords(self):
        kw = expand_keywords("chuột công thái học")
        self.assertGreater(len(kw), 3)

    def test_calculate_win_score(self):
        score = calculate_affiliate_win_score(sold=5000, rating=4.9, price=300000, is_mall=True)
        self.assertGreaterEqual(score, 9.0)

    def test_price_tier(self):
        self.assertEqual(classify_price_tier(150000), "Budget (<200k)")
        self.assertEqual(classify_price_tier(350000), "Mid-Range (200k-600k)")
        self.assertEqual(classify_price_tier(750000), "Premium (>600k)")

    def test_product_extractor_persists(self):
        res = extract_and_save_product(db_path=self.db_path)
        self.assertEqual(res["product_id"], "shopee_ugreen_mouse_44426785177")
        self.assertGreater(res["reviews_count"], 0)

if __name__ == '__main__':
    unittest.main()
