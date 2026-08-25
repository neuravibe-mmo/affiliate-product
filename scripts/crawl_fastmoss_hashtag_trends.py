#!/usr/bin/env python3
"""
Standalone Runner & Visual Reporter for FastMoss Hashtag & Topic Trends
"""
import sys, os
import argparse
import json

sys.path.insert(0, "/Volumes/Agency/Products")
from afflite.hashtag_trends_crawler import crawl_fastmoss_hashtag_trends, query_hashtag_trends
from afflite.category_trends_db import get_trends_connection

def main():
    parser = argparse.ArgumentParser(description="FastMoss Hashtag / Topic Trends Crawler & Intelligence Analyzer")
    parser.add_argument("--region", default="VN", help="Country/Region code (default: VN)")
    parser.add_argument("--pages", default="3", help="Number of pages or 'all' (default: 3)")
    parser.add_argument("--report-only", action="store_true", help="Only view latest hashtag trends without crawling")
    args = parser.parse_args()

    max_p = 50 if args.pages == "all" else int(args.pages)

    if not args.report_only:
        res = crawl_fastmoss_hashtag_trends(region=args.region, max_pages=max_p)
        if res["status"] != "success":
            print(f"❌ Crawl Error: {res.get('message')}")
            sys.exit(1)

    print("\n" + "="*85)
    print(f"🏷️ TOP HASHTAG & TOPIC XU HƯỚNG TIKTOK SHOP ({args.region.upper()}) — FASTMOSS INSIGHTS")
    print("="*85)

    conn = get_trends_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT latest_rank, tag_name, category_industry, growth_status, latest_heat_index, latest_video_count, latest_views
    FROM hashtag_trend_analytics
    ORDER BY latest_rank ASC
    LIMIT 10
    """)
    rows = cursor.fetchall()
    
    print(f"{'HẠNG':<6} | {'THẺ HASHTAG':<24} | {'NGÀNH HÀNG':<32} | {'TRẠNG THÁI':<15} | {'LƯỢT XEM':<12}")
    print("-" * 85)
    for r in rows:
        badge = "🔥 BÙNG NỔ" if r['growth_status'] == 'EXPLODING' else ("⚡ TĂNG MẠNH" if r['growth_status'] == 'HIGH_GROWTH' else ("✨ MỚI" if r['growth_status'] == 'NEW_ENTRY' else "ỔN ĐỊNH"))
        print(f"#{r['latest_rank']:<5} | {r['tag_name'][:22]:<24} | {r['category_industry'][:30]:<32} | {badge:<15} | {r['latest_views']:<12,}")

    print("="*85)
    print("💡 Gợi ý làm Video AI:")
    print("  • Gắn đồng thời Top 3 thẻ (#ReviewCongNghe, #SetupGocLamViec, #TikTokShopAffiliate) để tối ưu đề xuất For You.")
    print(f"📁 Dữ liệu lưu tại: /Volumes/Agency/Products/data/fastmoss_category_trends.db\n")
    conn.close()

if __name__ == "__main__":
    main()
