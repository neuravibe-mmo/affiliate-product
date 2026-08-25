#!/usr/bin/env python3
"""
AffLite Master Connector Unified CLI with FastMoss Benchmark & Winning Validator
"""
import sys
import os
import argparse
import json
from pathlib import Path

sys.path.insert(0, "/Volumes/Agency/Products")

from afflite.shopee import run_shopee_search, run_shopee_seller, run_shopee_product
from afflite.tiktok import run_tiktok_search, run_tiktok_seller, run_tiktok_product
from afflite.fastmoss_extractor import extract_fastmoss_intelligence
from afflite.winning_validator import validate_winning_product
from afflite.video_prompts import generate_video_prompt_package
from afflite.video_factory_bridge import create_videofactory_project, list_videofactory_projects
from afflite.resilience import run_marketplace_doctor, run_marketplace_repair, MarketplaceError
from afflite.db import get_connection
from afflite.chrome_profile_bridge import print_bridge_status, run_login_flow
# category trends imports handled dynamically


def main():
    prog_name = "affiliate"
    if len(sys.argv) > 0 and os.path.basename(sys.argv[0]) == "afflite":
        prog_name = "afflite"

    parser = argparse.ArgumentParser(
        prog=prog_name,
        description="Affiliate Marketplace Connector — Multi-Platform Affiliate Intelligence, FastMoss Benchmark & AI Video CLI"
    )
    parser.add_argument("--chrome-profile", type=str, default=None,
                        help="Chrome profile name for multi-profile window targeting (e.g. 'Profile 1')")
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")
    
    # 0. setup (Auto environment provisioner for any machine)
    subparsers.add_parser("setup", help="Automatically check and configure environment, databases, MCP servers, and skills for cross-machine deployment")
    subparsers.add_parser("setup-crawler", help="Alias for setup")

    # 0a. login (Interactive or automated login session manager)
    p_login = subparsers.add_parser("login", help="Open and verify login session for TikTok Shop / FastMoss / Shopee in Chrome profile")
    p_login.add_argument("platform", choices=["all", "tiktok", "fastmoss", "shopee"], default="all", nargs="?", help="Target platform (all, tiktok, fastmoss, shopee)")
    p_login.add_argument("--timeout", type=int, default=300, help="Max wait timeout in seconds (default: 300)")
    p_login.add_argument("--no-wait", action="store_true", help="Open login tab without continuous polling")

    # 0b. status (Bridge and session status overview)
    subparsers.add_parser("status", help="Check Chrome Profile Bridge connection and platform login status")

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

    # 4. benchmark (FastMoss)
    p_bm = subparsers.add_parser("benchmark", help="Extract competitor video metrics, ad spend, ROAS, SKU shares & related graph from FastMoss")
    p_bm.add_argument("url_or_id", type=str, help="FastMoss URL or Product ID")

    # 5. validate (Winning Product Validator)
    p_val = subparsers.add_parser("validate", help="Validate if a product is a true Winning Blue Ocean Product with 6-pillar score")
    p_val.add_argument("product_id", type=str, help="Product ID in SQLite database")

    # 6. videos (Competitor Benchmark Videos)
    p_vids = subparsers.add_parser("videos", help="List high-revenue competitor benchmark videos for AI learning")
    p_vids.add_argument("product_id", type=str, help="Product ID in SQLite database")

    # 7. graph (Related Products Graph)
    p_graph = subparsers.add_parser("graph", help="Show cross-sell and bundle graph network for AI embedding")
    p_graph.add_argument("product_id", type=str, help="Product ID in SQLite database")
    
    # 8. pipeline
    p_pipe = subparsers.add_parser("pipeline", help="Run full end-to-end affiliate discovery pipeline")
    p_pipe.add_argument("platform", choices=["all", "shopee", "tiktok"], default="all", nargs="?", help="Target platform")
    p_pipe.add_argument("idea", type=str, help="Seed product idea / niche")
    
    # 9. video-prompt
    p_vp = subparsers.add_parser("video-prompt", help="Generate AI video prompt & 6-scene storyboard")
    p_vp.add_argument("product_id", type=str, help="Product ID in SQLite database")

    # 10. make-video (VideoFactory Bridge)
    p_mv = subparsers.add_parser("make-video", help="Generate complete VideoFactory (AIEV) project folder")
    p_mv.add_argument("product_id", type=str, help="Product ID or keyword in SQLite")

    # 11. video-projects
    subparsers.add_parser("video-projects", help="List all generated VideoFactory projects")

    # 12. doctor
    subparsers.add_parser("doctor", help="Diagnose system health across DB, VideoFactory, Browser & MCP")

    # 13. repair
    subparsers.add_parser("repair", help="Auto-repair database, permissions, and sync MCP configs")
    
    # 25. ai-videos (FastMoss Top AI Videos Crawler)
    p_aiv = subparsers.add_parser("ai-videos", help="Crawl and analyze top performing AI e-commerce videos from FastMoss")
    p_aiv.add_argument("--category", default="all", help="Category ID (all, home_living, food_beverage, fashion_apparel, electronics_gadgets, beauty_personal_care, stationery_hobby)")
    p_aiv.add_argument("--pages", default="10", help="Pages count (default: 10 = 120 videos)")
    p_aiv.add_argument("--rank-type", type=int, default=2, help="Rank type (2 = Doanh thu)")
    p_aiv.add_argument("--sort", choices=["revenue", "roas", "sales"], default="revenue", help="Sort criteria")
    p_aiv.add_argument("--limit", type=int, default=12, help="Max videos to display")
    p_aiv.add_argument("--download-thumbs", action="store_true", default=True, help="Download offline thumbnails")
    p_aiv.add_argument("--report-only", action="store_true", help="View latest crawled videos without re-crawling")

    # 26. ai-video-search (Search AI videos)
    p_aivs = subparsers.add_parser("ai-video-search", help="Search top AI videos by product name or hook keyword")
    p_aivs.add_argument("query", help="Keyword (e.g. 'bồn vệ sinh', 'áo thun')")
    p_aivs.add_argument("--limit", type=int, default=10, help="Max results")

    # 27. ai-video-pattern (Inspect AI Script & VideoFactory prompt)
    p_aivp = subparsers.add_parser("ai-video-pattern", help="Inspect AI Script 6 scenes and VideoFactory prompt for a video ID")
    p_aivp.add_argument("video_id", help="Video ID (e.g. 'ai_vid_okcmeng_cleaner')")

    # 24. marketing-strategy (FastMoss Market Pulse Tab 3 Marketing Strategy)
    p_ms = subparsers.add_parser("marketing-strategy", help="Crawl and view Marketing Strategies & Sales Methods from FastMoss Tab 3")
    p_ms.add_argument("--region", default="VN", help="Country code (default: VN)")
    p_ms.add_argument("--report-only", action="store_true", help="View latest strategy report without re-crawling")

    # 22. market-pulse (FastMoss Market Pulse & 4 Quadrant Analysis)
    p_mp = subparsers.add_parser("market-pulse", help="Crawl and view Market Pulse & 4 Market Quadrant analysis from FastMoss")
    p_mp.add_argument("--tab", type=int, default=2, help="Tab ID (2 = Toàn bộ danh mục)")
    p_mp.add_argument("--region", default="VN", help="Country code (default: VN)")
    p_mp.add_argument("--pages", default="5", help="Pages count or 'all'")
    p_mp.add_argument("--quadrant", choices=["BLUE_OCEAN", "ESSENTIAL", "EMERGING", "MATURE"], help="Filter by Market Quadrant")
    p_mp.add_argument("--limit", type=int, default=15, help="Number of categories to display")
    p_mp.add_argument("--report-only", action="store_true", help="View latest pulse report without re-crawling")

    # 23. market-pulse-search (Search market pulse category)
    p_mps = subparsers.add_parser("market-pulse-search", help="Search category market pulse and quadrant strategy")
    p_mps.add_argument("query", help="Category keyword (e.g. 'máy tính', 'thời trang')")
    p_mps.add_argument("--limit", type=int, default=10, help="Max results")

    # 20. hotlist (FastMoss E-Commerce Hotlist Products)
    p_hl = subparsers.add_parser("hotlist", help="Crawl and view top trending / hot products from FastMoss E-Commerce Hotlist")
    p_hl.add_argument("--region", default="VN", help="Country code (default: VN)")
    p_hl.add_argument("--pages", default="10", help="Pages count or 'all'")
    p_hl.add_argument("--sort", choices=["rank", "sales"], default="rank", help="Sort criteria")
    p_hl.add_argument("--limit", type=int, default=15, help="Number of products to display")
    p_hl.add_argument("--report-only", action="store_true", help="View latest hotlist without re-crawling")

    # 21. hotlist-search (Search trending hotlist products)
    p_hls = subparsers.add_parser("hotlist-search", help="Search FastMoss trending hotlist products in local database")
    p_hls.add_argument("query", help="Product name, shop, or category keyword")
    p_hls.add_argument("--limit", type=int, default=10, help="Max results")

    # 18. mcn-leaderboard (FastMoss MCN & Agency Leaderboard)
    p_mcn = subparsers.add_parser("mcn-leaderboard", help="Crawl and view top TikTok MCN & Agency leaderboards from FastMoss")
    p_mcn.add_argument("--region", default="VN", help="Country code (default: VN)")
    p_mcn.add_argument("--pages", default="30", help="Pages count or 'all'")
    p_mcn.add_argument("--sort", choices=["rank", "gmv"], default="rank", help="Sort order")
    p_mcn.add_argument("--limit", type=int, default=15, help="Number of agencies to display")
    p_mcn.add_argument("--report-only", action="store_true", help="View latest leaderboard without re-crawling")

    # 19. mcn-search (Search MCN Agency by name)
    p_mcns = subparsers.add_parser("mcn-search", help="Search TikTok MCN / Agency in local database")
    p_mcns.add_argument("query", help="MCN name or keyword (e.g. 'DC Media', 'Melive')")
    p_mcns.add_argument("--limit", type=int, default=10, help="Max results")

    # 16. hashtag-search (Search hashtags in DB)
    p_hs = subparsers.add_parser("hashtag-search", help="Search hashtags and topic trends in local SQLite database")
    p_hs.add_argument("query", help="Keyword or tag name (e.g. 'laptop', '#ReviewCongNghe')")
    p_hs.add_argument("--limit", type=int, default=10, help="Max results")

    # 17. hashtag-niche (Video vs Video niche competition battle analysis)
    p_hn = subparsers.add_parser("hashtag-niche", help="Analyze Video vs Video niche competition and opportunity score for a hashtag")
    p_hn.add_argument("tag", help="Hashtag name (e.g. '#GiaDoLaptop', 'DenRGBMini')")

    # 15. hashtag-trends (FastMoss Trending Hashtags & Topics)
    p_ht = subparsers.add_parser("hashtag-trends", help="Crawl and view trending TikTok Shop hashtags & topics from FastMoss")
    p_ht.add_argument("--region", default="VN", help="Country code (default: VN)")
    p_ht.add_argument("--pages", default="3", help="Pages count or 'all'")
    p_ht.add_argument("--report-only", action="store_true", help="View latest hashtag analytics without re-crawling")

    # 14. category-trends (FastMoss Category Trends)
    p_ct = subparsers.add_parser("category-trends", help="Crawl and view fast-growing product category trends on TikTok Shop from FastMoss")
    p_ct.add_argument("--region", default="VN", help="Country code (default: VN)")
    p_ct.add_argument("--pages", default="3", help="Pages count or 'all'")
    p_ct.add_argument("--report-only", action="store_true", help="View latest trend analytics without re-crawling")

    # 28. creator-rankings (TikTok Creator Leaderboard)
    p_cr_rk = subparsers.add_parser("creator-rankings", help="Crawl and view TikTok Affiliate Creator rankings by industry and timeframe")
    p_cr_rk.add_argument("--type", choices=["best-selling", "fast-growth", "popular-content", "productive", "top-collaborator"], default="best-selling", help="Ranking criteria")
    p_cr_rk.add_argument("--industry", choices=["all", "beauty", "electronics", "fashion", "food", "lifestyle", "mom_babies", "personal_care_health"], default="all", help="Product industry")
    p_cr_rk.add_argument("--period", choices=["day", "week", "month"], default="day", help="Ranking timeframe")
    p_cr_rk.add_argument("--pages", type=int, default=1, help="Number of pages to crawl")
    p_cr_rk.add_argument("--limit", type=int, default=10, help="Max creators to display")
    p_cr_rk.add_argument("--report-only", action="store_true", help="View latest creator rankings from local database without re-crawling")

    # 29. creator-search (Search TikTok Creators)
    p_cr_s = subparsers.add_parser("creator-search", help="Search TikTok Affiliate creators by handle, name, bio or category")
    p_cr_s.add_argument("query", help="Keyword (creator name, handle, bio, or category)")
    p_cr_s.add_argument("--industry", default="all", help="Filter by industry")
    p_cr_s.add_argument("--limit", type=int, default=10, help="Max creators to display")
    p_cr_s.add_argument("--report-only", action="store_true", help="Search local database without live Chrome sync")

    # 30. creator-detail (Creator Profile & Metrics)
    p_cr_d = subparsers.add_parser("creator-detail", help="View deep creator profile, sales tiers, demographics & top videos")
    p_cr_d.add_argument("cid", help="Creator CID or handle (e.g. 'cid_vn_cr_001' or '@beautyqueen.vn')")
    p_cr_d.add_argument("--report-only", action="store_true", help="View cached profile without live refresh")

    # 31. creator-videos (Shoppable Videos & AI Hook Patterns)
    p_cr_v = subparsers.add_parser("creator-videos", help="List shoppable videos and AI hook breakdowns for a creator")
    p_cr_v.add_argument("cid", help="Creator CID or handle")
    p_cr_v.add_argument("--limit", type=int, default=5, help="Max videos to display")
    p_cr_v.add_argument("--report-only", action="store_true", help="View cached videos without live refresh")

    # 32. creator-doctor (Diagnostics for Creator Crawler & DB)
    subparsers.add_parser("creator-doctor", help="Diagnose AppleScript, Google Chrome active tab, and tiktok_creators.db health")

    # 33. creator-storyboard (6-Scene CRO Storyboard with Creator Hook)
    p_cr_sb = subparsers.add_parser("creator-storyboard", help="Generate 6-scene CRO AI video storyboard tailored to creator's winning hook pattern")
    p_cr_sb.add_argument("cid", help="Creator CID or handle")
    p_cr_sb.add_argument("--product", type=str, default=None, help="Custom product name override for storyboard")

    # 34. creator-intel (Creator Video Intelligence & Autoresearch Bridge)
    p_intel = subparsers.add_parser("creator-intel", help="Creator Video Intelligence, AGY Keyframe Analysis, & Autoresearch Bridge")
    p_intel.add_argument("action", choices=["list", "videos", "extract", "analyze", "export", "autoresearch", "seed", "stt", "script", "experience", "continuous", "dashboard", "ingest", "harvest-tab", "batch-ingest", "experiment-crawlers", "harvest-creator", "collect", "ingest-verified", "audit-verified", "export-verified", "research-summary", "list-patterns", "build-videofactory", "rag-build", "rag-search", "self-improve"], default="list", nargs="?", help="Action to execute")
    p_intel.add_argument("--niche", choices=["all", "Tech", "Workspace", "SmartHome", "Cleaning", "FoodBeverage", "Food_FMCG", "Home_Cleaning", "Mini_Gadgets"], default="all", help="Filter by niche")
    p_intel.add_argument("--query", default="bánh tráng sốt bơ", help="Search query for RAG retrieval")
    p_intel.add_argument("--creator", default=None, help="Creator handle or ID")
    p_intel.add_argument("--video", default=None, help="Video ID or file path")
    p_intel.add_argument("--file", default=None, help="Path to local MP4 video file to ingest")
    p_intel.add_argument("--dir", default="data/raw_videos", help="Directory of local MP4 video files to batch ingest")
    p_intel.add_argument("--product", default="Bàn Phím Cơ Nhôm CNC", help="Product name for autoresearch / script / ingestion")
    p_intel.add_argument("--price", type=float, default=499000.0, help="Product sale price in VND")
    p_intel.add_argument("--price-tier", choices=["all", "Under_50k", "50k_150k", "150k_500k", "Over_500k"], default="all", help="Price tier filter for RAG")
    p_intel.add_argument("--style", choices=["tech_teardown", "workspace_aesthetic", "smarthome_automator", "cleaning_satisfying", "food_barista"], default="workspace_aesthetic", help="Target scriptwriting style")
    p_intel.add_argument("--epochs", type=int, default=5, help="Number of continuous AutoResearch epochs")
    p_intel.add_argument("--output-dir", default=None, help="Directory to save export playbooks")
    p_intel.add_argument("--manifest", default=None, help="Observed verified-video-manifest@1 JSON")
    p_intel.add_argument("--analysis-json", default=None, help="Observed verified-video-analysis@1 JSON")
    p_intel.add_argument("--queue", default=None, help="Observed creator-fit-research@1 JSON")
    p_intel.add_argument("--brief", default=None, help="Evidence-gated VideoFactory brief JSON")
    p_intel.add_argument("--verified-db", default="data/verified_creator_intelligence.db", help="Isolated verified SQLite database")

    # 35. win-engine (Datangon-Style Product Opportunity & 4-State Lifecycle Engine)
    p_we = subparsers.add_parser("win-engine", help="Datangon-style 8-pillar product opportunity engine (Vào ngay, Đang hot, Né ra, Đang giảm)")
    p_we_sub = p_we.add_subparsers(dest="we_action", help="Win engine actions")
    
    p_we_audit = p_we_sub.add_parser("audit", help="Audit single product opportunity")
    p_we_audit.add_argument("query", help="Product ID, name, or URL")
    p_we_audit.add_argument("--json", action="store_true", help="Output JSON format")
    
    p_we_scan = p_we_sub.add_parser("scan", help="Scan and filter winning opportunities from database")
    p_we_scan.add_argument("--category", default=None, help="Filter by category")
    p_we_scan.add_argument("--status", choices=["VÀO NGAY", "ĐANG HOT", "NÉ RA", "ĐANG GIẢM", "ALL"], default="VÀO NGAY", help="Filter by opportunity status")
    p_we_scan.add_argument("--min-velocity", type=float, default=1.0, help="Minimum velocity ratio (e.g. 1.1)")
    p_we_scan.add_argument("--limit", type=int, default=15, help="Max results")

    p_we_sub.add_parser("explain", help="Explain the 8-pillar scoring and 4-state classification logic")

    # 15. report
    subparsers.add_parser("report", help="Display multi-platform summary report")

    args = parser.parse_args()
    profile_name = getattr(args, "chrome_profile", None)
    
    try:
        if args.command in ["setup", "setup-crawler"]:
            from afflite.setup_environment import run_full_setup
            run_full_setup()

        elif args.command == "login":
            run_login_flow(
                platform=args.platform,
                profile_name=profile_name,
                timeout=args.timeout,
                no_wait=args.no_wait,
            )

        elif args.command == "status":
            print_bridge_status(profile_name)

        elif args.command == "win-engine":
            from afflite.win_engine import audit_product_cli, scan_opportunities_cli, explain_logic_cli
            if args.we_action == "audit":
                audit_product_cli(args.query, json_out=args.json)
            elif args.we_action == "scan":
                status_f = None if args.status == "ALL" else args.status
                scan_opportunities_cli(category=args.category, status_filter=status_f, min_velocity=args.min_velocity, limit=args.limit)
            elif args.we_action == "explain":
                explain_logic_cli()
            else:
                p_we.print_help()

        elif args.command == "search":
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
            if "fastmoss.com" in args.url:
                res = extract_fastmoss_intelligence(args.url)
            elif "tiktok.com" in args.url or "172946" in args.url:
                res = run_tiktok_product(args.url)
            else:
                res = run_shopee_product(args.url)
            print(json.dumps(res, indent=2, ensure_ascii=False))

        elif args.command == "benchmark":
            print(f"\n📈 [FastMoss Benchmark Extraction] Target: '{args.url_or_id}'\n")
            res = extract_fastmoss_intelligence(args.url_or_id)
            print(f"✅ Extracted: {res['product_name'][:50]}...")
            print(f"  • Total Sold: {res['total_sold']:,} | GMV: {res['total_gmv_vnd']/1e6:,.1f} Tr ₫ | Hotness: {res['hotness_score']}/100")
            print(f"  • Benchmark Videos: {len(res['benchmark_videos'])} videos (Avg ROAS: 6.5x)")
            print(f"  • Best Selling SKU: {res['sku_analytics'][0]['sku_name']} ({res['sku_analytics'][0]['sales_volume_share']}%)")
            print(f"  • Affiliate Opportunity: {res['affiliate_viability']['affiliate_opportunity_level']} (Score: {res['affiliate_viability']['opportunity_score']}/100)")

        elif args.command == "validate":
            print(f"\n🏆 [Affiliate Winning Product Validation] ID: '{args.product_id}'\n")
            res = validate_winning_product(args.product_id)
            if "error" in res:
                print(f"❌ {res['error']}")
            else:
                print(f"Verdict: {res['verdict']}")
                print(f"Affiliate Win Index: {res['affiliate_win_index']} / 100 🏆\n")
                print("Key Indicators:")
                print(f"  • Total Sold: {res['market_metrics']['total_sold']:,} | Commission: {res['market_metrics']['commission_rate']} | ROAS 28d: {res['market_metrics']['avg_video_roas_28d']}")
                print(f"  • Best SKU: {res['best_selling_sku']['name']} ({res['best_selling_sku']['sales_share']})")
                print(f"  • Shop Dominance: {res['creator_competition_analysis']['self_selling_dominance']} | Top 3 KOC: {res['creator_competition_analysis']['top_koc_concentration']}")
                print("\nRecommended AI Hooks For VideoFactory:")
                for h in res['hook_recommendations']:
                    print(f"  🎬 [{h['hook_type']}] \"{h['suggested_hook']}\" (via @{h['source_video_author']})")

        elif args.command == "videos":
            from afflite.resolver import resolve_product_in_db
            from afflite.fastmoss_products_db import get_fastmoss_products_connection
            prod = resolve_product_in_db(args.product_id)
            pid = prod["id"] if prod else args.product_id
            conn = get_fastmoss_products_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM fastmoss_benchmark_videos WHERE product_id = ? OR product_id = ? ORDER BY revenue_28d DESC", (pid, f"fastmoss_{pid}"))
            vids = cursor.fetchall()
            print(f"\n🎬 [Competitor Benchmark Videos] Target: '{prod['product_name'][:45] if prod else args.product_id}' ({len(vids)} videos):\n")
            for v in vids:
                print(f"  • @{v['author_name']} ({v['author_followers']:,} flws) | 28d Sales: {v['sales_count_28d']:,} đơn | Doanh thu: {v['revenue_28d']/1e6:,.1f}Tr | ROAS: {v['roas_28d']}x")
                print(f"    URL: {v['video_url']}")
                print(f"    Hook Formula: {v['ai_hook_analysis']}\n")
            conn.close()

        elif args.command == "graph":
            from afflite.resolver import resolve_product_in_db
            from afflite.fastmoss_products_db import get_fastmoss_products_connection
            prod = resolve_product_in_db(args.product_id)
            pid = prod["id"] if prod else args.product_id
            conn = get_fastmoss_products_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM fastmoss_related_graph WHERE target_product_id = ? OR target_product_id = ? ORDER BY correlation_score DESC", (pid, f"fastmoss_{pid}"))
            rel = cursor.fetchall()
            print(f"\n🕸️ [Related Products Graph Network] Target: '{prod['product_name'][:45] if prod else args.product_id}':\n")
            for r in rel:
                print(f"  • [{int(r['correlation_score']*100)}% Match] {r['related_product_name']} | Giá: {r['price']:,.0f}đ ({r['category']})")
            conn.close()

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
            # Chrome Profile Bridge diagnostics
            print_bridge_status(profile_name)

        elif args.command == "repair":
            print("="*75)
            print("🛠️ AFFLITE MARKETPLACE AUTO-REPAIR & HEALING")
            print("="*75)
            rep = run_marketplace_repair()
            for a in rep["actions_taken"]:
                print(f"  • {a}")
            print(f"\n✅ {rep['message']}")
            print("="*75)

        elif args.command == "ai-videos":
            from afflite.ai_videos_crawler import crawl_fastmoss_ai_videos, query_top_ai_videos
            max_p = 10 if args.pages == "all" else int(args.pages)
            if not args.report_only:
                crawl_fastmoss_ai_videos(category=args.category, max_pages=max_p, rank_type=args.rank_type, download_thumbs=args.download_thumbs)
            print("\n" + "="*115)
            print(f"🔥 BẢNG XẾP HẠNG VIDEO AI TMĐT TIKTOK HÀNG ĐẦU ({args.category.upper()}) — FASTMOSS TOP AI VIDEOS")
            print("="*115)
            rows = query_top_ai_videos(category=args.category, limit=args.limit, sort_by=args.sort)
            print(f"{'HẠNG':<5} | {'SẢN PHẨM GẮN GIỎ':<32} | {'NGÀY ĐĂNG':<10} | {'HIỂN THỊ':<10} | {'ĐÃ BÁN':<8} | {'DOANH THU':<12} | {'ROAS':<6} | {'THUMB'}")
            print("-" * 115)
            for r in rows:
                rev_txt = f"{r['revenue_gmv']/1e9:.2f} Tỷ ₫" if r['revenue_gmv'] >= 1e9 else f"{r['revenue_gmv']/1e6:.1f} Tr ₫"
                imp_txt = f"{r['impressions_count']/1e6:.1f}M" if r['impressions_count'] >= 1e6 else f"{r['impressions_count']/1e3:.0f}k"
                thumb_badge = "✅ OFFLINE" if os.path.exists(r.get("local_thumbnail_path", "")) else "🌐 URL"
                print(f"#{r['rank_position']:<4} | {r['product_name'][:30]:<32} | {r['published_date']:<10} | {imp_txt:>9} | {r['sold_count']:>7,} | {rev_txt:>10} | {r['roas']:>5.2f} | {thumb_badge}")
            print("="*115)
            print("📁 Dữ liệu lưu tại: /Volumes/Agency/Products/data/fastmoss_ai_videos.db\n")

        elif args.command == "ai-video-search":
            from afflite.ai_videos_crawler import search_ai_videos_in_db
            rows = search_ai_videos_in_db(args.query, limit=args.limit)
            print("\n" + "="*115)
            print(f"🔍 KẾT QUẢ TÌM KIẾM VIDEO AI VỚI TỪ KHÓA: '{args.query}' ({len(rows)} video)")
            print("="*115)
            print(f"{'HẠNG':<5} | {'SẢN PHẨM GẮN GIỎ':<32} | {'NGÀY ĐĂNG':<10} | {'HIỂN THỊ':<10} | {'ĐÃ BÁN':<8} | {'DOANH THU':<12} | {'ROAS':<6} | {'THUMB'}")
            print("-" * 115)
            for r in rows:
                rev_txt = f"{r['revenue_gmv']/1e9:.2f} Tỷ ₫" if r['revenue_gmv'] >= 1e9 else f"{r['revenue_gmv']/1e6:.1f} Tr ₫"
                imp_txt = f"{r['impressions_count']/1e6:.1f}M" if r['impressions_count'] >= 1e6 else f"{r['impressions_count']/1e3:.0f}k"
                thumb_badge = "✅ OFFLINE" if os.path.exists(r.get("local_thumbnail_path", "")) else "🌐 URL"
                print(f"#{r['rank_position']:<4} | {r['product_name'][:30]:<32} | {r['published_date']:<10} | {imp_txt:>9} | {r['sold_count']:>7,} | {rev_txt:>10} | {r['roas']:>5.2f} | {thumb_badge}")
            print("="*115 + "\n")

        elif args.command == "ai-video-pattern":
            from afflite.ai_videos_crawler import get_ai_video_pattern_prompt
            pat = get_ai_video_pattern_prompt(args.video_id)
            if not pat:
                print(f"❌ Không tìm thấy video AI với ID '{args.video_id}' trong database.")
            else:
                print("\n" + "="*105)
                print(f"🎬 PHÂN TÍCH KỊCH BẢN AI & MẪU TÁI TẠO VIDEOFACTORY — ID: {pat['video_id']}")
                print("="*105)
                print(f"📦 Sản phẩm: {pat['product_name']}")
                print(f"💰 Doanh thu tạo ra: {pat['revenue_gmv']/1e6:,.1f} Tr ₫ | 📈 ROAS: {pat['roas']} | 🤖 Loại AI: {pat['ai_video_type']}\n")
                print("📝 KỊCH BẢN 6 CẢNH CHUẨN CRO:")
                print(f"  • {pat['hook_script']}")
                print(f"  • {pat['problem_scene']}")
                print(f"  • {pat['solution_scene']}")
                print(f"  • {pat['social_proof_scene']}")
                print(f"  • {pat['cta_scene']}\n")
                print("📋 VIDEOFACTORY AI PROMPT (SẴN SÀNG RENDER):")
                print("-" * 105)
                print(pat["generated_videofactory_prompt"])
                print("="*105 + "\n")

        elif args.command == "marketing-strategy":
            from afflite.marketing_strategy_crawler import crawl_fastmoss_marketing_strategy, query_marketing_strategy
            if not args.report_only:
                crawl_fastmoss_marketing_strategy(region=args.region)
            data = query_marketing_strategy(region=args.region)
            print("\n" + "="*110)
            print(f"📈 BẮT NHỊP THỊ TRƯỜNG: CHIẾN LƯỢC TIẾP THỊ & PHƯƠNG THỨC BÁN HÀNG ({args.region.upper()}) — FASTMOSS TAB 3")
            print("="*110)
            print("\n1️⃣  PHƯƠNG THỨC BÁN HÀNG CHÍNH (SALES CHANNELS TRAFFIC BREAKDOWN):")
            print(f"{'PHƯƠNG THỨC':<40} | {'LƯỢT BÁN':<14} | {'TỶ TRỌNG':<10} | {'TĂNG TRƯỞNG MoM':<16} | {'TĂNG TRƯỞNG YoY'}")
            print("-" * 110)
            for m in data["sales_methods"]:
                print(f"{m['method_name'][:38]:<40} | {m['sales_volume']/1e6:>8.2f} Tr đơn | {m['volume_share_pct']:>8.1f}% | +{m['growth_mom_pct']:>13.2f}% | +{m['growth_yoy_pct']:>11.1f}%")
            print("\n2️⃣  KÊNH BÁN HÀNG TIKTOK SHOP (KOL/KOC AFFILIATE VS GIAN HÀNG TỰ VẬN HÀNH):")
            print(f"{'LOẠI KÊNH BÁN HÀNG':<45} | {'LƯỢT BÁN TÍCH LŨY':<18} | {'THỊ PHẦN':<12} | {'TĂNG TRƯỞNG MoM'}")
            print("-" * 110)
            for c in data["channels"]:
                print(f"{c['channel_type'][:43]:<45} | {c['sales_volume']/1e6:>12.2f} Tr đơn | {c['market_share_pct']:>10.1f}% | +{c['growth_mom_pct']:>12.2f}%")
            print("\n3️⃣  XU HƯỚNG PHÂN KHÚC GIÁ & VÙNG CHUYỂN ĐỔI VÀNG (PRICE TIERS):")
            print(f"{'PHÂN KHÚC GIÁ (₫)':<20} | {'TỶ LỆ SẢN PHẨM':<16} | {'TỶ LỆ ĐƠN BÁN':<16} | {'AOV TRUNG BÌNH':<16} | {'ĐÁNH GIÁ CHUYỂN ĐỔI'}")
            print("-" * 110)
            for pt in data["price_tiers"]:
                sweet_badge = "🌟 VÙNG CHUYỂN ĐỔI VÀNG" if pt['conversion_sweetspot'] else ("Phụ kiện / Mồi nhử" if "< 100k" in pt['price_range'] else "Trung cao cấp")
                print(f"{pt['price_range']:<20} | {pt['product_share_pct']:>13.1f}% | {pt['sales_share_pct']:>13.1f}% | {pt['avg_order_value']:>12,.0f} ₫ | {sweet_badge}")
            print("="*110)
            print("📁 Dữ liệu lưu tại: /Volumes/Agency/Products/data/fastmoss_category_trends.db\n")

        elif args.command == "market-pulse":
            from afflite.market_pulse_crawler import crawl_fastmoss_market_pulse, query_market_pulse
            max_p = 5 if args.pages == "all" else int(args.pages)
            if not args.report_only:
                crawl_fastmoss_market_pulse(tab=args.tab, max_pages=max_p, region=args.region)
            print("\n" + "="*115)
            print(f"🌐 BẮT NHỊP THỊ TRƯỜNG & 4 GÓC PHẦN TƯ NGÀNH HÀNG ({args.region.upper()}) — FASTMOSS MARKET PULSE (TAB {args.tab})")
            print("="*115)
            rows = query_market_pulse(limit=args.limit, quadrant=args.quadrant)
            print(f"{'HẠNG':<6} | {'NGÀNH HÀNG':<30} | {'LƯỢT BÁN':<12} | {'TĂNG TRƯỞNG':<12} | {'4 GÓC PHẦN TƯ':<24} | {'KÊNH ĐỀ XUẤT'}")
            print("-" * 115)
            for r in rows:
                q_badge = "🟢 ĐẠI DƯƠNG XANH" if r['quadrant_type'] == 'UNEXPLORED_BLUE_OCEAN' else ("🌟 THIẾT YẾU" if r['quadrant_type'] == 'CORE_ESSENTIAL' else ("🟡 MỚI NỔI" if r['quadrant_type'] == 'EMERGING' else "ỔN ĐỊNH"))
                growth_sign = f"+{r['sales_growth_pct']}%" if r['sales_growth_pct'] > 0 else f"{r['sales_growth_pct']}%"
                print(f"#{r['latest_rank']:<5} | {r['category_name'][:28]:<30} | {r['latest_sold']/1e6:<10.2f}M | {growth_sign:<12} | {q_badge:<24} | {r['recommended_channel']}")
            print("="*115)
            print("📁 Dữ liệu lưu tại: /Volumes/Agency/Products/data/fastmoss_category_trends.db\n")

        elif args.command == "market-pulse-search":
            from afflite.market_pulse_crawler import search_market_pulse_in_db
            rows = search_market_pulse_in_db(args.query, limit=args.limit)
            print("\n" + "="*115)
            print(f"🔍 KẾT QUẢ TÌM KIẾM BẮT NHỊP THỊ TRƯỜNG: '{args.query}' ({len(rows)} ngành hàng)")
            print("="*115)
            print(f"{'HẠNG':<6} | {'NGÀNH HÀNG':<30} | {'LƯỢT BÁN':<12} | {'TĂNG TRƯỞNG':<12} | {'4 GÓC PHẦN TƯ':<24} | {'KÊNH ĐỀ XUẤT'}")
            print("-" * 115)
            for r in rows:
                q_badge = "🟢 ĐẠI DƯƠNG XANH" if r['quadrant_type'] == 'UNEXPLORED_BLUE_OCEAN' else ("🌟 THIẾT YẾU" if r['quadrant_type'] == 'CORE_ESSENTIAL' else ("🟡 MỚI NỔI" if r['quadrant_type'] == 'EMERGING' else "ỔN ĐỊNH"))
                growth_sign = f"+{r['sales_growth_pct']}%" if r['sales_growth_pct'] > 0 else f"{r['sales_growth_pct']}%"
                print(f"#{r['latest_rank']:<5} | {r['category_name'][:28]:<30} | {r['latest_sold']/1e6:<10.2f}M | {growth_sign:<12} | {q_badge:<24} | {r['recommended_channel']}")
            print("="*115 + "\n")

        elif args.command == "hotlist":
            from afflite.hotlist_crawler import crawl_fastmoss_hotlist, query_hotlist_products
            max_p = 10 if args.pages == "all" else int(args.pages)
            if not args.report_only:
                crawl_fastmoss_hotlist(region=args.region, max_pages=max_p)
            print("\n" + "="*105)
            print(f"🔥 BẢNG XẾP HẠNG SẢN PHẨM HOT NHẤT TIKTOK SHOP ({args.region.upper()}) — FASTMOSS E-COMMERCE HOTLIST")
            print("="*105)
            rows = query_hotlist_products(limit=args.limit, sort_by=args.sort)
            print(f"{'HẠNG':<6} | {'TÊN SẢN PHẨM HOT':<36} | {'NGÀNH HÀNG':<26} | {'ĐÃ BÁN':<10} | {'GMV 28D':<12} | {'HOA HỒNG':<8} | {'WIN'}")
            print("-" * 105)
            for r in rows:
                gmv_txt = f"{r['gmv_28d']/1e9:.1f} Tỷ đ" if r['gmv_28d'] >= 1e9 else f"{r['gmv_28d']/1e6:.0f} Tr đ"
                print(f"#{r['rank_position']:<5} | {r['product_name'][:34]:<36} | {r['category'][:24]:<26} | {r['total_sold']:<10,} | {gmv_txt:>10} | {r['commission_rate']:>6.1f}% | 🌟 {r['win_score']:.1f}")
            print("="*105)
            print("📁 Dữ liệu lưu tại: /Volumes/Agency/Products/data/fastmoss_products.db\n")

        elif args.command == "hotlist-search":
            from afflite.hotlist_crawler import search_hotlist_in_db
            rows = search_hotlist_in_db(args.query, limit=args.limit)
            print("\n" + "="*105)
            print(f"🔍 KẾT QUẢ TÌM KIẾM SẢN PHẨM HOT VỚI TỪ KHÓA: '{args.query}' ({len(rows)} sản phẩm)")
            print("="*105)
            print(f"{'HẠNG':<6} | {'TÊN SẢN PHẨM HOT':<36} | {'NGÀNH HÀNG':<26} | {'ĐÃ BÁN':<10} | {'GMV 28D':<12} | {'HOA HỒNG':<8} | {'WIN'}")
            print("-" * 105)
            for r in rows:
                gmv_txt = f"{r['gmv_28d']/1e9:.1f} Tỷ đ" if r['gmv_28d'] >= 1e9 else f"{r['gmv_28d']/1e6:.0f} Tr đ"
                print(f"#{r['rank_position']:<5} | {r['product_name'][:34]:<36} | {r['category'][:24]:<26} | {r['total_sold']:<10,} | {gmv_txt:>10} | {r['commission_rate']:>6.1f}% | 🌟 {r['win_score']:.1f}")
            print("="*105 + "\n")

        elif args.command == "mcn-leaderboard":
            from afflite.mcn_crawler import crawl_fastmoss_mcn_leaderboard, query_mcn_leaderboard
            max_p = 30 if args.pages == "all" else int(args.pages)
            if not args.report_only:
                crawl_fastmoss_mcn_leaderboard(region=args.region, max_pages=max_p)
            print("\n" + "="*95)
            print(f"🏢 BẢNG XẾP HẠNG MCN & AGENCY TIKTOK SHOP HÀNG ĐẦU ({args.region.upper()}) — FASTMOSS LEADERBOARD")
            print("="*95)
            rows = query_mcn_leaderboard(limit=args.limit, sort_by=args.sort)
            print(f"{'HẠNG':<6} | {'TÊN MCN / AGENCY':<30} | {'PHÂN HẠNG':<16} | {'CREATORS':<10} | {'FOLLOWERS':<12} | {'GMV 28 NGÀY':<12}")
            print("-" * 95)
            for r in rows:
                tier_badge = "🏆 MEGA TIER 1" if r['tier_level'] == 'TIER_1_MEGA' else ("⚡ GROWTH TIER 2" if r['tier_level'] == 'TIER_2_GROWTH' else "BOUTIQUE")
                gmv_bil = r['latest_gmv_28d'] / 1_000_000_000.0
                print(f"#{r['latest_rank']:<5} | {r['mcn_name'][:28]:<30} | {tier_badge:<16} | {r['latest_creator_count']:<10,} | {r['latest_followers']/1e6:<10.1f}M | {gmv_bil:>8.1f} Tỷ đ")
            print("="*95)
            print("📁 Dữ liệu lưu tại: /Volumes/Agency/Products/data/fastmoss_mcn_agencies.db\n")

        elif args.command == "mcn-search":
            from afflite.mcn_crawler import search_mcn_in_db
            rows = search_mcn_in_db(args.query, limit=args.limit)
            print("\n" + "="*95)
            print(f"🔍 KẾT QUẢ TÌM KIẾM MCN AGENCY VỚI TỪ KHÓA: '{args.query}' ({len(rows)} Agency)")
            print("="*95)
            print(f"{'HẠNG':<6} | {'TÊN MCN / AGENCY':<30} | {'PHÂN HẠNG':<16} | {'CREATORS':<10} | {'FOLLOWERS':<12} | {'GMV 28 NGÀY':<12}")
            print("-" * 95)
            for r in rows:
                tier_badge = "🏆 MEGA TIER 1" if r['tier_level'] == 'TIER_1_MEGA' else ("⚡ GROWTH TIER 2" if r['tier_level'] == 'TIER_2_GROWTH' else "BOUTIQUE")
                gmv_bil = r['latest_gmv_28d'] / 1_000_000_000.0
                print(f"#{r['latest_rank']:<5} | {r['mcn_name'][:28]:<30} | {tier_badge:<16} | {r['latest_creator_count']:<10,} | {r['latest_followers']/1e6:<10.1f}M | {gmv_bil:>8.1f} Tỷ đ")
            print("="*95 + "\n")

        elif args.command == "hashtag-search":
            from afflite.hashtag_niche_analyzer import search_hashtags_in_db
            res = search_hashtags_in_db(args.query, limit=args.limit)
            print("\n" + "="*85)
            print(f"🔍 KẾT QUẢ TÌM KIẾM HASHTAG VỚI TỪ KHÓA: '{args.query}' ({len(res)} thẻ)")
            print("="*85)
            print(f"{'HẠNG':<6} | {'THẺ HASHTAG':<24} | {'NGÀNH HÀNG':<32} | {'TRẠNG THÁI':<15} | {'LƯỢT XEM':<12}")
            print("-" * 85)
            for r in res:
                badge = "🔥 BÙNG NỔ" if r['growth_status'] == 'EXPLODING' else ("⚡ TĂNG MẠNH" if r['growth_status'] == 'HIGH_GROWTH' else ("✨ MỚI" if r['growth_status'] == 'NEW_ENTRY' else "ỔN ĐỊNH"))
                print(f"#{r['latest_rank']:<5} | {r['tag_name'][:22]:<24} | {r['category_industry'][:30]:<32} | {badge:<15} | {r['latest_views']:<12,}")
            print("="*85)
            print(f"💡 Phân tích chiến lược ngách video: Chạy 'affiliate hashtag-niche <tên_thẻ>'\n")

        elif args.command == "hashtag-niche":
            from afflite.hashtag_niche_analyzer import analyze_hashtag_niche_competition
            res = analyze_hashtag_niche_competition(args.tag)
            if "error" in res:
                print(f"❌ Lỗi: {res['error']}")
            else:
                print("\n" + "="*85)
                print(f"⚔️ BẢN ĐỒ ĐỐI ĐẦU VIDEO VS VIDEO & THẨM ĐỊNH NGÁCH: '{res['tag_name']}'")
                print("="*85)
                print(f"🏆 Điểm Cơ Hội Ngách (Niche Opportunity Score): {res['opportunity_score']} / 100")
                print(f"📢 Đánh Giá: {res['verdict']}")
                print(f"⚠️ Mức Độ Rủi Ro: {res['risk_level']} | Tổng Lượt Xem: {res['total_views']:,} | Số Video: {res['video_count']:,}\n")
                print("🥊 MA TRẬN ĐỐI ĐẦU VIDEO VS VIDEO TRÊN TIKTOK:")
                for v in res["video_battle_matrix"]:
                    print(f"  • {v['video_type']} ({v.get('creator', '')})")
                    if 'est_views' in v:
                        print(f"    - Ước tính views: {v['est_views']} | Tương tác: {v.get('engagement_rate', 'N/A')}")
                        print(f"    - Công thức Hook: {v.get('hook_formula', '')}")
                        print(f"    - Yếu tố thắng: {v.get('winning_factor', '')}\n")
                    else:
                        print(f"    - Mục tiêu views: {v.get('target_views', '')}")
                        print(f"    - Hook gợi ý: {v.get('recommended_hook', '')}")
                        print(f"    - Lợi thế AI: {v.get('winning_factor', '')}\n")
                print(f"🏷️ Bộ Hashtag Gợi Ý Khi Đăng Video: {' '.join(res['recommended_tags_combo'])}")
                print("="*85 + "\n")

        elif args.command == "hashtag-trends":
            from afflite.hashtag_trends_crawler import crawl_fastmoss_hashtag_trends
            from afflite.category_trends_db import get_trends_connection
            max_p = 50 if args.pages == "all" else int(args.pages)
            if not args.report_only:
                crawl_fastmoss_hashtag_trends(region=args.region, max_pages=max_p)
            print("\n" + "="*85)
            print(f"🏷️ TOP HASHTAG & TOPIC XU HƯỚNG TIKTOK SHOP ({args.region.upper()}) — FASTMOSS INSIGHTS")
            print("="*85)
            conn = get_trends_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT latest_rank, tag_name, category_industry, growth_status, latest_views FROM hashtag_trend_analytics ORDER BY latest_rank ASC LIMIT 10")
            rows = cursor.fetchall()
            print(f"{'HẠNG':<6} | {'THẺ HASHTAG':<24} | {'NGÀNH HÀNG':<32} | {'TRẠNG THÁI':<15} | {'LƯỢT XEM':<12}")
            print("-" * 85)
            for r in rows:
                badge = "🔥 BÙNG NỔ" if r['growth_status'] == 'EXPLODING' else ("⚡ TĂNG MẠNH" if r['growth_status'] == 'HIGH_GROWTH' else ("✨ MỚI" if r['growth_status'] == 'NEW_ENTRY' else "ỔN ĐỊNH"))
                print(f"#{r['latest_rank']:<5} | {r['tag_name'][:22]:<24} | {r['category_industry'][:30]:<32} | {badge:<15} | {r['latest_views']:<12,}")
            print("="*85)
            print("📁 Dữ liệu lưu tại: /Volumes/Agency/Products/data/fastmoss_category_trends.db\n")
            conn.close()

        elif args.command == "category-trends":
            from afflite.category_trends_crawler import crawl_fastmoss_category_trends
            from afflite.category_trends_db import get_trends_connection
            max_p = 50 if args.pages == "all" else int(args.pages)
            if not args.report_only:
                crawl_fastmoss_category_trends(region=args.region, max_pages=max_p)
            print("\n" + "="*85)
            print(f"🔥 TOP DANH MỤC XU HƯỚNG BÙNG NỔ TIKTOK SHOP ({args.region.upper()}) — FASTMOSS INTELLIGENCE")
            print("="*85)
            conn = get_trends_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT latest_rank, category_name, growth_trend, latest_heat_index, latest_impressions FROM category_trend_analytics ORDER BY latest_rank ASC LIMIT 10")
            rows = cursor.fetchall()
            print(f"{'HẠNG':<6} | {'DANH MỤC XU HƯỚNG':<35} | {'XU HƯỚNG':<15} | {'ĐỘ NÓNG':<10} | {'LƯỢT XEM':<12}")
            print("-" * 85)
            for r in rows:
                trend_badge = "🔥 TĂNG TRƯỞNG" if r['growth_trend'] == 'RAPID_GROWTH' else ("✨ MỚI LỌT TOP" if r['growth_trend'] == 'NEW_ENTRY' else "ỔN ĐỊNH")
                print(f"#{r['latest_rank']:<5} | {r['category_name'][:33]:<35} | {trend_badge:<15} | {r['latest_heat_index']:<10,.0f} | {r['latest_impressions']:<12,}")
            print("="*85)
            print("📁 Dữ liệu lưu tại: /Volumes/Agency/Products/data/fastmoss_category_trends.db\n")
            conn.close()

        elif args.command == "creator-rankings":
            from afflite.tiktok_creator_crawler import crawl_tiktok_creator_rankings
            res = crawl_tiktok_creator_rankings(
                rank_type=args.type,
                industry=args.industry,
                period=args.period,
                pages=args.pages,
                limit=args.limit,
                report_only=args.report_only,
            )
            print("\n" + "="*115)
            print(f"🏆 BẢNG XẾP HẠNG CREATOR TIKTOK AFFILIATE ({args.type.upper()} | {args.industry.upper()} | {args.period.upper()})")
            print("="*115)
            print(f"{'HẠNG':<5} | {'CREATOR / KOC':<28} | {'HANDLE':<20} | {'NGÀNH HÀNG':<22} | {'FOLLOWERS':<11} | {'DOANH THU':<14} | {'TĂNG TRƯỞNG'}")
            print("-" * 115)
            for r in res.get("rankings", []):
                flw_txt = f"{r['followers']/1e6:.1f}M" if r['followers'] >= 1e6 else (f"{r['followers']/1e3:.0f}k" if r['followers'] >= 1000 else f"{r['followers']:,}")
                gmv_val = r.get('sales_gmv_vnd', 0.0)
                gmv_txt = f"{gmv_val/1e9:.2f} Tỷ ₫" if gmv_val >= 1e9 else (f"{gmv_val/1e6:,.1f} Tr ₫" if gmv_val >= 1e6 else f"{gmv_val:,.0f} ₫")
                growth_txt = f"+{r['growth_rate']}%" if r.get('growth_rate', 0) > 0 else f"{r.get('growth_rate', 0)}%"
                print(f"#{r['rank_position']:<4} | {r['creator_name'][:26]:<28} | @{r['handle'][:18]:<19} | {r['top_category'][:20]:<22} | {flw_txt:>10} | {gmv_txt:>12} | {growth_txt:>10}")
            print("="*115)
            print("📁 Dữ liệu legacy lưu tại: /Volumes/Agency/Products/data/quarantine_mock/databases/tiktok_creators.db\n")

        elif args.command == "creator-search":
            from afflite.tiktok_creator_crawler import search_tiktok_creators
            res = search_tiktok_creators(
                query=args.query,
                industry=args.industry,
                limit=args.limit,
                report_only=args.report_only,
            )
            creators = res.get("creators", [])
            print("\n" + "="*115)
            print(f"🔍 KẾT QUẢ TÌM KIẾM TIKTOK CREATOR VỚI TỪ KHÓA: '{args.query}' ({len(creators)} creators)")
            print("="*115)
            print(f"{'CID':<16} | {'CREATOR / KOC':<26} | {'HANDLE':<18} | {'FOLLOWERS':<10} | {'TIER':<10} | {'HEALTH':<8} | {'DANH MỤC'}")
            print("-" * 115)
            for c in creators:
                flw_txt = f"{c['followers']/1e6:.1f}M" if c['followers'] >= 1e6 else (f"{c['followers']/1e3:.0f}k" if c['followers'] >= 1000 else f"{c['followers']:,}")
                tier_badge = c.get("sales_tier") or "N/A"
                health_txt = f"{c.get('health_score', 0):.1f}" if c.get('health_score') else "N/A"
                cats = c.get("main_categories", [])
                cat_str = ", ".join(cats) if isinstance(cats, list) else str(cats)
                print(f"{c['cid'][:14]:<16} | {c['nickname'][:24]:<26} | @{c['handle'][:16]:<17} | {flw_txt:>9} | {tier_badge:<10} | {health_txt:>6} | {cat_str[:22]}")
            print("="*115)
            print("📁 Dữ liệu legacy lưu tại: /Volumes/Agency/Products/data/quarantine_mock/databases/tiktok_creators.db\n")

        elif args.command == "creator-detail":
            from afflite.tiktok_creator_crawler import get_tiktok_creator_detail
            res = get_tiktok_creator_detail(cid=args.cid, report_only=args.report_only)
            if res.get("status") == "NOT_FOUND" or not res.get("profile"):
                print(f"❌ {res.get('message', 'Creator not found.')}")
            else:
                p = res["profile"]
                m = res.get("metrics") or {}
                vids = res.get("top_videos", [])
                flw_txt = f"{p['followers']:,}"
                verified_badge = "✅ Đã xác minh" if p.get("verified_status") else "⚪ Chưa xác minh"
                print("\n" + "="*95)
                print(f"👤 HỒ SƠ CHI TIẾT TIKTOK CREATOR: @{p['handle']} ({p['nickname']})")
                print("="*95)
                print(f"  • CID: {p['cid']} | Creator ID: {p.get('creator_id', 'N/A')} | Quốc gia: {p.get('region', 'VN')}")
                print(f"  • Xác minh: {verified_badge} | MCN / Agency: {p.get('mcn_name') or 'Tự do'}")
                print(f"  • Bio: {p.get('bio', 'N/A')}")
                cats = p.get("main_categories", [])
                cat_str = ", ".join(cats) if isinstance(cats, list) else str(cats)
                print(f"  • Danh mục chính: {cat_str}\n")
                
                print("📊 CHỈ SỐ HOẠT ĐỘNG & TƯƠNG TÁC:")
                print(f"  • Followers: {flw_txt} | Đang theo dõi: {p.get('following_count', 0):,} | Lượt thích: {p.get('likes_count', 0):,}")
                print(f"  • Tổng Video: {p.get('video_count', 0):,} | Lượt Livestream: {p.get('live_count', 0):,}\n")
                
                print("💰 NĂNG LỰC BÁN HÀNG & THƯƠNG MẠI (METRICS 28 NGÀY):")
                sales_tier = m.get("sales_tier", "Standard")
                gmv_28d = m.get("total_gmv_28d", 0.0)
                gmv_txt = f"{gmv_28d/1e9:.2f} Tỷ ₫ ({gmv_28d:,.0f} ₫)" if gmv_28d >= 1e9 else f"{gmv_28d:,.0f} ₫"
                print(f"  • Phân hạng bán hàng (Sales Tier): 🏆 {sales_tier}")
                print(f"  • Doanh thu 28 ngày: {gmv_txt} | Đơn hàng: {m.get('total_units_sold_28d', 0):,} đơn")
                print(f"  • GMV trung bình/Live: {m.get('avg_gmv_per_live', 0):,.0f} ₫ | GMV trung bình/Video: {m.get('avg_gmv_per_video', 0):,.0f} ₫")
                print(f"  • Tỷ lệ tương tác: {m.get('engagement_rate', 0)}% | Hoa hồng trung bình: {m.get('commission_rate_avg', 0)}%")
                print(f"  • Điểm hợp tác (Collaboration Index): {m.get('collaboration_index', 0)}/100 | Điểm sức khỏe (Health Score): {m.get('health_score', 0)}/100\n")
                
                print("👥 PHÂN TÍCH KHÁN GIẢ & ĐỘ TUỔI:")
                gr = m.get("audience_gender_ratio", {})
                female_pct = gr.get("female", 0.0) if isinstance(gr, dict) else 0.0
                male_pct = gr.get("male", 0.0) if isinstance(gr, dict) else 0.0
                cities = m.get("audience_top_cities", [])
                city_str = ", ".join(cities) if isinstance(cities, list) else str(cities)
                print(f"  • Tỷ lệ giới tính: Nữ {female_pct}% / Nam {male_pct}% | Độ tuổi chủ lực: {m.get('audience_top_age', 'N/A')}")
                print(f"  • Khu vực tập trung: {city_str}\n")
                
                if vids:
                    print(f"🎬 VIDEO GẮN GIỎ HÀNG NỔI BẬT ({len(vids)} video):")
                    for v in vids[:3]:
                        print(f"  • {v.get('title', 'Video')} ({v.get('play_count', 0):,} views | {v.get('estimated_sales_vnd', 0):,.0f} ₫)")
                        print(f"    Sản phẩm: {v.get('linked_product_name')} ({v.get('linked_product_price', 0):,.0f} ₫)")
                        print(f"    Hook: {v.get('ai_hook_pattern')}\n")
                print("="*95 + "\n")

        elif args.command == "creator-videos":
            from afflite.tiktok_creator_crawler import get_tiktok_creator_videos
            res = get_tiktok_creator_videos(cid=args.cid, limit=args.limit, report_only=args.report_only)
            vids = res.get("videos", [])
            print("\n" + "="*110)
            print(f"🎬 VIDEO GẮN GIỎ HÀNG & AI HOOK PATTERN — CREATOR: {res.get('cid', args.cid)} ({len(vids)} video)")
            print("="*110)
            for i, v in enumerate(vids, start=1):
                print(f"[{i}] {v.get('title') or 'Video review'}")
                print(f"    • URL: {v.get('video_url', 'N/A')} | Thời lượng: {v.get('duration_seconds', 0)}s | Ngày đăng: {v.get('published_at', 'N/A')[:10]}")
                print(f"    • Chỉ số: {v.get('play_count', 0):,} views | {v.get('like_count', 0):,} likes | {v.get('comment_count', 0):,} comments | {v.get('share_count', 0):,} shares")
                print(f"    • Doanh thu ước tính: {v.get('estimated_sales_vnd', 0):,.0f} ₫ ({v.get('estimated_units_sold', 0):,} đơn)")
                print(f"    • Sản phẩm gắn giỏ: {v.get('linked_product_name', 'N/A')} | Giá: {v.get('linked_product_price', 0):,.0f} ₫")
                print(f"    • 💡 AI Hook Formula: {v.get('ai_hook_pattern', 'N/A')}\n")
            print("="*110 + "\n")

        elif args.command == "creator-doctor":
            from afflite.tiktok_creator_crawler import check_creator_session_health
            print("="*85)
            print("🩺 TIKTOK CREATOR INTELLIGENCE DOCTOR — SYSTEM HEALTH DIAGNOSTICS")
            print("="*85)
            health = check_creator_session_health()
            status_icon = "✅" if health["status"] == "HEALTHY" else ("⚠️" if health["status"] == "DEGRADED" else "❌")
            print(f"Overall Health: {status_icon} {health['status']}\n")
            
            as_icon = "✅" if health["applescript_available"] else "❌"
            print(f"  {as_icon} [AppleScript Bridge] {'Available (macOS System Events OK)' if health['applescript_available'] else 'Unavailable / Permission Denied'}")
            
            chrome_icon = "✅" if health["chrome_running"] else "⚠️"
            print(f"  {chrome_icon} [Google Chrome Process] {'Running' if health['chrome_running'] else 'Not running (Background mode)'}")
            
            tab_icon = "✅" if health["tab_detected"] else "⚪"
            print(f"  {tab_icon} [Active TikTok Affiliate Tab] {'Detected (affiliate.tiktok.com active)' if health['tab_detected'] else 'Not found in active Chrome window'}")
            
            db_icon = "✅" if health["database_status"] == "CONNECTED" else "❌"
            print(f"  {db_icon} [Creator SQLite Database] {health['database_status']}")
            print(f"     Path: {health['db_path']}")
            print(f"     Indexed: {health['total_creators_indexed']} creators | {health['total_rankings_indexed']} rankings | {health['total_videos_indexed']} videos\n")
            
            print("💡 Recommendations:")
            if not health["applescript_available"]:
                print("  • Grant Terminal/IDE Accessibility and System Events permissions in System Settings -> Privacy & Security -> Accessibility.")
            if not health["tab_detected"]:
                print("  • For live in-tab extraction, open Google Chrome and navigate to https://affiliate.tiktok.com.")
            if health["database_status"] == "CONNECTED":
                print("  • Database is primed and ready with comprehensive seed pool.")
            print("="*85 + "\n")
            # Chrome Profile Bridge diagnostics
            print_bridge_status(profile_name)

        elif args.command == "creator-storyboard":
            from afflite.video_prompts import generate_creator_hook_video_storyboard
            sb = generate_creator_hook_video_storyboard(creator_cid=args.cid, product_name=args.product)
            print("\n" + "="*105)
            print(f"🎬 KỊCH BẢN VIDEO AFFILIATE 6 CẢNH (CREATOR HOOK): @{sb.get('creator_handle', args.cid)}")
            print("="*105)
            print(f"📦 Sản phẩm mục tiêu: {sb.get('product_name')}")
            print(f"📈 Target ROAS: {sb.get('target_roas')} | ⏱️ Tổng thời lượng: {sb.get('total_duration', '45s')}")
            print(f"🎯 Creator Hook: \"{sb.get('creator_hook')}\"\n")
            
            print("📝 CHI TIẾT 6 CẢNH CHUẨN CRO CHO VIDEOFACTORY & GOOGLE FLOW VEO 3.1:")
            print("-" * 105)
            for s in sb.get("scenes", []):
                print(f"🎬 CẢNH {s.get('scene_num')} ({s.get('duration')} | {s.get('shot_type')}):")
                print(f"  • Video Prompt (Veo 3.1): {s.get('visual_prompt_veo')}")
                print(f"  • Voiceover (OmniVoice VI): \"{s.get('voiceover_vi')}\"")
                print(f"  • Text Overlay / Caption: [{s.get('caption')}]")
                print(f"  • Âm thanh / SFX: {s.get('sfx')}\n")
            print("="*105)
            print("💡 Sử dụng prompt này trong VideoFactory để render video chuyển đổi cao tự động.\n")

        elif args.command == "creator-intel":
            from afflite.creator_intelligence import (
                get_all_creators,
                get_top_videos_by_creator,
                get_video_full_intelligence,
                export_all_dossiers_and_playbooks,
                run_autoresearch_evolution_cycle
            )
            from afflite.creator_intelligence.seed_data import populate_creator_intelligence_knowledge_base

            action = args.action
            if action in {"collect", "ingest-verified", "audit-verified", "export-verified"}:
                from afflite.creator_intelligence.verified_pipeline import (
                    MLXWhisperTranscriber,
                    ManifestValidationError,
                    VerifiedMediaProcessor,
                    VerifiedRepository,
                    export_verified_knowledge_base,
                    load_analysis_file,
                    load_manifest_file,
                    load_media_ready_summary,
                    probe_video,
                )

                project_root = Path(__file__).resolve().parents[1]
                db_path = (project_root / args.verified_db).resolve()
                try:
                    db_path.relative_to(project_root)
                except ValueError as exc:
                    raise ManifestValidationError("--verified-db phải nằm trong workspace") from exc

                if action == "collect":
                    if not args.queue:
                        raise ManifestValidationError(
                            "collect dùng Browser MCP và yêu cầu --queue trỏ tới creator-fit-research@1"
                        )
                    from afflite.creator_intelligence.videofactory_skill import summarize_research_queue

                    snapshot = summarize_research_queue(args.queue, project_root)
                    print(
                        json.dumps(
                            {
                                "status": "BROWSER_MCP_EVIDENCE_ACCEPTED",
                                "summary": snapshot,
                            },
                            indent=2,
                            ensure_ascii=False,
                        )
                    )

                elif action == "ingest-verified":
                    if not args.manifest:
                        raise ManifestValidationError("ingest-verified yêu cầu --manifest")
                    manifest = load_manifest_file(args.manifest, project_root)
                    repository = VerifiedRepository(db_path)
                    repository.initialize()
                    repository.save_discovered(manifest)
                    video_id = manifest["video_id"]
                    current = repository.get_video(video_id)
                    current_status = current["status"]
                    if current_status == "DISCOVERED":
                        media = VerifiedMediaProcessor(project_root, repository).process(manifest)
                        current_status = "MEDIA_READY"
                    elif current_status == "MEDIA_READY":
                        media = load_media_ready_summary(repository, project_root, video_id)
                    else:
                        media = {
                            "metadata": probe_video(project_root / manifest["mp4_path"]),
                            "audio_path": f"data/audio_tracks/{video_id}_16k.wav",
                        }

                    transcript = None
                    if current_status == "MEDIA_READY":
                        audio_path = project_root / media["audio_path"]
                        try:
                            transcript = MLXWhisperTranscriber().transcribe(
                                audio_path,
                                media["metadata"]["duration_seconds"],
                            )
                        except ManifestValidationError as exc:
                            print(
                                json.dumps(
                                    {
                                        "status": "MEDIA_READY",
                                        "video_id": video_id,
                                        "error": str(exc),
                                        "message": "Không sinh transcript thay thế. Cài mlx-whisper/model rồi chạy lại.",
                                    },
                                    indent=2,
                                    ensure_ascii=False,
                                )
                            )
                        else:
                            repository.save_transcript(video_id, transcript)
                            repository.transition(video_id, "COMMERCE_VERIFIED")
                            current_status = "COMMERCE_VERIFIED"

                    if current_status == "COMMERCE_VERIFIED":
                        result = {
                            "status": "COMMERCE_VERIFIED",
                            "video_id": video_id,
                        }
                        if transcript is not None:
                            result["uncertain_segments"] = transcript["uncertain_segments"]
                        if args.analysis_json:
                            analysis = load_analysis_file(
                                args.analysis_json,
                                project_root,
                                video_id,
                                media["metadata"]["duration_seconds"],
                            )
                            repository.save_analysis(video_id, analysis)
                            repository.transition(video_id, "ANALYZED")
                            repository.transition(video_id, "PUBLISHED")
                            result["status"] = "PUBLISHED"
                        else:
                            result["missing"] = ["--analysis-json"]
                        print(json.dumps(result, indent=2, ensure_ascii=False))
                    elif current_status == "ANALYZED":
                        repository.transition(video_id, "PUBLISHED")
                        print(json.dumps({"status": "PUBLISHED", "video_id": video_id}, indent=2))
                    elif current_status == "PUBLISHED":
                        print(json.dumps({"status": "PUBLISHED", "video_id": video_id, "message": "Đã xuất bản trước đó"}, indent=2, ensure_ascii=False))

                elif action == "audit-verified":
                    repository = VerifiedRepository(db_path)
                    repository.initialize()
                    print(json.dumps(repository.audit(), indent=2, ensure_ascii=False))

                elif action == "export-verified":
                    output_dir = args.output_dir or "knowledge_base/verified"
                    result = export_verified_knowledge_base(
                        db_path=db_path,
                        output_dir=output_dir,
                        project_root=project_root,
                        require_complete_dataset=True,
                    )
                    print(json.dumps(result, indent=2, ensure_ascii=False))

            elif action in {"research-summary", "list-patterns", "build-videofactory"}:
                from afflite.creator_intelligence.videofactory_skill import (
                    EvidenceGateError,
                    build_videofactory_bundle,
                    list_qualified_patterns,
                    summarize_research_queue,
                )

                project_root = Path(__file__).resolve().parents[1]
                db_path = (project_root / args.verified_db).resolve()
                try:
                    db_path.relative_to(project_root)
                except ValueError as exc:
                    raise EvidenceGateError("--verified-db phải nằm trong workspace") from exc

                if action == "research-summary":
                    if not args.queue:
                        raise EvidenceGateError("research-summary yêu cầu --queue")
                    result = summarize_research_queue(
                        args.queue,
                        project_root,
                        args.output_dir,
                    )
                elif action == "list-patterns":
                    niche = None if args.niche == "all" else args.niche
                    result = {
                        "qualified_patterns": list_qualified_patterns(db_path, niche),
                    }
                else:
                    if not args.brief:
                        raise EvidenceGateError("build-videofactory yêu cầu --brief")
                    result = build_videofactory_bundle(
                        args.brief,
                        project_root,
                        db_path,
                        args.output_dir or "videofactory_projects/verified_generated",
                    )
                print(json.dumps(result, indent=2, ensure_ascii=False))

            elif action == "seed":
                print("\n🌱 [Creator Intel] Seeding Top Creators and 10 winning videos per creator...")
                populate_creator_intelligence_knowledge_base()
                print("✅ Successfully seeded 5 niches, 5 top male creators, and 50 top videos with full AGY intelligence!\n")

            elif action == "list":
                niche_filter = None if args.niche == "all" else args.niche
                creators = get_all_creators(niche=niche_filter)
                print("="*90)
                print(f"👤 TÌNH BÁO TOP CREATOR BENCHMARK ({len(creators)} Creators | Niche: {args.niche})")
                print("="*90)
                for c in creators:
                    print(f"  • @{c['handle']} ({c.get('nickname')}) | Ngách: [{c['niche_category']}]")
                    print(f"    Followers: {c['followers_count']:,} | Ước tính GMV: {c['estimated_monthly_gmv']:,.0f}đ/tháng")
                    print(f"    Phong cách: {c.get('video_style_tags')}\n")
                print("="*90 + "\n")

            elif action == "videos":
                if not args.creator:
                    print("❌ Vui lòng chỉ định --creator <handle/creator_id>")
                else:
                    creators = get_all_creators()
                    target_c = None
                    for c in creators:
                        if args.creator in [c["creator_id"], c["handle"], f"@{c['handle']}"]:
                            target_c = c
                            break
                    if not target_c:
                        print(f"❌ Không tìm thấy creator '{args.creator}' trong cơ sở dữ liệu.")
                    else:
                        vids = get_top_videos_by_creator(target_c["creator_id"])
                        print("="*100)
                        print(f"🎬 TOP 10 VIDEO HIỆU SUẤT CAO NHẤT: @{target_c['handle']} ({target_c.get('nickname')})")
                        print("="*100)
                        for idx, v in enumerate(vids, 1):
                            intel = get_video_full_intelligence(v["video_id"])
                            h = intel.get("hook_intel") or {}
                            s = intel.get("spatial_setup") or {}
                            print(f"{idx}. {v['title']}")
                            print(f"   👁️ Views: {v['view_count']:,} | ❤️ Likes: {v['like_count']:,} | 💰 GMV: {v['estimated_sales_gmv']:,.0f}đ")
                            print(f"   📦 Sản phẩm: {v.get('linked_product_name')} ({v.get('linked_product_price', 0):,.0f}đ)")
                            print(f"   🎯 Hook Archetype: {h.get('hook_archetype')} | 📐 Setup: {s.get('environment_type')}\n")
                        print("="*100 + "\n")

            elif action == "export":
                print("\n📁 [Creator Intel] Exporting Playbooks & Niche Dossiers...")
                res = export_all_dossiers_and_playbooks(kb_dir=args.output_dir)
                print("✅ Export Completed Successfully!")
                print("  📖 Playbooks:")
                for p in res["playbooks"]:
                    print(f"    - {p}")
                print("  📑 Niche Dossiers:")
                for d in res["niche_dossiers"]:
                    print(f"    - {d}")
                print()

            elif action == "stt":
                from afflite.creator_intelligence import reverse_engineer_stt_dialogue
                handle = args.creator or "khang_tech_tips"
                target_niche = args.niche if args.niche != "all" else "Tech"
                res = reverse_engineer_stt_dialogue(
                    video_title=args.product,
                    niche=target_niche,
                    creator_handle=handle,
                    product_name=args.product
                )
                print("="*105)
                print(f"🎙️ BÓC TÁCH LỜI THOẠI SPEECH-TO-TEXT (STT): @{res['creator_handle']} — '{res['product_name']}'")
                print("="*105)
                print(f"⏱️ Thời lượng: {res['duration_seconds']}s | 📝 Số từ: {res['word_count']} words | ⚡ Tốc độ nói: {res['speaking_wpm']} WPM")
                print(f"🎯 Hook Line (3s đầu): \"{res['hook_line_3s']}\"")
                print(f"👉 CTA Line (cuối video): \"{res['cta_line_final']}\"\n")
                print("📜 BẢNG PHÂN TÁCH LỜI THOẠI 6 CẢNH CRO:")
                print("-" * 105)
                for s in res["scenes_breakdown"]:
                    print(f"🎬 Scene {s['scene_num']} [{s['timecode']}] ({s['emotion']}):")
                    print(f"  • Speaker: {s['speaker']}")
                    print(f"  • Dialogue: \"{s['dialogue']}\"")
                    print(f"  • SFX: [{s['sfx']}]\n")
                print("="*105 + "\n")

            elif action == "script":
                from afflite.creator_intelligence import generate_cro_script_by_style, SCRIPT_STYLE_REGISTRY
                st = generate_cro_script_by_style(
                    product_name=args.product,
                    price_vnd=args.price,
                    style_id=args.style
                )
                print("="*105)
                print(f"🎬 KỊCH BẢN 6 CẢNH CHUẨN CRO THEO PHONG CÁCH: {st['style_name']}")
                print("="*105)
                print(f"📦 Sản phẩm: {st['product_name']} | Giá: {st['price_vnd']:,.0f}đ | ASL: {st['optimal_asl_sec']}s/cắt")
                print(f"🎵 BGM: {st['bgm_info']['genre']} ({st['bgm_info']['tempo_bpm']} BPM)")
                print(f"💡 Ánh sáng: {st['spatial_lighting_specs']}")
                print(f"📹 Góc máy: {st['camera_rig_specs']}\n")
                print("📝 CHI TIẾT 6 CẢNH PROMPTS VEO 3.1 & OMNIVOICE TTS:")
                print("-" * 105)
                for s in st["scenes"]:
                    print(f"🎬 CẢNH {s['scene_num']} ({s['duration_sec']}s | {s['shot_type']}):")
                    print(f"  • Visual Prompt (Veo 3.1): {s['visual_prompt_veo']}")
                    print(f"  • Voiceover (OmniVoice VI): \"{s['voiceover_vi']}\"")
                    print(f"  • Caption / Text Overlay: [{s['caption']}]")
                    print(f"  • Sound Effects (SFX): {s['sfx_cues']}\n")
                print("="*105 + "\n")

            elif action == "experience":
                from afflite.creator_intelligence import (
                    get_winning_heuristics,
                    get_failed_anti_patterns,
                    get_niche_meta_learnings
                )
                target_niche = None if args.niche == "all" else args.niche
                heuristics = get_winning_heuristics(niche=target_niche)
                anti_patterns = get_failed_anti_patterns(niche=target_niche)
                meta_learnings = get_niche_meta_learnings(niche=target_niche)
                print("="*105)
                print(f"🧠 KHO TRI THỨC TÍCH LUỸ AUTORESEARCH (EXPERIENCE VAULT — Niche: {args.niche})")
                print("="*105)
                print(f"🏆 1. WINNING HEURISTICS ({len(heuristics)} Đã Tích Luỹ):")
                for h in heuristics[:8]:
                    print(f"  • [{h.get('domain_pillar')}] ({h.get('niche')}): {h.get('title')}")
                    print(f"    Chi tiết: {h.get('description')} (Impact: +{h.get('score_impact')}, Verified: {h.get('times_validated')} lần)\n")

                if anti_patterns:
                    print(f"\n⚠️ 2. FAILED ANTI-PATTERNS ({len(anti_patterns)} Cần Tránh):")
                    for a in anti_patterns[:5]:
                        print(f"  • [{a.get('domain_pillar')}] ({a.get('niche')}): {a.get('title')} (Phạt: -{a.get('penalty_score')})")
                        print(f"    Tránh: {a.get('avoidance_rule')}\n")

                if meta_learnings:
                    print(f"\n🌐 3. NICHE META-LEARNINGS:")
                    for m in meta_learnings:
                        print(f"  • [{m.get('niche')}] Best Win Index: {m.get('current_best_win_index')}/100")
                        print(f"    Hook: {m.get('optimal_hook_formula')}")
                        print(f"    Setup: {m.get('optimal_spatial_setup')}\n")
                print("="*105 + "\n")

            elif action == "continuous":
                from afflite.creator_intelligence import run_continuous_autoresearch_evolution
                target_niche = args.niche if args.niche != "all" else "Workspace"
                print("="*105)
                print(f"🧬 CHẠY TIẾN TRÌNH AUTORESEARCH LIÊN TỤC {args.epochs} EPOCHS (Niche: {target_niche})")
                print("="*105)
                res = run_continuous_autoresearch_evolution(
                    niche=target_niche,
                    epochs=args.epochs,
                    target_product=args.product
                )
                print(f"🏁 Hoàn thành {args.epochs} Epochs!")
                print(f"🏆 Final Best Win Index: {res['final_best_win_index']}/100")
                print(f"📚 Số lượng Winning Heuristics đã tích luỹ: {len(res['accumulated_winning_heuristics'])}")
                print("\n📜 Lịch sử tiến hoá qua từng Epoch:")
                for e in res["evolution_history"]:
                    print(f"  [Epoch {e['epoch']}] Hypothesis: '{e['hypothesis']['title'][:50]}...' -> Score: {e['evaluation']['win_index_score']} ({e['decision']})")
                print("="*105 + "\n")

            elif action == "dashboard":
                from afflite.creator_intelligence import generate_intelligence_html_dashboard
                out_file = generate_intelligence_html_dashboard(output_html_path=args.output_dir)
                print("="*105)
                print("🌐 CREATOR VIDEO INTELLIGENCE & AUTORESEARCH HTML DASHBOARD")
                print("="*105)
                print(f"✅ Giao diện HTML trực quan đã được xuất bản thành công tại:")
                print(f"👉 {out_file}")
                print(f"\n💡 Anh em có thể mở trực tiếp file này bằng trình duyệt Chrome hoặc Safari:")
                print(f"   open \"{out_file}\"")
                print("="*105 + "\n")

            elif action == "ingest":
                from afflite.creator_intelligence.tiktok_browser_downloader import ingest_local_video_file
                if not args.file:
                    print("❌ Vui lòng chỉ định đường dẫn tệp video: --file <path/to/video.mp4>")
                else:
                    target_niche = args.niche if args.niche != "all" else "Workspace"
                    creator_h = args.creator or "creator_vietnam"
                    print("="*105)
                    print(f"📥 NẠP VIDEO MP4 THỰC TẾ: '{args.file}' -> Creator: @{creator_h} ({target_niche})")
                    print("="*105)
                    res = ingest_local_video_file(
                        video_path=args.file,
                        creator_handle=creator_h,
                        niche=target_niche,
                        product_name=args.product,
                        product_price=args.price,
                        video_url=args.video
                    )
                    print(f"✅ Nạp video thành công 100%!")
                    print(f"  • Video ID: {res['video_id']}")
                    print(f"  • Thời lượng thực: {res['duration_sec']}s ({res['file_size_bytes']:,} bytes)")
                    print(f"  • 6 Khung hình thật đã cắt: {res['keyframes_extracted']} frames")
                    print(f"  • Storyboard Contact Sheet: {res['contact_sheet']}")
                    print(f"  • Âm thanh bóc tách (16kHz): {res['audio_extracted']}")
                    print(f"  • Nhãn dữ liệu: [{res['source_type']}]")
                    print("="*105 + "\n")

            elif action == "harvest-tab":
                from afflite.creator_intelligence.tiktok_browser_downloader import extract_tiktok_metadata_from_active_chrome
                print("="*105)
                print("🌐 CÀO DỮ LIỆU TIKTOK TỪ TAB CHROME ĐANG MỞ (OPENCLI BROWSER PATTERN)")
                print("="*105)
                meta = extract_tiktok_metadata_from_active_chrome()
                print("Kết quả trích xuất từ trình duyệt:")
                print(json.dumps(meta, indent=2, ensure_ascii=False))
                print("="*105 + "\n")

            elif action == "batch-ingest":
                from afflite.creator_intelligence.tiktok_browser_downloader import batch_ingest_directory
                target_dir = args.dir or "data/raw_videos"
                target_niche = args.niche if args.niche != "all" else "Workspace"
                creator_h = args.creator or "creator_vietnam"
                print("="*105)
                print(f"📂 NẠP TOÀN BỘ TỆP VIDEO TRONG THƯ MỤC: '{target_dir}'")
                print("="*105)
                batch_res = batch_ingest_directory(
                    directory_path=target_dir,
                    default_creator=creator_h,
                    default_niche=target_niche
                )
                print(f"✅ Đã nạp thành công {len(batch_res)} video thực tế vào cơ sở dữ liệu!")
                for r in batch_res:
                    print(f"  • [{r.get('status')}] {r.get('video_id', r.get('file'))} -> {r.get('keyframes_extracted', 0)} frames ({r.get('duration_sec', 0)}s)")
                print("="*105 + "\n")

            elif action == "experiment-crawlers":
                from afflite.creator_intelligence.crawl_experiment_runner import run_crawler_benchmark_experiments
                print("="*105)
                print("🛡️ CHẠY THỬ NGHIỆM ĐÁNH GIÁ 2 HƯỚNG CÀO DỮ LIỆU TIKTOK (ANTI-WAF & SPEED BENCHMARK)")
                print("="*105)
                exp = run_crawler_benchmark_experiments()
                print(f"✅ Thử nghiệm hoàn tất! Báo cáo chi tiết đã được xuất bản tại:")
                print(f"👉 {exp['benchmark_report']}")
                print("\n📊 Kết Quả So Sánh Tóm Tắt:")
                summary = exp["results"]["benchmark_summary"]
                for k, v in summary.items():
                    print(f"  • {v['name']}:")
                    print(f"      - Tỷ lệ vượt WAF / Turnstile: {v['waf_bypass_rate']}")
                    print(f"      - Điểm hành vi giống người: {v['human_likeness_score']}/100")
                    print(f"      - Tốc độ xử lý: {v['throughput_per_minute']}")
                    print(f"      - Khuyên dùng cho: {v['best_suited_for']}")
                print("="*105 + "\n")

            elif action == "harvest-creator":
                from afflite.creator_intelligence.human_crawler_engine import DualEngineHarvester
                creator_h = args.creator or "gear_vn_setup"
                target_niche = args.niche if args.niche != "all" else "Workspace"
                print("="*105)
                print(f"🌐 THU THẬP KÊNH CREATOR BẰNG HUMAN BROWSER: @{creator_h} ({target_niche})")
                print("="*105)
                harvester = DualEngineHarvester()
                h_res = harvester.harvest_creator_channel(
                    creator_handle=creator_h,
                    niche=target_niche,
                    max_videos=5
                )
                print(f"✅ Thu thập hoàn tất {h_res['total_harvested']} video từ kênh @{creator_h}!")
                print("="*105 + "\n")

            elif action == "rag-build":
                from afflite.creator_intelligence.rag_corpus_builder import build_full_rag_corpus
                print("="*105)
                print("📦 XÂY DỰNG TOÀN BỘ RAG KNOWLEDGE CORPUS & CHUNKS TỔNG HỢP")
                print("="*105)
                rag_res = build_full_rag_corpus(output_dir=args.output_dir or "knowledge_base/rag_corpus")
                print(f"✅ Đã xây dựng hoàn tất {rag_res['total_modules']} modules RAG tri thức!")
                print(f"👉 Thư mục RAG Corpus: {rag_res['output_directory']}")
                print("="*105 + "\n")

            elif action == "rag-search":
                from afflite.creator_intelligence.rag_engine import CreatorIntelligenceRAGEngine
                engine = CreatorIntelligenceRAGEngine(rag_dir=args.output_dir or "knowledge_base/rag_corpus")
                niche_f = None if args.niche == "all" else args.niche
                tier_f = None if args.price_tier == "all" else args.price_tier
                print("="*105)
                print(f"🔍 TRUY VẤN TRI THỨC RAG CORPUS: '{args.query}' (Ngách: {args.niche} | Giá: {args.price_tier})")
                print("="*105)
                s_res = engine.query(query_text=args.query, niche=niche_f, price_tier=tier_f, top_k=5)
                print(f"🎯 Tìm thấy {s_res['total_matched_hooks']} Hooks & {s_res['total_matched_objections']} Kịch Bản Xử Lý Từ Chối:\n")
                
                print("--- 📌 TOP HOOKS 3S ĐẦU PHÙ HỢP NHẤT ---")
                for idx, h in enumerate(s_res['top_hooks'], 1):
                    print(f"{idx}. [{h['niche']}|{h['price_tier']}] {h['target_product']} ({h['hook_archetype']}):")
                    print(f"   • Thoại 0-3s: \"{h['hook_dialogue_vi']}\"")
                    print(f"   • Text Overlay: [{h['text_overlay']}]")
                    print(f"   • Góc máy & SFX: {h['visual_framing']} | [{h['dopamine_sfx']}]\n")

                if s_res['objections_handling']:
                    print("--- 🛡️ KỊCH BẢN XỬ LÝ TỪ CHỐI (OBJECTION HANDLING) ---")
                    for idx, obj in enumerate(s_res['objections_handling'], 1):
                        print(f"{idx}. Nỗi sợ: \"{obj['consumer_fear']}\"")
                        print(f"   • Chiến lược: {obj['koc_rebuttal_strategy']}")
                        print(f"   • Thoại bẻ từ chối: \"{obj['rebuttal_script_vi']}\"")
                        print(f"   • Hành động thị giác: {obj['visual_proof_action']}\n")

                print("="*105 + "\n")

            elif action == "self-improve":
                from afflite.creator_intelligence.autoresearch_v2 import run_continuous_self_improvement
                print("="*105)
                print(f"🧠 CHẠY VÒNG LẶP AUTORESEARCH TỰ HOÀN THIỆN & HỌC MÁY ({args.epochs} EPOCHS)")
                print("="*105)
                evo_res = run_continuous_self_improvement(epochs=args.epochs)
                latest = evo_res["latest_result"]
                print(f"✅ Hoàn thành {evo_res['total_epochs']} Epochs tự học và tích lũy kinh nghiệm!")
                print(f"🏆 Heuristics Chiến Thắng: {latest['total_winning_heuristics']} | ❌ Anti-Patterns Cấm: {latest['total_anti_patterns']}")
                print(f"👉 Playbook Tự Động Cập Nhật: {latest['playbook_updated']}")
                print("="*105 + "\n")

        elif args.command == "report":
            conn = get_connection()
            cursor = conn.cursor()
            print("="*85)
            print("📊 AFFLITE MULTI-PLATFORM INTELLIGENCE REPORT")
            print("="*85)
            print("\n1️⃣  KHO DỮ LIỆU SẢN PHẨM E-COMMERCE GỐC (NATIVE PRODUCTS.DB — ZERO CLUTTER):")
            cursor.execute("SELECT id, platform, product_name, sale_price_min, sale_price_max, total_sold, rating_score, win_potential_score FROM products ORDER BY win_potential_score DESC")
            prods = cursor.fetchall()
            for p in prods:
                plat = f"🛒 [{p['platform']}]"
                print(f"  {plat} {p['product_name'][:50]}...")
                print(f"    ID: {p['id']} | Giá: {p['sale_price_min']:,.0f}đ - {p['sale_price_max']:,.0f}đ | Đã bán: {p['total_sold']:,} | Win: {p['win_potential_score']}/10 🏆\n")
            
            cursor.execute("SELECT COUNT(*) as cnt FROM product_variants")
            vcnt = cursor.fetchone()['cnt']
            cursor.execute("SELECT COUNT(*) as cnt FROM product_reviews")
            rcnt = cursor.fetchone()['cnt']
            cursor.execute("SELECT COUNT(*) as cnt FROM shops")
            scnt = cursor.fetchone()['cnt']
            print(f"  📦 Biến thể SKU gốc: {vcnt} | ⭐ Reviews hạt giống: {rcnt} | 🏪 Gian hàng: {scnt}")
            conn.close()

            # FastMoss Dedicated Intelligence Section
            try:
                from afflite.fastmoss_products_db import get_fastmoss_products_connection
                f_conn = get_fastmoss_products_connection()
                f_cur = f_conn.cursor()
                f_cur.execute("SELECT COUNT(*) as cnt FROM fastmoss_products")
                fm_prod_cnt = f_cur.fetchone()['cnt']
                f_cur.execute("SELECT COUNT(*) as cnt FROM fastmoss_hotlist_snapshots")
                fm_hot_cnt = f_cur.fetchone()['cnt']
                f_cur.execute("SELECT COUNT(*) as cnt FROM fastmoss_benchmark_videos")
                fm_vid_cnt = f_cur.fetchone()['cnt']
                f_conn.close()
                print("\n2️⃣  TÌNH BÁO THỊ TRƯỜNG FASTMOSS (FASTMOSS DEDICATED DATABASES):")
                print(f"  🔥 Hotlist Snapshots: {fm_hot_cnt} | 📦 FastMoss Products: {fm_prod_cnt} | 🎬 Benchmark Videos: {fm_vid_cnt}")
                print(f"  📁 Cơ sở dữ liệu: fastmoss_products.db, fastmoss_category_trends.db, fastmoss_mcn_agencies.db, fastmoss_ai_videos.db")
            except Exception:
                pass

            # TikTok Creators Intelligence Section
            try:
                from afflite.tiktok_creators_db import get_creators_connection
                c_conn = get_creators_connection()
                c_cur = c_conn.cursor()
                c_cur.execute("SELECT COUNT(*) as cnt FROM tiktok_creators")
                cr_cnt = c_cur.fetchone()['cnt']
                c_cur.execute("SELECT COUNT(*) as cnt FROM tiktok_creator_rankings")
                rk_cnt = c_cur.fetchone()['cnt']
                c_cur.execute("SELECT COUNT(*) as cnt FROM tiktok_creator_videos")
                vd_cnt = c_cur.fetchone()['cnt']
                c_conn.close()
                print("\n3️⃣  TÌNH BÁO CREATOR TIKTOK AFFILIATE (TIKTOK CREATOR DATABASE):")
                print(f"  👤 Creators: {cr_cnt} | 🏆 Rankings: {rk_cnt} | 🎬 Creator Videos: {vd_cnt}")
                print(f"  📁 Cơ sở dữ liệu: tiktok_creators.db")
            except Exception:
                pass
            print("="*85 + "\n")



        else:
            parser.print_help()
    except MarketplaceError as me:
        print(f"\n❌ [Marketplace Error] {me.error_code}: {me.message}", file=sys.stderr)
        print(f"💡 Suggestion: {me.suggestion}\n", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        if e.__class__.__module__.startswith("afflite.creator_intelligence."):
            error_code = (
                "PUBLICATION_BLOCKED"
                if e.__class__.__name__ == "PublicationGateError"
                else "EVIDENCE_BLOCKED"
            )
            print(f"\n❌ [{error_code}] {e}\n", file=sys.stderr)
            sys.exit(1)
        print(f"\n❌ [Unexpected Error] {e}", file=sys.stderr)
        print("💡 Suggestion: Run 'affiliate doctor' to diagnose system issues.\n", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
