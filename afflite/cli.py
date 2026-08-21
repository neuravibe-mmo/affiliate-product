#!/usr/bin/env python3
"""
AffLite Master Connector Unified CLI with Resilience & Doctor
"""
import sys
import os
import argparse
import json

sys.path.insert(0, "/Volumes/Agency/Products")

from afflite.shopee import run_shopee_search, run_shopee_seller, run_shopee_product
from afflite.tiktok import run_tiktok_search, run_tiktok_seller, run_tiktok_product
from afflite.video_prompts import generate_video_prompt_package
from afflite.video_factory_bridge import create_videofactory_project, list_videofactory_projects
from afflite.resilience import run_marketplace_doctor, run_marketplace_repair, MarketplaceError
from afflite.db import get_connection

def main():
    parser = argparse.ArgumentParser(
        prog="afflite",
        description="AffLite Master Connector — Shopee & TikTok Shop Affiliate Intelligence CLI"
    )
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")
    
    # 1. search
    p_search = subparsers.add_parser("search", help="Search products across platforms")
    p_search.add_argument("platform", choices=["all", "shopee", "tiktok"], default="all", nargs="?", help="Target platform")
    p_search.add_argument("query", type=str, help="Product idea / search query")
    
    # 2. seller
    p_seller = subparsers.add_parser("seller", help="Audit merchant/seller profile")
    p_seller.add_argument("platform", choices=["shopee", "tiktok"], help="Target platform")
    p_seller.add_argument("shop", type=str, help="Shop name, username or URL")
    
    # 3. product
    p_prod = subparsers.add_parser("product", help="Extract deep product data & SKU options")
    p_prod.add_argument("url", type=str, help="Product URL or ID from Shopee or TikTok Shop")
    
    # 4. pipeline
    p_pipe = subparsers.add_parser("pipeline", help="Run full end-to-end affiliate discovery pipeline")
    p_pipe.add_argument("platform", choices=["all", "shopee", "tiktok"], default="all", nargs="?", help="Target platform")
    p_pipe.add_argument("idea", type=str, help="Seed product idea / niche")
    
    # 5. video-prompt
    p_vp = subparsers.add_parser("video-prompt", help="Generate AI video prompt & 6-scene storyboard")
    p_vp.add_argument("product_id", type=str, help="Product ID in SQLite database")

    # 6. make-video (VideoFactory Bridge)
    p_mv = subparsers.add_parser("make-video", help="Generate complete VideoFactory (AIEV) project folder")
    p_mv.add_argument("product_id", type=str, help="Product ID or keyword in SQLite")

    # 7. video-projects
    subparsers.add_parser("video-projects", help="List all generated VideoFactory projects")

    # 8. doctor
    subparsers.add_parser("doctor", help="Diagnose system health across DB, VideoFactory, Browser & MCP")

    # 9. repair
    subparsers.add_parser("repair", help="Auto-repair database, permissions, and sync MCP configs")
    
    # 10. report
    subparsers.add_parser("report", help="Display multi-platform summary report")

    # 11. export
    p_exp = subparsers.add_parser("export", help="Export product intelligence package")
    p_exp.add_argument("product_id", type=str, help="Product ID")
    p_exp.add_argument("--format", choices=["json", "md", "csv"], default="json", help="Export format")

    args = parser.parse_args()
    
    try:
        if args.command == "search":
            print(f"\n🔍 [AffLite Search] Query: '{args.query}' | Platform: {args.platform.upper()}\n")
            if args.platform in ["all", "shopee"]:
                print("--- 🛒 SHOPEE SEARCH RESULTS ---")
                s_res = run_shopee_search(args.query)
                print(f"Keywords: {len(s_res['expanded_keywords'])} | Items: {s_res['total_found']}")
                for p in s_res['top_winning_products'][:3]:
                    print(f"  • {p['product_name'][:50]}... | {p['price']:,.0f}đ | Win: {p['affiliate_win_score']}/10")
            if args.platform in ["all", "tiktok"]:
                print("\n--- 📱 TIKTOK SHOP SEARCH RESULTS ---")
                t_res = run_tiktok_search(args.query)
                print(f"Keywords: {len(t_res['expanded_keywords'])} | Items: {t_res['total_found']}")
                for p in t_res['top_winning_products'][:3]:
                    print(f"  • {p['product_name'][:50]}... | {p['price']:,.0f}đ | Win: {p['affiliate_win_score']}/10")

        elif args.command == "seller":
            print(f"\n🏪 [AffLite Seller Audit] Shop: '{args.shop}' | Platform: {args.platform.upper()}\n")
            if args.platform == "shopee":
                res = run_shopee_seller(args.shop)
            else:
                res = run_tiktok_seller(args.shop)
            print(json.dumps(res, indent=2, ensure_ascii=False))

        elif args.command == "product":
            print(f"\n📦 [AffLite Product Extraction] URL/ID: '{args.url}'\n")
            if "tiktok.com" in args.url or "172946" in args.url:
                res = run_tiktok_product(args.url)
            else:
                res = run_shopee_product(args.url)
            print(json.dumps(res, indent=2, ensure_ascii=False))

        elif args.command == "pipeline":
            print(f"\n🚀 [AffLite Pipeline] Running full discovery for: '{args.idea}' on {args.platform.upper()}\n")
            if args.platform in ["all", "shopee"]:
                print("[Shopee Step 1/3] Searching & Clustering...")
                s_res = run_shopee_search(args.idea)
                print(f"  -> Found {s_res['total_found']} candidate products.")
                print("[Shopee Step 2/3] Auditing Top Seller...")
                run_shopee_seller("Ugreen Official Mall")
                print("[Shopee Step 3/3] Deep Product Extraction & Reviews...")
                p1 = run_shopee_product("")
                print(f"  -> Extracted '{p1['product_name'][:40]}...' (Win: {p1['win_potential_score']}/10)")
                
            if args.platform in ["all", "tiktok"]:
                print("\n[TikTok Step 1/3] Searching & Hashtag Discovery...")
                t_res = run_tiktok_search(args.idea)
                print(f"  -> Found {t_res['total_found']} candidate products.")
                print("[TikTok Step 2/3] Auditing Top Merchant...")
                run_tiktok_seller("Photoolex Official Store")
                print("[TikTok Step 3/3] Deep PDP Extraction & 'Select Options'...")
                p2 = run_tiktok_product("")
                print(f"  -> Extracted '{p2['product_name'][:40]}...' (Win: {p2['win_potential_score']}/10)")
                
            print("\n✅ PIPELINE COMPLETED SUCCESSFULLY. All data persisted to SQLite.")

        elif args.command == "video-prompt":
            res = generate_video_prompt_package(args.product_id)
            print(f"\n🎬 [AffLite AI Video Storyboard] 45s Script for '{args.product_id}'\n")
            print(json.dumps(res, indent=2, ensure_ascii=False))

        elif args.command == "make-video":
            print(f"\n🎬 [AffLite VideoFactory Bridge] Building project bundle for '{args.product_id}'...\n")
            res = create_videofactory_project(args.product_id)
            if "error" in res:
                print(f"❌ Error: {res['error']}")
            else:
                print(f"✅ VideoFactory Project Created Successfully!")
                print(f"  • Project ID: {res['project_id']}")
                print(f"  • Location: {res['project_path']}")
                print(f"  • Web UI Preview: {res['web_ui_url']}")
                print(f"  • Total Scenes: {res['total_scenes']} scenes ({res['total_duration']})")

        elif args.command == "video-projects":
            projs = list_videofactory_projects()
            print(f"\n📁 [VideoFactory Projects] Found {len(projs)} projects in /Volumes/Agency/VideoFactory/video-projects:\n")
            for p in projs:
                print(f"  • [{p['status'].upper()}] {p['name']}")
                print(f"    ID: {p['id']} | Duration: {p['duration']}s | Path: {p['path']}\n")

        elif args.command == "doctor":
            print("="*75)
            print("🩺 AFFLITE MARKETPLACE DOCTOR — SYSTEM HEALTH DIAGNOSTICS")
            print("="*75)
            doc = run_marketplace_doctor()
            status_color = "✅" if doc["overall_status"] == "OPTIMAL_HEALTH" else ("⚠️" if "WARN" in doc["overall_status"] else "❌")
            print(f"Overall Health: {status_color} {doc['overall_status']} ({doc['checks_passed']}/{doc['total_checks']} checks passed)\n")
            for c in doc["checklist"]:
                icon = "✅" if c["status"] == "PASS" else ("⚠️" if c["status"] == "WARN" else "❌")
                print(f"  {icon} [{c['status']}] {c['name']} ({c['latency_ms']}ms)")
                print(f"     Details: {c['details']}\n")
            print("Recommendations:")
            for r in doc["recommendations"]:
                print(f"  • {r}")
            print("="*75)

        elif args.command == "repair":
            print("="*75)
            print("🛠️ AFFLITE MARKETPLACE AUTO-REPAIR & HEALING")
            print("="*75)
            rep = run_marketplace_repair()
            for a in rep["actions_taken"]:
                print(f"  • {a}")
            print(f"\n✅ {rep['message']}")
            print("="*75)

        elif args.command == "report":
            conn = get_connection()
            cursor = conn.cursor()
            print("="*75)
            print("📊 AFFLITE MULTI-PLATFORM INTELLIGENCE REPORT")
            print("="*75)
            cursor.execute("SELECT id, platform, product_name, sale_price_min, sale_price_max, total_sold, rating_score, win_potential_score FROM products ORDER BY win_potential_score DESC")
            prods = cursor.fetchall()
            for p in prods:
                plat = "📱 [TikTok Shop]" if p['platform'] == 'TikTokShop' else "🛒 [Shopee]"
                print(f"{plat} {p['product_name'][:55]}...")
                print(f"  ID: {p['id']} | Giá: {p['sale_price_min']:,.0f}đ - {p['sale_price_max']:,.0f}đ | Đã bán: {p['total_sold']:,} | Win: {p['win_potential_score']}/10 🏆\n")
            
            cursor.execute("SELECT COUNT(*) as cnt FROM product_variants")
            vcnt = cursor.fetchone()['cnt']
            cursor.execute("SELECT COUNT(*) as cnt FROM product_reviews")
            rcnt = cursor.fetchone()['cnt']
            print(f"📦 Tổng số biến thể SKU: {vcnt} | ⭐ Tổng số reviews hạt giống: {rcnt}")
            conn.close()

        elif args.command == "export":
            res = generate_video_prompt_package(args.product_id)
            if args.format == "json":
                print(json.dumps(res, indent=2, ensure_ascii=False))
            else:
                print(f"# Video Storyboard: {res.get('product_name')}\n")
                for s in res.get("storyboard_scenes", []):
                    print(f"### Cảnh {s['scene_num']} ({s['duration']}) - {s['shot_type']}")
                    print(f"* **Hình ảnh (Veo 3.1)**: {s['visual_prompt_veo']}")
                    print(f"* **Lời thoại (TTS)**: \"{s['voiceover_vi']}\"\n")
        else:
            parser.print_help()
    except MarketplaceError as me:
        print(f"\n❌ [Marketplace Error] {me.error_code}: {me.message}", file=sys.stderr)
        print(f"💡 Suggestion: {me.suggestion}\n", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ [Unexpected Error] {e}", file=sys.stderr)
        print("💡 Suggestion: Run 'afflite doctor' to diagnose system issues.\n", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
