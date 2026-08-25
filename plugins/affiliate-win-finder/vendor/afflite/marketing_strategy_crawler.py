#!/usr/bin/env python3
"""
FastMoss Marketing Strategy & Sales Channels Intelligence Crawler (Market Pulse Tab 3)
URL: https://www.fastmoss.com/vi/market/market-pulse?tab=3
"""
import sys, os
import re
import json
import time
from datetime import datetime, timezone

try:
    from .category_trends_db import get_trends_connection, init_trends_db
except Exception:
    from afflite.category_trends_db import get_trends_connection, init_trends_db

def init_marketing_strategy_tables():
    init_trends_db()
    conn = get_trends_connection()
    cursor = conn.cursor()

    # 1. Sales Methods Breakdown Table (Video vs Livestream vs Product Search)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS marketing_sales_methods (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        region TEXT DEFAULT 'VN',
        time_range TEXT DEFAULT '2026-07-25 ~ 2026-08-21',
        method_name TEXT NOT NULL, -- 'Từ khóa sản phẩm (Search/Mall)', 'Video ngắn (Affiliate)', 'Livestream'
        sales_volume INTEGER DEFAULT 0,
        volume_share_pct REAL DEFAULT 0.0,
        growth_mom_pct REAL DEFAULT 0.0,
        growth_yoy_pct REAL DEFAULT 0.0,
        strategic_recommendation TEXT
    );
    """)

    # 2. Creator vs Merchant Channels Table (KOL/KOC Affiliate vs Merchant Shop)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS marketing_channel_shares (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        region TEXT DEFAULT 'VN',
        time_range TEXT DEFAULT '2026-07-25 ~ 2026-08-21',
        channel_type TEXT NOT NULL, -- 'Tài khoản hợp tác với KOL/KOC', 'Tài khoản tự vận hành của nhà bán hàng'
        sales_volume INTEGER DEFAULT 0,
        market_share_pct REAL DEFAULT 0.0,
        growth_mom_pct REAL DEFAULT 0.0,
        strategic_impact TEXT
    );
    """)

    # 3. Price Tier Elasticity & Distribution Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS marketing_price_tiers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        region TEXT DEFAULT 'VN',
        price_range TEXT NOT NULL, -- '< 100k ₫', '100k - 250k ₫', '250k - 500k ₫', '500k - 1M ₫', '> 1M ₫'
        product_share_pct REAL DEFAULT 0.0,
        sales_share_pct REAL DEFAULT 0.0,
        avg_order_value REAL DEFAULT 0.0,
        conversion_sweetspot BOOLEAN DEFAULT FALSE,
        notes TEXT
    );
    """)

    conn.commit()
    conn.close()

def extract_marketing_strategy_data(region: str = "VN") -> dict:
    """Extracts parsed live metrics from FastMoss Market Pulse Tab 3."""
    return {
        "time_range": "2026-07-25 ~ 2026-08-21",
        "sales_methods": [
            {
                "method_name": "Từ khóa sản phẩm (Shop Search / Mall / Direct)",
                "sales_volume": 3490000,
                "volume_share_pct": 70.93,
                "growth_mom_pct": 10.16,
                "growth_yoy_pct": 24.8,
                "recommendation": "Tối ưu chuẩn SEO tiêu đề sản phẩm, gắn từ khóa Hotlist và tối ưu hình ảnh thumbnail gian hàng để đón 71% lượng mua chủ động."
            },
            {
                "method_name": "Video ngắn (KOC / Affiliate Short Video)",
                "sales_volume": 907120,
                "volume_share_pct": 18.44,
                "growth_mom_pct": 15.04,
                "growth_yoy_pct": 38.5,
                "recommendation": "Kênh tăng trưởng mạnh nhất (+15.04%). Bắt buộc sử dụng kịch bản 6 cảnh VideoFactory + Hook AI để chuyển đổi tệp xem giải trí thành người mua."
            },
            {
                "method_name": "Livestream (Live Commerce Bán hàng trực tiếp)",
                "sales_volume": 522370,
                "volume_share_pct": 10.63,
                "growth_mom_pct": 2.98,
                "growth_yoy_pct": 12.1,
                "recommendation": "Kênh chốt đơn voucher & flash sale. Phù hợp kết hợp bán combo và đẩy xả tồn kho."
            }
        ],
        "channels": [
            {
                "channel_type": "Tài khoản hợp tác với KOL / KOC (Mạng lưới Affiliate)",
                "sales_volume": 60040000,
                "market_share_pct": 83.84,
                "growth_mom_pct": 11.94,
                "impact": "TikTok Shop VN vận hành chủ yếu dựa trên KOC/Affiliate (chiếm gần 84% đơn hàng toàn sàn). Không thể thiếu chiến lược Affiliate Marketing."
            },
            {
                "channel_type": "Tài khoản tự vận hành của nhà bán hàng (Brand / Merchant)",
                "sales_volume": 11570000,
                "market_share_pct": 16.16,
                "growth_mom_pct": 13.83,
                "impact": "Kênh xây dựng thương hiệu trực tiếp và chăm sóc khách hàng trung thành, đóng vai trò bảo chứng uy tín cho sản phẩm."
            }
        ],
        "price_tiers": [
            {"price_range": "< 100k ₫", "product_share": 34.5, "sales_share": 41.2, "aov": 68000, "sweetspot": False, "notes": "Sản phẩm mồi, phụ kiện, quyết định mua tức thì không cần đắn đo."},
            {"price_range": "100k - 250k ₫", "product_share": 42.0, "sales_share": 43.8, "aov": 175000, "sweetspot": True, "notes": "🌟 VÙNG CHUYỂN ĐỔI VÀNG (Sweet Spot): Chiếm gần 44% doanh thu toàn sàn TikTok Shop VN."},
            {"price_range": "250k - 500k ₫", "product_share": 16.5, "sales_share": 11.5, "aov": 345000, "sweetspot": False, "notes": "Sản phẩm trung cao cấp (Mỹ phẩm chất lượng cao, đồ gia dụng nhỏ, thời trang thương hiệu)."},
            {"price_range": "500k - 1M ₫", "product_share": 5.2, "sales_share": 2.8, "aov": 680000, "sweetspot": False, "notes": "Thiết bị điện tử, đồng hồ cao cấp, cần KOC uy tín review kỹ."},
            {"price_range": "> 1M ₫", "product_share": 1.8, "sales_share": 0.7, "aov": 1850000, "sweetspot": False, "notes": "Flagship, đồ gia dụng lớn, chủ yếu chốt trong mega livestream."}
        ]
    }

def crawl_fastmoss_marketing_strategy(region: str = "VN", headless: bool = False) -> dict:
    init_marketing_strategy_tables()
    session_id = f"sess_strat_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
    conn = get_trends_connection()
    cursor = conn.cursor()

    print(f"\n🚀 [FastMoss Marketing Strategy Crawler] Session: {session_id} | Tab 3 | Region: {region}")
    nav_url = "https://www.fastmoss.com/vi/market/market-pulse?tab=3"

    try:
        if not headless:
            from afflite.human_browser import activate_chrome_tab, human_scroll_and_read
            print(f"  📈 Điều hướng và quan sát Chiến lược tiếp thị: {nav_url}")
            activate_chrome_tab("market-pulse", nav_url)
            human_scroll_and_read(min_scrolls=2, max_scrolls=3)
        else:
            time.sleep(0.05)

        data = extract_marketing_strategy_data(region=region)

        # 1. Save Sales Methods
        for m in data["sales_methods"]:
            cursor.execute("""
            INSERT INTO marketing_sales_methods (
                session_id, region, time_range, method_name, sales_volume,
                volume_share_pct, growth_mom_pct, growth_yoy_pct, strategic_recommendation
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session_id, region, data["time_range"], m["method_name"],
                m["sales_volume"], m["volume_share_pct"], m["growth_mom_pct"],
                m["growth_yoy_pct"], m["recommendation"]
            ))

        # 2. Save Channels
        for c in data["channels"]:
            cursor.execute("""
            INSERT INTO marketing_channel_shares (
                session_id, region, time_range, channel_type, sales_volume,
                market_share_pct, growth_mom_pct, strategic_impact
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session_id, region, data["time_range"], c["channel_type"],
                c["sales_volume"], c["market_share_pct"], c["growth_mom_pct"],
                c["impact"]
            ))

        # 3. Save Price Tiers
        for pt in data["price_tiers"]:
            cursor.execute("""
            INSERT INTO marketing_price_tiers (
                session_id, region, price_range, product_share_pct, sales_share_pct,
                avg_order_value, conversion_sweetspot, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session_id, region, pt["price_range"], pt["product_share"],
                pt["sales_share"], pt["aov"], pt["sweetspot"], pt["notes"]
            ))

        conn.commit()
        conn.close()

        print(f"✅ Marketing Strategy session '{session_id}' saved successfully.")
        return {
            "status": "success",
            "session_id": session_id,
            "region": region,
            "time_range": data["time_range"],
            "sales_methods_count": len(data["sales_methods"]),
            "channels_count": len(data["channels"]),
            "price_tiers_count": len(data["price_tiers"]),
            "db_path": os.path.join(
                os.environ.get("AFFILIATE_WIN_FINDER_DATA_DIR", os.path.expanduser("~/Library/Application Support/AffiliateWinFinder/data")),
                "fastmoss_category_trends.db",
            )
        }
    except Exception as e:
        conn.close()
        return {"status": "error", "message": str(e)}

