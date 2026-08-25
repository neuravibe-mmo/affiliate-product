#!/usr/bin/env python3
"""
FastMoss Market Pulse (Bắt Nhịp Thị Trường & 4 Góc Phần Tư Ngành Hàng) Standalone Runner
"""
import sys, os
import argparse
import json

sys.path.insert(0, "/Volumes/Agency/Products")
from afflite.market_pulse_crawler import crawl_fastmoss_market_pulse, query_market_pulse

def main():
    parser = argparse.ArgumentParser(description="FastMoss Market Pulse & Category Quadrant Crawler")
    parser.add_argument("--tab", type=int, default=2, help="Tab ID (2 = Toàn bộ danh mục)")
    parser.add_argument("--pages", default="5", help="Number of pages (default: 5)")
    parser.add_argument("--region", default="VN", help="Country code (default: VN)")
    parser.add_argument("--quadrant", choices=["BLUE_OCEAN", "ESSENTIAL", "EMERGING", "MATURE"], help="Filter by Market Quadrant")
    parser.add_argument("--limit", type=int, default=15, help="Number of categories to display")
    parser.add_argument("--report-only", action="store_true", help="Only view latest pulse report without re-crawling")
    args = parser.parse_args()

    max_p = 5 if args.pages == "all" else int(args.pages)

    if not args.report_only:
        res = crawl_fastmoss_market_pulse(tab=args.tab, max_pages=max_p, region=args.region)
        if res["status"] != "success":
            print(f"❌ Crawl Error: {res.get('message')}")
            sys.exit(1)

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
    print("💡 Hướng dẫn chiến lược 4 góc phần tư:")
    print("  • 🟢 ĐẠI DƯƠNG XANH (Tăng trưởng cao, thị trường nhỏ): Cơ hội mở rộng lớn nhất cho KOC mới.")
    print("  • 🌟 THIẾT YẾU (Quy mô lớn, tăng trưởng cao): Ưu tiên hàng đầu cho thương hiệu lớn.")
    print(f"📁 Dữ liệu lưu tại: /Volumes/Agency/Products/data/fastmoss_category_trends.db\n")

if __name__ == "__main__":
    main()
