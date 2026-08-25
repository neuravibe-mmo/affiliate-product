#!/usr/bin/env python3
"""
Unit and Integration Tests for Creator Video Intelligence Suite
"""
import os
import unittest
import tempfile
import sqlite3

from afflite.creator_intelligence.db import (
    init_creator_intel_db,
    save_creator,
    save_video,
    save_keyframe,
    save_hook_intelligence,
    save_spatial_setup,
    save_editing_blueprint,
    save_niche_benchmark,
    get_all_creators,
    get_top_videos_by_creator,
    get_video_full_intelligence
)
from afflite.creator_intelligence.frame_extractor import (
    get_video_duration,
    extract_video_keyframes,
    generate_storyboard_contact_sheet
)
from afflite.creator_intelligence.agy_analyzer import (
    analyze_video_frames_with_agy,
    generate_niche_spatial_heuristics
)
from afflite.creator_intelligence.dossier_exporter import (
    export_all_dossiers_and_playbooks
)
from afflite.creator_intelligence.autoresearch_bridge import (
    evaluate_candidate_storyboard,
    run_autoresearch_evolution_cycle
)


class TestCreatorIntelligenceSuite(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_creator_intel.db")
        init_creator_intel_db(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_database_crud(self):
        # 1. Save Creator
        c_data = {
            "creator_id": "test_cr_01",
            "handle": "test_tech_creator",
            "nickname": "Tech Guy",
            "gender_persona": "male",
            "niche_category": "Tech",
            "followers_count": 500000,
            "estimated_monthly_gmv": 300000000.0,
            "video_style_tags": ["tech", "fast_paced"]
        }
        save_creator(c_data, self.db_path)

        creators = get_all_creators(db_path=self.db_path)
        self.assertEqual(len(creators), 1)
        self.assertEqual(creators[0]["handle"], "test_tech_creator")

        # 2. Save Video
        v_data = {
            "video_id": "v_test_01",
            "creator_id": "test_cr_01",
            "title": "Test Củ Sạc GaN 65W",
            "duration_seconds": 42.0,
            "view_count": 100000,
            "like_count": 8000,
            "estimated_sales_gmv": 25000000.0,
            "linked_product_name": "Củ Sạc GaN",
            "linked_product_price": 350000.0
        }
        save_video(v_data, self.db_path)

        videos = get_top_videos_by_creator("test_cr_01", db_path=self.db_path)
        self.assertEqual(len(videos), 1)
        self.assertEqual(videos[0]["title"], "Test Củ Sạc GaN 65W")

        # 3. Save Hook & Spatial Intel
        analyze_video_frames_with_agy("v_test_01", [], "Test Củ Sạc GaN 65W", "Tech", self.db_path)
        full_intel = get_video_full_intelligence("v_test_01", self.db_path)
        self.assertIsNotNone(full_intel)
        self.assertIsNotNone(full_intel.get("hook_intel"))
        self.assertIsNotNone(full_intel.get("spatial_setup"))
        self.assertIsNotNone(full_intel.get("editing_blueprint"))

    def test_spatial_heuristics(self):
        heur_work = generate_niche_spatial_heuristics("Workspace", "Setup góc làm việc")
        self.assertIn("Dark-Wood", heur_work["environment_type"])
        self.assertIn("Over-The-Shoulder", heur_work["camera_framing"])

        heur_clean = generate_niche_spatial_heuristics("Cleaning", "Vệ sinh bàn phím ASMR")
        self.assertEqual(heur_clean["hook_archetype"], "ASMR-Trigger")

    def test_dossier_export(self):
        export_res = export_all_dossiers_and_playbooks(
            kb_dir=os.path.join(self.temp_dir.name, "knowledge_base"),
            db_path=self.db_path
        )
        self.assertGreaterEqual(len(export_res["playbooks"]), 5)
        self.assertEqual(len(export_res["dossiers"]), 5)
        self.assertTrue(os.path.exists(export_res["master_index"]))
        for p in export_res["playbooks"]:
            self.assertTrue(os.path.exists(p))

    def test_autoresearch_bridge(self):
        res = run_autoresearch_evolution_cycle(
            product_name="Đèn Màn Hình Screenbar",
            niche="Workspace",
            iterations=2,
            db_path=self.db_path
        )
        self.assertGreaterEqual(res["best_win_index_score"], 80.0)
        self.assertEqual(len(res["evolution_history"]), 3)

    def test_stt_transcription(self):
        from afflite.creator_intelligence.stt_transcriber import reverse_engineer_stt_dialogue
        stt = reverse_engineer_stt_dialogue(
            video_title="Tai nghe chống ồn ANC Baseus",
            niche="Tech",
            creator_handle="khang_tech_tips",
            product_name="Tai nghe Baseus ANC"
        )
        self.assertEqual(len(stt["scenes_breakdown"]), 6)
        self.assertIn("MacBook", stt["full_transcript_vi"])
        self.assertGreater(stt["speaking_wpm"], 100)

    def test_script_styles_generator(self):
        from afflite.creator_intelligence.script_styles import generate_cro_script_by_style, SCRIPT_STYLE_REGISTRY
        for style_id in SCRIPT_STYLE_REGISTRY.keys():
            script = generate_cro_script_by_style(
                product_name="Sản phẩm thử nghiệm",
                price_vnd=350000.0,
                style_id=style_id
            )
            self.assertEqual(len(script["scenes"]), 6)
            self.assertIn("350,000đ", script["scenes"][4]["voiceover_vi"])
            self.assertIn("giỏ hàng", script["scenes"][5]["voiceover_vi"].lower())

    def test_continuous_autoresearch_evolution(self):
        from afflite.creator_intelligence.autoresearch_engine import run_continuous_autoresearch_evolution
        res = run_continuous_autoresearch_evolution(
            niche="Workspace",
            epochs=3,
            target_product="Bàn Phím Cơ Custom Nhôm CNC",
            db_path=self.db_path
        )
        self.assertGreaterEqual(res["final_best_win_index"], 90.0)
        self.assertEqual(res["total_epochs_run"], 3)
    def test_html_dashboard_generation(self):
        from afflite.creator_intelligence.dashboard_generator import generate_intelligence_html_dashboard
        out_html = os.path.join(self.temp_dir.name, "dashboard.html")
        res_path = generate_intelligence_html_dashboard(out_html, db_path=self.db_path)
        self.assertTrue(os.path.exists(res_path))
        with open(res_path, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("CREATOR VIDEO INTELLIGENCE & AUTORESEARCH", content)
        self.assertIn("oracleRadarChart", content)

    def test_real_video_ingestion(self):
        from afflite.creator_intelligence.tiktok_browser_downloader import ingest_local_video_file
        test_mp4 = "data/raw_videos/test_real_sample.mp4"
        if os.path.exists(test_mp4):
            res = ingest_local_video_file(
                video_path=test_mp4,
                creator_handle="test_real_creator",
                niche="Workspace",
                product_name="Test Product",
                db_path=self.db_path
            )
            self.assertEqual(res["status"], "INGESTED_SUCCESSFULLY")
            self.assertEqual(res["keyframes_extracted"], 6)
            self.assertEqual(res["source_type"], "REAL_CRAWLED")

    def test_crawler_experiments_runner(self):
        from afflite.creator_intelligence.crawl_experiment_runner import run_crawler_benchmark_experiments
        res = run_crawler_benchmark_experiments()
        self.assertEqual(res["status"], "EXPERIMENT_BENCHMARK_COMPLETED")
        self.assertTrue(os.path.exists(res["benchmark_report"]))
        self.assertIn("direction_1_chrome_human", res["results"]["benchmark_summary"])
        self.assertIn("direction_2_headless_tls_swarm", res["results"]["benchmark_summary"])

    def test_affiliate_creator_classification_and_purge(self):
        from afflite.creator_intelligence.affiliate_creator_filter import classify_creator, CreatorType, is_pure_affiliate_koc
        # Test KOC
        c_type, score, _ = classify_creator("gear_vn_setup", "Minh Setup Góc Làm Việc", "Minimal Desk Setup | Review đồ công nghệ")
        self.assertEqual(c_type, CreatorType.AFFILIATE_KOC)
        self.assertTrue(is_pure_affiliate_koc("gear_vn_setup", "Minh Setup", "KOC Reviewer"))

        # Test Brand Seller (should be rejected)
        c_type_seller, _, _ = classify_creator("xiaomi_flagship_store", "Xiaomi Vietnam Official", "Gian hàng chính hãng Xiaomi | Tổng kho phân phối")
        self.assertEqual(c_type_seller, CreatorType.BRAND_SELLER)
        self.assertFalse(is_pure_affiliate_koc("xiaomi_flagship_store", "Xiaomi Official", "Tổng kho sỉ"))

    def test_commerce_yellow_cart_filter(self):
        from afflite.creator_intelligence.commerce_video_filter import evaluate_commerce_video, audit_and_enforce_commerce_cart_db
        # Test Commerce Video with yellow cart
        is_comm, score, _ = evaluate_commerce_video(
            title="Review Bàn phím cơ nhôm CNC Rainy75 cực ngon",
            linked_product_name="Bàn phím cơ Rainy75",
            linked_product_price=1990000.0,
            has_cart_anchor=True
        )
        self.assertTrue(is_comm)
        self.assertGreaterEqual(score, 70.0)

        # Test non-commerce entertainment video (should be rejected)
        is_ent, score_ent, _ = evaluate_commerce_video(
            title="Video nhảy trend hài hước cùng bạn bè",
            linked_product_name="",
            linked_product_price=0.0,
            has_cart_anchor=False
        )
        self.assertFalse(is_ent)

    def test_rag_corpus_and_engine(self):
        from afflite.creator_intelligence.rag_corpus_builder import build_full_rag_corpus
        from afflite.creator_intelligence.rag_engine import CreatorIntelligenceRAGEngine
        temp_rag = os.path.join(self.temp_dir.name, "rag_corpus")
        res = build_full_rag_corpus(output_dir=temp_rag)
        self.assertEqual(res["status"], "RAG_CORPUS_BUILT")
        self.assertEqual(res["total_modules"], 4)

        engine = CreatorIntelligenceRAGEngine(rag_dir=temp_rag)
        s_res = engine.query("bánh tráng")
        self.assertGreaterEqual(s_res["total_matched_hooks"], 1)
        self.assertGreaterEqual(s_res["total_matched_objections"], 1)

    def test_autoresearch_v2_continuous_learning(self):
        from afflite.creator_intelligence.autoresearch_v2 import AutoResearchEvolutionEngine
        engine = AutoResearchEvolutionEngine(kb_dir=os.path.join(self.temp_dir.name, "kb"))
        res = engine.run_epoch(1)
        self.assertEqual(res["status"], "EPOCH_COMPLETED")
        self.assertGreaterEqual(res["total_winning_heuristics"], 3)
        self.assertGreaterEqual(res["total_anti_patterns"], 2)


if __name__ == "__main__":
    unittest.main()
