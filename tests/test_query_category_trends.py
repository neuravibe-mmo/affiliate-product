import unittest
import os
import tempfile
from afflite.fastmoss_trends_db import init_trends_db, save_category_snapshot, update_analytics_for_session
from scripts.query_category_trends import format_trend_row, get_summary_stats

class TestQueryCategoryTrends(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_query_trends.db")
        init_trends_db(self.db_path)

        # Seed data
        sess = "sess_001"
        save_category_snapshot(sess, "VN", 1, {
            "rank_position": 1,
            "category_name": "Thời trang nữ",
            "category_path": "Thời trang / Nữ",
            "trend_direction": "UP",
            "trend_change_text": "+25%",
            "trend_change_value": 25.0,
            "heat_index": 99.2,
            "impressions": 2500000,
            "likes": 120000,
            "shares": 15000,
            "comments": 6000
        }, db_path=self.db_path)

        update_analytics_for_session(sess, "VN", db_path=self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_format_trend_row(self):
        row = {
            "latest_rank": 1,
            "category_name": "Thời trang nữ",
            "growth_trend": "RAPID_GROWTH",
            "latest_heat_index": 99.2,
            "latest_impressions": 2500000,
            "rank_delta": 0
        }
        line = format_trend_row(row)
        self.assertIn("Thời trang nữ", line)
        self.assertIn("99.2", line)

    def test_get_summary_stats(self):
        stats = get_summary_stats(region="VN", db_path=self.db_path)
        self.assertEqual(stats["total_categories"], 1)
        self.assertEqual(stats["total_impressions"], 2500000)

if __name__ == '__main__':
    unittest.main()
