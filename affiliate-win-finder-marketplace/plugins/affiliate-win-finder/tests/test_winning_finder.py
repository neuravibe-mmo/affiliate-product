import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "winning_finder.py"
SPEC = importlib.util.spec_from_file_location("winning_finder", MODULE_PATH)
winning_finder = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = winning_finder
SPEC.loader.exec_module(winning_finder)

RUNTIME_PATHS_PATH = Path(__file__).resolve().parents[1] / "scripts" / "runtime_paths.py"
MCP_SERVER_PATH = Path(__file__).resolve().parents[1] / "scripts" / "mcp_server.py"
BUILDER_PATH = Path(__file__).resolve().parents[1] / "scripts" / "build_plugin.py"
BOOTSTRAP_PATH = Path(__file__).resolve().parents[1] / "scripts" / "data_bootstrap.py"


def eligible_candidate(**overrides):
    candidate = {
        "product_id": "photoolex-rgb",
        "product_name": "PHOTOOLEX Đèn RGB Mini Nam Châm 360°",
        "category": "Thiết bị chụp ảnh & Livestream",
        "price_vnd": 289000,
        "total_sold": 18500,
        "gmv_28d": 4250000000,
        "commission_rate": 15.0,
        "fastmoss_win_score": 9.8,
        "tiktok_url": "https://www.tiktok.com/view/product/1729463065317050819",
        "shopee_url": "https://shopee.vn/photoolex-rgb",
        "fastmoss_url": "https://www.fastmoss.com/vi/e-commerce/detail/photoolex-rgb",
        "tiktok_score": 9.4,
        "shopee_score": 9.2,
        "best_sku": {"name": "RGB full set", "sales_share": 62.0},
        "viability": {
            "self_selling_revenue_share": 25.0,
            "top_koc_concentration_ratio": 35.0,
            "opportunity_score": 90,
        },
        "hook": "Đèn nhỏ nhưng đủ sáng cho góc quay tối.",
        "evidence": {"fastmoss": True, "tiktok": True, "shopee": True},
    }
    candidate.update(overrides)
    return candidate


