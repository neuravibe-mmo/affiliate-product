import unittest
from scripts.crawl_fastmoss_category_trends import (
    parse_metric_number,
    parse_trend_indicator,
    build_fastmoss_trends_url
)

class TestFastMossCrawlerParser(unittest.TestCase):
    def test_parse_metric_number(self):
        self.assertEqual(parse_metric_number("1720.00万"), 17200000)
        self.assertEqual(parse_metric_number("3.41万"), 34100)
        self.assertEqual(parse_metric_number("1.4M"), 1400000)
        self.assertEqual(parse_metric_number("25.6K"), 25600)
        self.assertEqual(parse_metric_number("3.2B"), 3200000000)
        self.assertEqual(parse_metric_number("15.5 triệu"), 15500000)
        self.assertEqual(parse_metric_number("1,234"), 1234)
        self.assertEqual(parse_metric_number("500"), 500)
        self.assertEqual(parse_metric_number("-"), 0)
        self.assertEqual(parse_metric_number(""), 0)
        self.assertEqual(parse_metric_number(None), 0)

    def test_parse_trend_indicator(self):
        # UP
        direction, text, val = parse_trend_indicator("+15%")
        self.assertEqual(direction, "UP")
        self.assertEqual(val, 15.0)

        direction, text, val = parse_trend_indicator("Tăng 8")
        self.assertEqual(direction, "UP")
        self.assertEqual(val, 8.0)

        # DOWN
        direction, text, val = parse_trend_indicator("-4%")
        self.assertEqual(direction, "DOWN")
        self.assertEqual(val, -4.0)

        direction, text, val = parse_trend_indicator("Giảm 3")
        self.assertEqual(direction, "DOWN")
        self.assertEqual(val, -3.0)

        # NEW
        direction, text, val = parse_trend_indicator("Mới")
        self.assertEqual(direction, "NEW")
        self.assertEqual(val, 0.0)

        direction, text, val = parse_trend_indicator("New")
        self.assertEqual(direction, "NEW")

        # STABLE
        direction, text, val = parse_trend_indicator("--")
        self.assertEqual(direction, "STABLE")
        self.assertEqual(val, 0.0)

    def test_build_fastmoss_trends_url(self):
        url = build_fastmoss_trends_url(region="VN", page=2, pagesize=100)
        self.assertIn("region=VN", url)
        self.assertIn("page=2", url)
        self.assertIn("pagesize=100", url)

if __name__ == '__main__':
    unittest.main()
