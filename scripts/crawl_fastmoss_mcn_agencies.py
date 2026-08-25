#!/usr/bin/env python3
"""
Standalone Runner & Visual Reporter for FastMoss TikTok MCN & Agency Leaderboard
"""
import sys, os
import argparse
import json

sys.path.insert(0, "/Volumes/Agency/Products")
from afflite.mcn_crawler import crawl_fastmoss_mcn_leaderboard, query_mcn_leaderboard
from afflite.mcn_db import get_mcn_connection

def main():
    parser = argparse.ArgumentParser(description="FastMoss MCN & Agency Leaderboard Crawler & Intelligence Analyzer")
    parser.add_argument("--region", default="VN", help="Country code (default: VN)")
    parser.add_argument("--pages", default="30", help="Number of pages (default: 30)")
    parser.add_argument("--sort", choices=["rank", "gmv"], default="rank", help="Sort order")
    parser.add_argument("--limit", type=int, default=15, help="Number of agencies to display")
    parser.add_argument("--report-only", action="store_true", help="Only view latest leaderboard without crawling")
    args = parser.parse_args()

    max_p = 30 if args.pages == "all" else int(args.pages)

    if not args.report_only:
        res = crawl_fastmoss_mcn_leaderboard(region=args.region, max_pages=max_p)
        if res["status"] != "success":
            print(f"❌ Crawl Error: {res.get('message')}")
            sys.exit(1)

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
    print("💡 Khai thác hợp tác MCN:")
    print("  • Các MCN Mega Tier 1 (DC Media, Melive, Vulaci, Yeah1) chiếm > 65% thị phần livestream bán hàng.")
    print("  • Tìm kiếm Agency: 'afflite mcn-search <tên_agency>'")
    print(f"📁 Dữ liệu lưu tại: /Volumes/Agency/Products/data/fastmoss_mcn_agencies.db\n")

if __name__ == "__main__":
    main()