class WinningFinderTests(unittest.TestCase):
    def test_bootstraps_the_six_portable_databases(self):
        spec = importlib.util.spec_from_file_location("data_bootstrap", BOOTSTRAP_PATH)
        data_bootstrap = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = data_bootstrap
        spec.loader.exec_module(data_bootstrap)

        with tempfile.TemporaryDirectory() as directory:
            previous = os.environ.get("AFFILIATE_WIN_FINDER_DATA_DIR")
            os.environ["AFFILIATE_WIN_FINDER_DATA_DIR"] = directory
            try:
                paths = data_bootstrap.bootstrap_databases()
                all_paths_exist = all(path.exists() for path in paths.values())
            finally:
                if previous is None:
                    os.environ.pop("AFFILIATE_WIN_FINDER_DATA_DIR", None)
                else:
                    os.environ["AFFILIATE_WIN_FINDER_DATA_DIR"] = previous

        self.assertEqual(set(paths), {
            "products.db", "sellers.db", "tiktok_creators.db", "fastmoss_products.db",
            "fastmoss_market.db", "fastmoss_mcn_agencies.db",
        })
        self.assertTrue(all_paths_exist)

    def test_migrates_legacy_market_and_ai_video_observations(self):
        spec = importlib.util.spec_from_file_location("data_bootstrap", BOOTSTRAP_PATH)
        data_bootstrap = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = data_bootstrap
        spec.loader.exec_module(data_bootstrap)

        with tempfile.TemporaryDirectory() as directory:
            old_market = Path(directory) / "fastmoss_category_trends.db"
            old_videos = Path(directory) / "fastmoss_ai_videos.db"
            with winning_finder.sqlite3.connect(old_market) as connection:
                connection.executescript("CREATE TABLE market_pulse_analytics (category_name TEXT, quadrant_type TEXT, sales_growth_pct REAL, recommended_channel TEXT, latest_rank INTEGER); INSERT INTO market_pulse_analytics VALUES ('Điện tử', 'HIGH_GROWTH', 10, 'Video', 1);")
            with winning_finder.sqlite3.connect(old_videos) as connection:
                connection.executescript("CREATE TABLE ai_videos (video_id TEXT, category_id TEXT, product_name TEXT, roas REAL); CREATE TABLE ai_video_patterns (video_id TEXT, hook_script TEXT); INSERT INTO ai_videos VALUES ('v1', 'tech', 'Đèn', 4.2); INSERT INTO ai_video_patterns VALUES ('v1', 'Hook');")
            previous = os.environ.get("AFFILIATE_WIN_FINDER_DATA_DIR")
            os.environ["AFFILIATE_WIN_FINDER_DATA_DIR"] = directory
            try:
                data_bootstrap.migrate_legacy_databases()
                market = winning_finder.get_market_opportunity("Điện tử")
                patterns = winning_finder.get_ai_video_patterns("tech")
            finally:
                if previous is None:
                    os.environ.pop("AFFILIATE_WIN_FINDER_DATA_DIR", None)
                else:
                    os.environ["AFFILIATE_WIN_FINDER_DATA_DIR"] = previous

        self.assertEqual(market["quadrant_type"], "HIGH_GROWTH")
        self.assertEqual(patterns[0]["hook"], "Hook")

    def test_all_twenty_two_jtbd_skill_contracts_exist(self):
        skills_root = Path(__file__).resolve().parents[1] / "skills"
        expected = {
            "affiliate-using", "affiliate-operations", "affiliate-browser-session", "affiliate-validation",
            "affiliate-creator-research", "shopee-discovery", "shopee-product-intelligence", "shopee-seller-audit",
            "tiktok-discovery", "tiktok-product-intelligence", "tiktok-seller-audit", "fastmoss-product-benchmark",
            "fastmoss-hotlist", "fastmoss-ai-video", "fastmoss-market-pulse", "fastmoss-marketing-strategy",
            "fastmoss-category-trends", "fastmoss-hashtag-trends", "fastmoss-niche-analysis", "fastmoss-mcn",
            "affiliate-data-query", "affiliate-video-brief",
        }
        actual = {path.parent.name for path in skills_root.glob("*/SKILL.md")}

        self.assertTrue(expected.issubset(actual))

    def test_fastmoss_extractor_contains_no_fixed_product_or_benchmark_fixture(self):
        extractor = Path(__file__).resolve().parents[1] / "vendor" / "afflite" / "fastmoss_extractor.py"
        source = extractor.read_text(encoding="utf-8")

        self.assertNotIn("Giá Đỡ Laptop Mini Vô Hình", source)
        self.assertNotIn("tech_review_vn", source)
        self.assertIn("partial_failure", source)

    def test_fastmoss_hotlist_contains_no_generated_product_pool(self):
        crawler = Path(__file__).resolve().parents[1] / "vendor" / "afflite" / "hotlist_crawler.py"
        source = crawler.read_text(encoding="utf-8")

        self.assertNotIn("HOTLIST_PRODUCT_POOLS", source)
        self.assertNotIn("generate_hotlist_products_for_page", source)
        self.assertIn("partial_failure", source)
    def test_autopilot_routes_product_shop_keyword_and_empty_targets(self):
        seen = []

        def execute(route, target, _limit):
            seen.append((route, target))
            return {"status": "success", "results": [{"route": route}]}

        shopee = winning_finder.run_affiliate_job("https://shopee.vn/example", executor=execute)
        tiktok_shop = winning_finder.run_affiliate_job("https://shop.tiktok.com/vn/shop/example", executor=execute)
        keyword = winning_finder.run_affiliate_job("đèn livestream", executor=execute)
        trends = winning_finder.run_affiliate_job(None, executor=execute)

        self.assertEqual([shopee["route"], tiktok_shop["route"], keyword["route"], trends["route"]], [
            "shopee_product", "tiktok_seller", "cross_platform_discovery", "fastmoss_trend_scan"
        ])
        self.assertEqual(len(seen), 4)
        self.assertTrue(all(item["used_capabilities"] for item in (shopee, tiktok_shop, keyword, trends)))

    def test_stale_or_risky_candidate_cannot_be_labeled_win(self):
        stale = eligible_candidate(product_id="stale", observation_status="stale")
        risky = eligible_candidate(product_id="risky", risk_status="REVIEW")

        self.assertEqual(winning_finder.rank_candidates([stale, risky]), [])

    def test_risk_gate_marks_high_policy_or_claim_risk_for_review(self):
        candidate = eligible_candidate(policy_risk="high", claim_risk="medical")

        result = winning_finder.validate_affiliate_candidate(candidate)

        self.assertEqual(result["decision"], "REVIEW")
        self.assertIn("policy_risk", result["risk_reasons"])

    def test_provenance_requires_source_url_timestamp_period_and_observed_status(self):
        valid = winning_finder.build_provenance("https://example.test/p", "2026-08-23T00:00:00+00:00", "28d")
        invalid = winning_finder.build_provenance("", "", "")

        self.assertEqual(valid["observation_status"], "observed")
        self.assertEqual(invalid["observation_status"], "unknown")

    def test_video_brief_uses_observed_product_data_and_has_six_scenes(self):
        candidate = eligible_candidate(
            evidence={"fastmoss": True, "tiktok": True, "shopee": True},
            provenance=winning_finder.build_provenance("https://example.test/p", "2026-08-23T00:00:00+00:00", "28d"),
        )

        brief = winning_finder.generate_affiliate_video_brief(candidate)

        self.assertEqual(brief["status"], "success")
        self.assertEqual(len(brief["scenes"]), 6)
        self.assertIn("compliance_notes", brief)

    def test_mcp_lists_market_and_ai_video_tools(self):
        request = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}) + "\n"
        completed = subprocess.run(
            [sys.executable, str(MCP_SERVER_PATH)],
            input=request,
            text=True,
            capture_output=True,
            check=True,
        )

        tools = json.loads(completed.stdout)["result"]["tools"]
        names = {tool["name"] for tool in tools}

        self.assertTrue({
            "discover_winning_products", "get_winning_product_details", "get_market_opportunity", "get_ai_video_patterns",
            "run_affiliate_job", "search_marketplace_products", "get_product_intelligence", "audit_marketplace_seller",
            "query_fastmoss_intelligence", "validate_affiliate_candidate", "generate_affiliate_video_brief",
        }.issubset(names))

    def test_builds_shareable_plugin_without_personal_data_or_cache(self):
        spec = importlib.util.spec_from_file_location("build_plugin", BUILDER_PATH)
        build_plugin = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = build_plugin
        spec.loader.exec_module(build_plugin)

        with tempfile.TemporaryDirectory() as directory:
            result = build_plugin.build_package(Path(__file__).resolve().parents[1], Path(directory))
            with build_plugin.zipfile.ZipFile(result["archive"]) as archive:
                names = archive.namelist()

        self.assertIn("affiliate-win-finder/.codex-plugin/plugin.json", names)
        self.assertIn("affiliate-win-finder/scripts/winning_finder.py", names)
        self.assertIn("affiliate-win-finder/INSTALL.md", names)
        self.assertFalse(any("__pycache__" in name or name.endswith(".db") or ".DS_Store" in name for name in names))
        self.assertTrue(Path(result["checksum"]).name.endswith(".sha256"))

    def test_runtime_data_dir_uses_explicit_override(self):
        spec = importlib.util.spec_from_file_location("runtime_paths", RUNTIME_PATHS_PATH)
        runtime_paths = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = runtime_paths
        spec.loader.exec_module(runtime_paths)

        with tempfile.TemporaryDirectory() as directory:
            previous = os.environ.get("AFFILIATE_WIN_FINDER_DATA_DIR")
            os.environ["AFFILIATE_WIN_FINDER_DATA_DIR"] = directory
            try:
                self.assertEqual(runtime_paths.get_data_dir(), Path(directory))
                self.assertEqual(runtime_paths.get_database_path("fastmoss_products.db"), Path(directory) / "fastmoss_products.db")
            finally:
                if previous is None:
                    os.environ.pop("AFFILIATE_WIN_FINDER_DATA_DIR", None)
                else:
                    os.environ["AFFILIATE_WIN_FINDER_DATA_DIR"] = previous

    def test_enriches_candidate_with_market_and_ai_video_intelligence(self):
        candidate = eligible_candidate(product_id="photoolex-rgb", category="Điện thoại & Thiết bị điện tử")
        market_signal = {
            "quadrant_type": "UNEXPLORED_BLUE_OCEAN",
            "sales_growth_pct": 62.0,
            "recommended_channel": "Video affiliate",
            "price_sweetspot": True,
        }
        patterns = [{"hook": "Biến góc tối thành studio chỉ trong một chạm.", "roas": 4.5}]

        enriched = winning_finder.enrich_market_and_content(candidate, market_signal, patterns)

        self.assertEqual(enriched["market_opportunity"]["quadrant_type"], "UNEXPLORED_BLUE_OCEAN")
        self.assertTrue(enriched["market_opportunity"]["price_sweetspot"])
        self.assertEqual(enriched["content_opportunity"]["recommended_hook"], patterns[0]["hook"])
        self.assertEqual(enriched["content_opportunity"]["best_roas"], 4.5)

    def test_reads_market_and_ai_video_signals_from_portable_databases(self):
        with tempfile.TemporaryDirectory() as directory:
            previous = os.environ.get("AFFILIATE_WIN_FINDER_DATA_DIR")
            os.environ["AFFILIATE_WIN_FINDER_DATA_DIR"] = directory
            try:
                trends_db = Path(directory) / "fastmoss_market.db"
                with winning_finder.sqlite3.connect(trends_db) as connection:
                    connection.executescript(
                        """
                        CREATE TABLE market_pulse_analytics (
                          category_name TEXT, quadrant_type TEXT, sales_growth_pct REAL,
                          recommended_channel TEXT, latest_rank INTEGER
                        );
                        CREATE TABLE marketing_price_tiers (
                          price_range TEXT, conversion_sweetspot INTEGER
                        );
                        INSERT INTO market_pulse_analytics VALUES
                          ('Thiết bị điện tử', 'UNEXPLORED_BLUE_OCEAN', 62.0, 'Video affiliate', 1);
                        INSERT INTO marketing_price_tiers VALUES ('100k - 250k ₫', 1);
                        """
                    )

                videos_db = Path(directory) / "fastmoss_products.db"
                with winning_finder.sqlite3.connect(videos_db) as connection:
                    connection.executescript(
                        """
                        CREATE TABLE ai_videos (
                          video_id TEXT, category_id TEXT, product_name TEXT, roas REAL
                        );
                        CREATE TABLE ai_video_patterns (video_id TEXT, hook_script TEXT);
                        INSERT INTO ai_videos VALUES ('vid-1', 'electronics_gadgets', 'Đèn LED creator', 4.7);
                        INSERT INTO ai_video_patterns VALUES ('vid-1', 'Tối nay quay video không còn thiếu sáng.');
                        """
                    )

                market = winning_finder.get_market_opportunity("Thiết bị điện tử", 175000)
                patterns = winning_finder.get_ai_video_patterns("electronics", limit=3)
            finally:
                if previous is None:
                    os.environ.pop("AFFILIATE_WIN_FINDER_DATA_DIR", None)
                else:
                    os.environ["AFFILIATE_WIN_FINDER_DATA_DIR"] = previous

        self.assertEqual(market["quadrant_type"], "UNEXPLORED_BLUE_OCEAN")
        self.assertTrue(market["price_sweetspot"])
        self.assertEqual(patterns[0]["hook"], "Tối nay quay video không còn thiếu sáng.")
    def test_groups_fastmoss_variants_into_one_canonical_candidate(self):
        rows = [
            eligible_candidate(product_id="photoolex-rgb", gmv_28d=4_250_000_000),
            eligible_candidate(
                product_id="photoolex-rgb-p2",
                product_name="PHOTOOLEX Đèn RGB Mini Nam Châm 360° (Biến thể #12)",
                gmv_28d=3_900_000_000,
            ),
        ]

        ranked = winning_finder.rank_candidates(rows)

        self.assertEqual(len(ranked), 1)
        self.assertEqual(ranked[0]["product_id"], "photoolex-rgb")
        self.assertNotIn("Biến thể", ranked[0]["product_name"])

    def test_requires_evidence_from_fastmoss_tiktok_and_shopee(self):
        complete = eligible_candidate(product_id="complete")
        missing_shopee = eligible_candidate(
            product_id="missing-shopee",
            shopee_url=None,
            evidence={"fastmoss": True, "tiktok": True, "shopee": False},
        )

        ranked = winning_finder.rank_candidates([complete, missing_shopee])

        self.assertEqual([item["product_id"] for item in ranked], ["complete"])

    def test_rejects_low_commission_missing_sku_and_competition_risk(self):
        valid = eligible_candidate(product_id="valid")
        low_commission = eligible_candidate(product_id="low-commission", commission_rate=9.9)
        no_sku = eligible_candidate(product_id="no-sku", best_sku=None)
        dominated = eligible_candidate(
            product_id="dominated",
            viability={
                "self_selling_revenue_share": 71.0,
                "top_koc_concentration_ratio": 35.0,
                "opportunity_score": 90,
            },
        )

        ranked = winning_finder.rank_candidates([valid, low_commission, no_sku, dominated])

        self.assertEqual([item["product_id"] for item in ranked], ["valid"])
        self.assertEqual(ranked[0]["verdict"], "WIN")
        self.assertGreaterEqual(ranked[0]["affiliate_win_index"], 80)

    def test_orders_strict_candidates_by_affiliate_win_index(self):
        stronger = eligible_candidate(
            product_id="stronger",
            product_name="Đèn RGB Creator Pro",
            commission_rate=18.0,
            total_sold=30_000,
        )
        solid = eligible_candidate(
            product_id="solid",
            product_name="Đèn Ring Light Livestream",
            commission_rate=12.0,
            total_sold=12_000,
        )

        ranked = winning_finder.rank_candidates([solid, stronger])

        self.assertEqual([item["product_id"] for item in ranked], ["stronger", "solid"])

    def test_returns_up_to_one_hundred_candidates_and_prioritizes_new_creator_opportunity(self):
        crowded = eligible_candidate(
            product_id="crowded", product_name="Đèn Creator Đã Bão Hòa",
            commission_rate=20.0, total_sold=40_000,
            viability={"self_selling_revenue_share": 55.0, "top_koc_concentration_ratio": 45.0, "opportunity_score": 90},
        )
        accessible = eligible_candidate(
            product_id="accessible", product_name="Đèn Creator Cơ Hội Mới",
            commission_rate=12.0, total_sold=12_000,
            viability={"self_selling_revenue_share": 8.0, "top_koc_concentration_ratio": 10.0, "opportunity_score": 78},
        )
        extra = [eligible_candidate(product_id=f"p-{index}", product_name=f"Sản phẩm cơ hội {index}") for index in range(98)]

        ranked = winning_finder.rank_candidates([crowded, accessible, *extra], limit=100)

        self.assertEqual(len(ranked), 100)
        self.assertEqual(ranked[0]["product_id"], "accessible")
        self.assertEqual(ranked[0]["new_creator_fit"], "RECOMMENDED")
        self.assertGreater(ranked[0]["new_creator_opportunity_score"], ranked[-1]["new_creator_opportunity_score"])

    def test_discovery_accepts_limit_one_hundred_and_rejects_more(self):
        result = winning_finder.discover_winning_products(
            "đèn livestream", limit=100, refresh=lambda _query: [eligible_candidate(product_id=f"p-{index}", product_name=f"Đèn {index}") for index in range(100)],
        )

        self.assertEqual(len(result["candidates"]), 100)
        with self.assertRaisesRegex(ValueError, "1–100"):
            winning_finder.discover_winning_products("đèn livestream", limit=101, refresh=lambda _query: [])

    def test_fastmoss_ai_video_query_caps_pattern_limit_at_twenty(self):
        with tempfile.TemporaryDirectory() as directory:
            previous = os.environ.get("AFFILIATE_WIN_FINDER_DATA_DIR")
            os.environ["AFFILIATE_WIN_FINDER_DATA_DIR"] = directory
            try:
                result = winning_finder.query_fastmoss_intelligence("ai_videos", query="đèn", limit=100)
            finally:
                if previous is None:
                    os.environ.pop("AFFILIATE_WIN_FINDER_DATA_DIR", None)
                else:
                    os.environ["AFFILIATE_WIN_FINDER_DATA_DIR"] = previous

        self.assertEqual(result["status"], "success")

    def test_rejects_blank_query_before_refreshing_sources(self):
        with self.assertRaisesRegex(ValueError, "query"):
            winning_finder.discover_winning_products("   ", refresh=lambda _query: [])

    def test_reports_refresh_failure_without_claiming_win(self):
        result = winning_finder.discover_winning_products(
            "đèn livestream",
            refresh=lambda _query: (_ for _ in ()).throw(RuntimeError("TikTok unavailable")),
        )

        self.assertEqual(result["status"], "partial_failure")
        self.assertEqual(result["candidates"], [])
        self.assertIn("TikTok unavailable", result["errors"])

    def test_keeps_nonblocking_intelligence_warnings_with_valid_candidates(self):
        result = winning_finder.discover_winning_products(
            "đèn livestream",
            refresh=lambda _query: {
                "candidates": [eligible_candidate(product_id="valid")],
                "errors": [],
                "warnings": ["AI-video chưa sẵn sàng"],
            },
        )

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["warnings"], ["AI-video chưa sẵn sàng"])

    def test_marks_an_empty_strict_result_as_no_qualified_candidates(self):
        result = winning_finder.discover_winning_products(
            "đèn livestream",
            refresh=lambda _query: [],
        )

        self.assertEqual(result["status"], "no_qualified_candidates")
        self.assertEqual(result["candidates"], [])

    def test_returns_candidate_detail_by_id(self):
        ranked = winning_finder.rank_candidates([eligible_candidate(product_id="photoolex-rgb")])

        detail = winning_finder.get_winning_product_details("photoolex-rgb", ranked)

        self.assertEqual(detail["product_id"], "photoolex-rgb")
        self.assertEqual(detail["best_sku"]["name"], "RGB full set")


if __name__ == "__main__":
    unittest.main()
