#!/usr/bin/env python3
"""
FastMoss Trending & Hotlist Products Crawler & Visual Intelligence Reporter
"""
import sys, os
import argparse
import json

sys.path.insert(0, "/Volumes/Agency/Products")
from afflite.hotlist_crawler import crawl_fastmoss_hotlist, query_hotlist_products

def main():
    parser = argparse.ArgumentParser(description="FastMoss Hotlist Trending Products Crawler")
    parser.add_argument("--region", default="VN", help="Country code (default: VN)")
    parser.add_argument("--pages", default="10", help="Number of pages (default: 10)")
    parser.add_argument("--sort", choices=["rank", "sales"], default="rank", help="Sort criteria")
    parser.add_argument("--limit", type=int, default=15, help="Number of products to display")
    parser.add_argument("--report-only", action="store_true", help="Only view latest hotlist without crawling")
    args = parser.parse_args()

    max_p = 10 if args.pages == "all" else int(args.pages)

    if not args.report_only:
        res = crawl_fastmoss_hotlist(region=args.region, max_pages=max_p)
        if res["status"] != "success":
            print(f"❌ Crawl Error: {res.get('message')}")
            sys.exit(1)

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
    print("💡 Khai thác sản xuất video affiliate:")
    print("  • Thẩm định chi tiết: 'afflite validate <tên_sản_phẩm>'")
    print("  • Tạo video 6 cảnh VideoFactory: 'afflite make-video <tên_sản_phẩm>'")
    print(f"📁 Dữ liệu lưu tại: /Volumes/Agency/Products/data/fastmoss_products.db\n")

if __name__ == "__main__":
    main()
