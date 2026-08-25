#!/usr/bin/env python3
"""
FastMoss Category Trends Query & Reporting CLI
Inspect top rising trends, market heat indexes, engagement metrics, and export SQL dumps.
"""
import sys
import os
import argparse
from typing import List, Dict, Any, Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from afflite.fastmoss_trends_db import (
    get_trends_db_connection,
    get_top_rising_categories,
    query_all_category_trends,
    export_trends_to_sql_dump,
    DEFAULT_TRENDS_DB_PATH
)

def format_trend_row(r: Dict[str, Any]) -> str:
    rank = r.get("latest_rank", "-")
    cat = r.get("category_name", "")[:32].ljust(32)
    trend = r.get("growth_trend", "STABLE")
    
    trend_icon = "🟢 UP" if trend == "RAPID_GROWTH" else ("⭐ NEW" if trend == "NEW_ENTRY" else ("🔴 DOWN" if trend == "FALLING" else "⚪ STABLE"))
    heat = f"{float(r.get('latest_heat_index', 0.0)):.1f}".rjust(6)
    imps = f"{int(r.get('latest_impressions', 0)):,}".rjust(12)
    likes = f"{int(r.get('latest_likes', 0)):,}".rjust(9)
    comments = f"{int(r.get('latest_comments', 0)):,}".rjust(8)
    
    delta = r.get("rank_delta", 0)
    delta_str = f"(+{delta})" if delta > 0 else (f"({delta})" if delta < 0 else "")
    rank_str = f"#{rank} {delta_str}".ljust(8)

    return f"{rank_str} | {cat} | {trend_icon.ljust(9)} | Heat: {heat} | Impr: {imps} | Likes: {likes} | Cmt: {comments}"

def get_summary_stats(region: str = "VN", db_path: Optional[str] = None) -> Dict[str, Any]:
    from afflite.fastmoss_trends_db import init_trends_db
    init_trends_db(db_path)
    conn = get_trends_db_connection(db_path)
    cursor = conn.cursor()

    cursor.execute("""
    SELECT 
        COUNT(*) as total_categories,
        SUM(latest_impressions) as total_impressions,
        SUM(latest_likes) as total_likes,
        SUM(latest_shares) as total_shares,
        SUM(latest_comments) as total_comments,
        AVG(latest_heat_index) as avg_heat_index,
        SUM(CASE WHEN growth_trend = 'RAPID_GROWTH' THEN 1 ELSE 0 END) as rising_count,
        SUM(CASE WHEN growth_trend = 'NEW_ENTRY' THEN 1 ELSE 0 END) as new_count
    FROM category_trend_analytics
    WHERE region = ?
    """, (region,))
    
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else {}

def print_category_trends_report(
    region: str = "VN",
    sort_by: str = "growth",
    limit: int = 25,
    db_path: Optional[str] = None
):
    stats = get_summary_stats(region=region, db_path=db_path)
    print("\n" + "=" * 105)
    print(f"📊 BÁO CÁO XU HƯỚNG DANH MỤC FASTMOSS (REGION: {region.upper()})")
    print("=" * 105)
    print(f"Tổng danh mục theo dõi: {stats.get('total_categories', 0):,} | 🟢 Đang tăng mạnh: {stats.get('rising_count', 0)} | ⭐ Mới nổi: {stats.get('new_count', 0)}")
    print(f"Tổng lượt hiển thị: {stats.get('total_impressions', 0):,} | Tổng Likes: {stats.get('total_likes', 0):,} | Heat TB: {stats.get('avg_heat_index', 0):.1f}")
    print("-" * 105)
    print(f"{'HẠNG'.ljust(8)} | {'DANH MỤC PHỔ BIẾN'.ljust(32)} | {'XU HƯỚNG'.ljust(9)} | {'ĐỘ NÓNG'.rjust(12)} | {'LƯỢT HIỂN THỊ'.rjust(18)} | {'LƯỢT THÍCH'.rjust(15)} | {'BÌNH LUẬN'.rjust(12)}")
    print("-" * 105)

    rows = query_all_category_trends(region=region, sort_by=sort_by, limit=limit, db_path=db_path)
    for r in rows:
        print(format_trend_row(r))
    print("=" * 105 + "\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FastMoss Category Trends Query & Report")
    parser.add_argument("--region", type=str, default="VN", help="Target region (VN, TH, PH)")
    parser.add_argument("--sort", choices=["growth", "rank", "heat", "impressions"], default="growth", help="Sort order")
    parser.add_argument("--limit", type=int, default=25, help="Number of rows to display")
    parser.add_argument("--export", type=str, default=None, help="Export SQLite data to .sql dump file")
    args = parser.parse_args()

    if args.export:
        out_file = export_trends_to_sql_dump(args.export)
        print(f"✅ Đã xuất dữ liệu ra file SQL dump: {out_file}")
    else:
        print_category_trends_report(region=args.region, sort_by=args.sort, limit=args.limit)
