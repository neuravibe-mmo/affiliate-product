import unittest
import os
import tempfile
import sqlite3
from afflite.fastmoss_trends_db import (
    init_trends_db,
    start_crawl_session,
    save_category_snapshot,
    update_analytics_for_session,
    finish_crawl_session,
    get_top_rising_categories,
    get_trends_db_connection
)

class TestFastMossTrendsDB(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_trends.db")
        self.conn = init_trends_db(self.db_path)

    def tearDown(self):
        self.conn.close()
        self.temp_dir.cleanup()

    def test_init_and_tables(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [r[0] for r in cursor.fetchall()]
        self.assertIn("category_trend_snapshots", tables)
        self.assertIn("category_trend_analytics", tables)
        self.assertIn("crawl_sessions", tables)

    def test_crawl_session_lifecycle_and_snapshots(self):
        session_id = "sess_test_001"
        start_crawl_session(session_id, region="VN", db_path=self.db_path)

        # Snapshot 1
        item_1 = {
            "rank_position": 1,
            "category_name": "Thời trang nữ",
            "category_path": "Thời trang / Nữ",
            "trend_direction": "UP",
            "trend_change_text": "+15%",
            "trend_change_value": 15.0,
            "heat_index": 98.5,
            "impressions": 1500000,
            "likes": 85000,
            "shares": 12000,
            "comments": 4500,
            "raw_json": "{}"
        }
        rec_id = save_category_snapshot(session_id, "VN", 1, item_1, db_path=self.db_path)
        self.assertGreater(rec_id, 0)

        # Snapshot 2
        item_2 = {
            "rank_position": 2,
            "category_name": "Đồ gia dụng",
            "category_path": "Gia dụng",
            "trend_direction": "NEW",
            "trend_change_text": "Mới",
            "trend_change_value": 0.0,
            "heat_index": 91.2,
            "impressions": 800000,
            "likes": 32000,
            "shares": 5000,
            "comments": 1200,
            "raw_json": "{}"
        }
        save_category_snapshot(session_id, "VN", 1, item_2, db_path=self.db_path)

        update_analytics_for_session(session_id, region="VN", db_path=self.db_path)
        finish_crawl_session(session_id, pages_count=1, total_records=2, status="SUCCESS", notes="All good", db_path=self.db_path)

        # Verify analytics
        top_rising = get_top_rising_categories(region="VN", limit=5, db_path=self.db_path)
        self.assertEqual(len(top_rising), 2)
        self.assertEqual(top_rising[0]["category_name"], "Thời trang nữ")
        self.assertEqual(top_rising[0]["latest_rank"], 1)
        self.assertEqual(top_rising[0]["growth_trend"], "RAPID_GROWTH")

if __name__ == '__main__':
    unittest.main()
