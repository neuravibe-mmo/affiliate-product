#!/usr/bin/env python3
"""
Full Automated Category Trends Scanner for FastMoss VIP Session
Chrome Profile Bridge Architecture — Zero-Playwright.
"""
import sys
import os
import time
import random
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from afflite.chrome_profile_bridge import (
    navigate_in_profile,
    execute_js_in_profile,
    scroll_in_profile,
    session_guard,
    get_profile_context,
)
from afflite.human_browser import human_micro_break
from afflite.fastmoss_trends_db import (
    init_trends_db,
    start_crawl_session,
    save_category_snapshot,
    update_analytics_for_session,
    finish_crawl_session,
    export_trends_to_sql_dump,
    DEFAULT_TRENDS_DB_PATH
)
from scripts.crawl_fastmoss_category_trends import (
    parse_metric_number,
    parse_trend_indicator,
    build_fastmoss_trends_url,
    human_jitter_sleep,
    JS_PAGE_EXTRACTOR,
    extract_and_store_page_data
)
from scripts.query_category_trends import print_category_trends_report


@session_guard(platform="fastmoss")
def run_auto_scan(region="VN", pages=10, profile_name=None):
    """Scan FastMoss category trends using Chrome Profile Bridge."""
    # Ensure profile context is initialized
    ctx = get_profile_context(profile_name)

    session_id = f"sess_fm_{region}_{int(time.time())}"
    print("\n" + "=" * 80)
    print(f"🚀 [Auto FastMoss Scanner] Bắt đầu phiên quét: {session_id}")
    print(f"🌐 Chrome Profile: {ctx.profile_name} (Window ID: {ctx.window_id}) | Khu vực: {region} | Số trang: {pages}")
    print("=" * 80)

    start_crawl_session(session_id, region=region)
    total_saved = 0
    pages_done = 0

    try:
        for p_num in range(1, pages + 1):
            url = build_fastmoss_trends_url(region=region, page=p_num, pagesize=100)
            print(f"\n📄 [Trang {p_num}/{pages}] Đang tải dữ liệu: {url}")

            # Navigate in profile window
            navigate_in_profile(url)

            # Human delay for page load
            human_jitter_sleep(2.0, 4.0, f"Chờ trang {p_num} nạp dữ liệu")

            # Smooth scrolling via profile window
            print("📜 Cuộn trang mô phỏng người dùng...")
            for s in range(1, 4):
                execute_js_in_profile(
                    f"window.scrollTo({{ top: {s * 600}, behavior: 'smooth' }});"
                )
                time.sleep(random.uniform(0.5, 0.9))
            execute_js_in_profile("window.scrollTo({ top: 0, behavior: 'smooth' });")
            time.sleep(1.0)

            # Extract data via in-tab JavaScript
            raw_result = execute_js_in_profile(JS_PAGE_EXTRACTOR)
            try:
                rows = json.loads(raw_result) if raw_result else []
            except (json.JSONDecodeError, TypeError):
                rows = []
            print(f"🔍 Trích xuất được {len(rows)} phần tử từ DOM.")

            if rows:
                saved = extract_and_store_page_data(rows, session_id, region, p_num)
                total_saved += saved
                pages_done += 1
                print(f"✅ Đã lưu {saved} danh mục vào SQLite `fastmoss_category_trends.db`.")
            else:
                print(f"⚠️ Trang {p_num} không có dữ liệu mới.")

            # Micro-break
            if p_num % 3 == 0 and p_num < pages:
                human_jitter_sleep(4.5, 7.0, "Nghỉ giải lao ngắm dữ liệu (Anti-detection)")
            else:
                human_jitter_sleep(1.5, 2.5, "Chuẩn bị chuyển sang trang tiếp theo")

    except Exception as e:
        print(f"❌ Lỗi trong quá trình quét: {e}")
        finish_crawl_session(session_id, pages_done, total_saved, status="PARTIAL", notes=str(e))
        update_analytics_for_session(session_id, region=region)
        return

    # Update analytics & export
    update_analytics_for_session(session_id, region=region)
    finish_crawl_session(session_id, pages_done, total_saved, status="SUCCESS", notes="Quét hoàn tất tự động")

    sql_out = os.path.join(os.path.dirname(DEFAULT_TRENDS_DB_PATH), "fastmoss_category_trends.sql")
    export_trends_to_sql_dump(sql_out)

    print("\n" + "=" * 80)
    print(f"🎉 HOÀN THÀNH: Đã quét {pages_done} trang, lưu {total_saved} danh mục!")
    print(f"💾 CSDL SQLite: {DEFAULT_TRENDS_DB_PATH}")
    print(f"📄 SQL Dump: {sql_out}")
    print("=" * 80)

    print_category_trends_report(region=region, sort_by="growth", limit=20)

if __name__ == "__main__":
    pages = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    run_auto_scan(pages=pages)
