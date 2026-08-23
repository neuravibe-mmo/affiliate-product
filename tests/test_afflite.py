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

from afflite.video_factory_bridge import create_videofactory_project, list_videofactory_projects
from afflite.mcp_server import handle_tool_call, TOOLS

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

    def test_videofactory_project_creation(self):
        with tempfile.TemporaryDirectory() as temp_vf_dir:
            prod = run_tiktok_product("")
            prod_id = prod["product_id"]
            res = create_videofactory_project(prod_id, vf_dir=temp_vf_dir)
            self.assertEqual(res["status"], "success")
            self.assertEqual(res["total_scenes"], 6)
            self.assertTrue(os.path.exists(os.path.join(res["project_path"], "meta.json")))
            self.assertTrue(os.path.exists(os.path.join(res["project_path"], "index.html")))

    def test_mcp_tools_list_and_call(self):
        self.assertGreaterEqual(len(TOOLS), 15)
        res = handle_tool_call("search_affiliate_products", {"query": "chuột không dây", "platform": "all"})
        self.assertIn("shopee", res)
        self.assertIn("tiktok", res)
        
        # Test get_category_trends tool call
        trends_res = handle_tool_call("get_category_trends", {"region": "VN", "limit": 5})
        self.assertIn("categories", trends_res)
        self.assertIn("count", trends_res)

if __name__ == '__main__':
    unittest.main()
