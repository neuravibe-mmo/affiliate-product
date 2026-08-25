#!/usr/bin/env python3
"""
FastMoss Top AI Videos Crawler, Pattern Analyzer & Offline Asset Manager
URL: https://www.fastmoss.com/vi/media-source/top-ai-videos?page=1&pagesize=12&rank_type=2
"""
import sys, os
import argparse
import json

sys.path.insert(0, "/Volumes/Agency/Products")
from afflite.ai_videos_crawler import (
    crawl_fastmoss_ai_videos,
    query_top_ai_videos,
    search_ai_videos_in_db,
    get_ai_video_pattern_prompt,
    CATEGORIES_TREE
)

def main():
    parser = argparse.ArgumentParser(description="FastMoss Top AI Videos Crawler & Pattern Intelligence")
    parser.add_argument("--category", default="all", help="Category ID (all, home_living, food_beverage, fashion_apparel, electronics_gadgets, beauty_personal_care, stationery_hobby)")
    parser.add_argument("--pages", default="10", help="Number of pages (default: 10 = 120 videos)")
    parser.add_argument("--rank-type", type=int, default=2, help="Rank type (2 = Doanh thu hàng đầu)")
    parser.add_argument("--sort", choices=["revenue", "roas", "sales"], default="revenue", help="Sort criteria")
    parser.add_argument("--limit", type=int, default=12, help="Number of AI videos to display")
    parser.add_argument("--download-thumbs", action="store_true", default=True, help="Download offline thumbnail images")
    parser.add_argument("--report-only", action="store_true", help="View latest crawled AI videos without re-crawling")
    parser.add_argument("--pattern", help="Inspect AI Script Pattern & VideoFactory Prompt for specific video ID")
    parser.add_argument("--search", help="Search AI videos by keyword")
    args = parser.parse_args()

    if args.pattern:
        pat = get_ai_video_pattern_prompt(args.pattern)
        if not pat:
            print(f"❌ Không tìm thấy video AI với ID '{args.pattern}' trong database.")
            sys.exit(1)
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
        return

    if args.search:
        rows = search_ai_videos_in_db(args.search, limit=args.limit)
        print("\n" + "="*115)
        print(f"🔍 KẾT QUẢ TÌM KIẾM VIDEO AI VỚI TỪ KHÓA: '{args.search}' ({len(rows)} video)")
        print("="*115)
    else:
        max_p = 10 if args.pages == "all" else int(args.pages)
        if not args.report_only:
            res = crawl_fastmoss_ai_videos(category=args.category, max_pages=max_p, rank_type=args.rank_type, download_thumbs=args.download_thumbs)
            if res["status"] != "success":
                print(f"❌ Crawl Error: {res.get('message')}")
                sys.exit(1)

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
    print("💡 Hướng dẫn khai thác & tự động tạo video tương tự:")
    print("  • Xem chi tiết kịch bản: 'python3 scripts/crawl_fastmoss_ai_videos.py --pattern <video_id>'")
    print("  • Tạo video 6 cảnh bằng AI: 'bin/afflite make-video <tên_sản_phẩm>'")
    print(f"📁 Dữ liệu SQLite độc lập tại: /Volumes/Agency/Products/data/fastmoss_ai_videos.db")
    print(f"🖼️ Thư mục ảnh offline tại: /Volumes/Agency/Products/data/thumbnails/ai_videos/\n")

if __name__ == "__main__":
    main()