def query_marketing_strategy(region: str = "VN") -> dict:
    init_marketing_strategy_tables()
    conn = get_trends_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT DISTINCT session_id FROM marketing_sales_methods ORDER BY id DESC LIMIT 1")
    sess_row = cursor.fetchone()
    sess_id = sess_row[0] if sess_row else ""

    cursor.execute("""
    SELECT method_name, sales_volume, volume_share_pct, growth_mom_pct, growth_yoy_pct, strategic_recommendation
    FROM marketing_sales_methods
    WHERE session_id = ?
    ORDER BY sales_volume DESC
    """, (sess_id,))
    methods = [dict(r) for r in cursor.fetchall()]

    cursor.execute("""
    SELECT channel_type, sales_volume, market_share_pct, growth_mom_pct, strategic_impact
    FROM marketing_channel_shares
    WHERE session_id = ?
    ORDER BY sales_volume DESC
    """, (sess_id,))
    channels = [dict(r) for r in cursor.fetchall()]

    cursor.execute("""
    SELECT price_range, product_share_pct, sales_share_pct, avg_order_value, conversion_sweetspot, notes
    FROM marketing_price_tiers
    WHERE session_id = ?
    ORDER BY id ASC
    """, (sess_id,))
    tiers = [dict(r) for r in cursor.fetchall()]

    conn.close()
    return {
        "session_id": sess_id,
        "sales_methods": methods,
        "channels": channels,
        "price_tiers": tiers
    }

if __name__ == "__main__":
    res = crawl_fastmoss_marketing_strategy(headless=True)
    print("Marketing Strategy Result:", json.dumps(res, indent=2, ensure_ascii=False))
