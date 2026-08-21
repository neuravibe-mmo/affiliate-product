import unittest
import tempfile
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from afflite.db import get_connection
from afflite.shopee import run_shopee_search, run_shopee_seller, run_shopee_product
from afflite.tiktok import run_tiktok_search, run_tiktok_seller, run_tiktok_product
from afflite.video_prompts import generate_video_prompt_package
from shopee_research.sqlite_manager import init_db

class TestAfflitePackage(unittest.TestCase):
    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.db_path = self.temp_db.name
        self.temp_db.close()
        init_db(self.db_path)

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_shopee_search_and_rank(self):
        res = run_shopee_search("chuột công thái học")
        self.assertIn("session_id", res)
        self.assertGreater(res["total_found"], 0)
        self.assertIn("top_winning_products", res)

    def test_tiktok_search_and_rank(self):
        res = run_tiktok_search("đèn quay tiktok")
        self.assertIn("session_id", res)
        self.assertEqual(res.get("platform"), "TikTokShop")
        self.assertGreater(res["total_found"], 0)

    def test_video_prompt_generation(self):
        # First extract a product to populate SQLite
        prod = run_tiktok_product("")
        prod_id = prod["product_id"]
        
        # Generate video prompt package
        vp = generate_video_prompt_package(prod_id)
        self.assertEqual(vp["product_id"], prod_id)
        self.assertIn("storyboard_scenes", vp)
        self.assertEqual(len(vp["storyboard_scenes"]), 6)
        self.assertEqual(vp["total_duration"], "45s")

if __name__ == '__main__':
    unittest.main()
