#!/usr/bin/env python3
"""
Shopee Intelligence Agent CLI (`shopee-cli`)
Unified CLI interface for AI agents to extract, audit, analyze, and query Shopee sellers and products.
"""
import argparse
import json
import sqlite3
import os
import sys
import subprocess

from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
DB_PATH = os.environ.get("AFFLITE_DB_PATH") or os.environ.get("SHOPEE_DB_PATH") or str(SCRIPT_DIR / "data" / "products.db")

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from scripts.seller_sqlite_manager import init_seller_db, get_seller_profile, get_connection
from scripts.seller_extractor import run_extraction
from scripts.seller_scoring import calculate_seller_health_score

def cmd_doctor(args):
    """Diagnose environment, database, and Chrome connectivity."""
    db_exists = os.path.exists(DB_PATH)
    db_readable = os.access(DB_PATH, os.R_OK) if db_exists else False
    db_writable = os.access(DB_PATH, os.W_OK) if db_exists else False

    table_counts = {}
    if db_exists:
        try:
            conn = get_connection(DB_PATH)
            cursor = conn.cursor()
            for t in ["shops", "shop_rating_analytics", "shop_vouchers", "products", "product_reviews", "product_variants"]:
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM {t}")
                    table_counts[t] = cursor.fetchone()[0]
                except Exception:
                    table_counts[t] = "table_missing"
            conn.close()
        except Exception as e:
            table_counts["error"] = str(e)

    # Check Chrome process
    chrome_running = False
    try:
        p = subprocess.run(["pgrep", "-f", "Google Chrome"], capture_output=True, text=True)
        chrome_running = (p.returncode == 0)
    except Exception:
        pass

    result = {
        "cli_version": "1.0.0",
        "database": {
            "path": DB_PATH,
            "exists": db_exists,
            "readable": db_readable,
            "writable": db_writable,
            "record_counts": table_counts
        },
        "chrome_environment": {
            "browser_running": chrome_running,
            "profile_integration": "AppleScript / DevTools Session Bridge Ready"
        },
        "status": "HEALTHY" if (db_exists and db_writable) else "NEEDS_INIT"
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("=" * 60)
        print("🩺 SHOPEE CLI SYSTEM DIAGNOSTIC (DOCTOR)")
        print("=" * 60)
        print(f"  • Status: {result['status']}")
        print(f"  • Database Path: {DB_PATH}")
        print(f"  • DB Writable: {'✔ YES' if db_writable else '❌ NO'}")
        print(f"  • Chrome Session Active: {'✔ YES' if chrome_running else '⚠️ NO'}")
        print("  • Database Records:")
        for tbl, cnt in table_counts.items():
            print(f"    - {tbl}: {cnt}")
        print("=" * 60)

def cmd_seller_extract(args):
    """Run hybrid extraction for a seller username or URL."""
    username = args.target.strip()
    if "shopee.vn/" in username:
        # Parse username from URL
        parts = username.split("shopee.vn/")[-1].split("?")[0].strip("/").split("/")
        username = parts[0]

    payload = run_extraction(username, db_path=DB_PATH)
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"\n[✔] Successfully extracted & persisted shop: {payload['shop']['shop_name']} (Score: {payload['shop']['seller_health_score']}/10.0)")

def cmd_seller_get(args):
    """Retrieve full profile for a seller by shop_id or username."""
    conn = get_connection(DB_PATH)
    cursor = conn.cursor()
    target = args.target.strip()

    cursor.execute("SELECT shop_id FROM shops WHERE shop_id = ? OR username = ?", (target, target))
    row = cursor.fetchone()
    conn.close()

    if not row:
        err = {"error": f"Seller '{target}' not found in database.", "suggestion": "Run 'shopee-cli seller extract <target>' first."}
        if args.json:
            print(json.dumps(err, ensure_ascii=False, indent=2))
        else:
            print(f"❌ {err['error']}\n💡 {err['suggestion']}")
        sys.exit(1)

    profile = get_seller_profile(row["shop_id"], DB_PATH)
    if args.json:
        print(json.dumps(profile, ensure_ascii=False, indent=2))
    else:
        from query_seller_analysis import print_seller_report
        print_seller_report(row["shop_id"])

def cmd_seller_list(args):
    """List audited sellers sorted by health score."""
    conn = get_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
    SELECT s.shop_id, s.username, s.shop_name, s.rating_star, s.follower_count,
           s.seller_health_score, s.is_official_shop, s.operational_years,
           COUNT(p.id) as linked_product_count
    FROM shops s
    LEFT JOIN products p ON s.shop_id = p.shop_id
    WHERE s.seller_health_score >= ?
    GROUP BY s.shop_id
    ORDER BY s.seller_health_score DESC
    LIMIT ?
    """, (args.min_score, args.limit))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()

    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        print("=" * 70)
        print(f"📋 AUDITED SHOPEE SELLERS (Min Score: {args.min_score}, Limit: {args.limit})")
        print("=" * 70)
        for r in rows:
            mall = " [Shopee Mall]" if r["is_official_shop"] else ""
            print(f"• [{r['seller_health_score']}/10] {r['shop_name']}{mall} (@{r['username']})")
            print(f"  ID: {r['shop_id']} | {r['rating_star']}★ | {r['follower_count']:,} followers | {r['linked_product_count']} products linked\n")

def cmd_product_get(args):
    """Retrieve product specifications, seed reviews, and winning score."""
    conn = get_connection(DB_PATH)
    cursor = conn.cursor()
    target = args.product_id.strip()

    cursor.execute("SELECT * FROM products WHERE id = ? OR item_id = ?", (target, target))
    p_row = cursor.fetchone()
    if not p_row:
        err = {"error": f"Product '{target}' not found in database."}
        if args.json:
            print(json.dumps(err, indent=2))
        else:
            print(f"❌ {err['error']}")
        conn.close()
        sys.exit(1)

    prod = dict(p_row)
    prod_id = prod["id"]

    cursor.execute("SELECT * FROM product_variants WHERE product_id = ?", (prod_id,))
    variants = [dict(v) for v in cursor.fetchall()]

    cursor.execute("SELECT * FROM product_reviews WHERE product_id = ? ORDER BY ai_usefulness_score DESC LIMIT 10", (prod_id,))
    reviews = [dict(r) for r in cursor.fetchall()]

    cursor.execute("SELECT * FROM ai_marketing_insights WHERE product_id = ?", (prod_id,))
    insights = dict(cursor.fetchone() or {})

    conn.close()

    result = {
        "product": prod,
        "variants": variants,
        "seed_reviews": reviews,
        "marketing_insights": insights
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("=" * 70)
        print(f"📦 PRODUCT INTELLIGENCE: {prod['product_name']}")
        print("=" * 70)
        print(f"  • Product ID: {prod['id']} | Win Potential Score: {prod['win_potential_score']}/10.0")
        print(f"  • Price: {prod['sale_price_min']:,.0f}đ - {prod['sale_price_max']:,.0f}đ | Sold: {prod['total_sold']}")
        print(f"  • Shop Name: {prod['shop_name']} (Shop ID: {prod['shop_id']})")
        print(f"  • Total Seed Reviews: {len(reviews)}")
        if insights:
            print(f"  • Primary USP: {insights.get('primary_usp')}")
            print(f"  • Core Problem: {insights.get('core_problem_solved')}")

def cmd_product_list(args):
    """List winning products sorted by win potential score."""
    conn = get_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, product_name, shop_name, sale_price_min, sale_price_max,
           total_sold, rating_score, win_potential_score
    FROM products
    WHERE win_potential_score >= ?
    ORDER BY win_potential_score DESC
    LIMIT ?
    """, (args.min_score, args.limit))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()

    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        print("=" * 70)
        print(f"🏆 WINNING PRODUCTS CATALOG (Min Score: {args.min_score})")
        print("=" * 70)
        for r in rows:
            print(f"• [{r['win_potential_score']}/10] {r['product_name'][:60]}...")
            print(f"  ID: {r['id']} | {r['sale_price_min']:,.0f}đ - {r['sale_price_max']:,.0f}đ | Đã bán: {r['total_sold']} | Shop: {r['shop_name']}\n")

def cmd_cross_audit(args):
    """Cross-audit product winning score with seller credibility & health score."""
    conn = get_connection(DB_PATH)
    cursor = conn.cursor()
    target = args.target.strip()

    # Try finding product first
    cursor.execute("""
    SELECT p.id as product_id, p.product_name, p.win_potential_score, p.sale_price_min, p.total_sold,
           s.shop_id, s.shop_name, s.seller_health_score, s.is_official_shop, s.response_rate
    FROM products p
    LEFT JOIN shops s ON p.shop_id = s.shop_id
    WHERE p.id = ? OR p.item_id = ?
    """, (target, target))
    row = cursor.fetchone()
    conn.close()

    if not row:
        err = {"error": f"Target '{target}' not found in products table."}
        if args.json:
            print(json.dumps(err, indent=2))
        else:
            print(f"❌ {err['error']}")
        sys.exit(1)

    r = dict(row)
    prod_win = r.get("win_potential_score") or 5.0
    seller_health = r.get("seller_health_score") or 5.0
    combined_index = round((prod_win * 0.6) + (seller_health * 0.4), 1)

    if combined_index >= 9.0:
        verdict = "💎 EXCELLENT: Sản phẩm Win cao cấp + Nhà bán hàng Uy tín Tuyệt đối. Ưu tiên hàng đầu cho Affiliate / Paid Ads."
    elif combined_index >= 7.5:
        verdict = "✅ VIABLE: Sản phẩm có tiềm năng tốt, nhà bán hàng đạt chuẩn an toàn."
    else:
        verdict = "⚠️ RISKY: Cần cẩn trọng đánh giá lại do rủi ro từ sản phẩm hoặc uy tín nhà bán hàng."

    audit_result = {
        "product_id": r["product_id"],
        "product_name": r["product_name"],
        "shop_name": r["shop_name"],
        "product_win_score": prod_win,
        "seller_health_score": seller_health,
        "combined_affiliate_index": combined_index,
        "verdict": verdict
    }

    if args.json:
        print(json.dumps(audit_result, ensure_ascii=False, indent=2))
    else:
        print("=" * 70)
        print("🔍 SHOPEE 360° CROSS-AUDIT REPORT (Product ↔ Seller)")
        print("=" * 70)
        print(f"  • Sản phẩm: {r['product_name']}")
        print(f"  • Gian hàng: {r['shop_name']}")
        print(f"  • Product Win Potential: {prod_win}/10.0 (Trọng số 60%)")
        print(f"  • Seller Health & Trust: {seller_health}/10.0 (Trọng số 40%)")
        print(f"  🌟 Combined Feasibility Index: {combined_index} / 10.0")
        print(f"  📌 Kết luận: {verdict}")
        print("=" * 70)

def main():
    # Common parent parser for flags like --json
    common_parser = argparse.ArgumentParser(add_help=False)
    common_parser.add_argument("--json", action="store_true", help="Output results in structured machine-readable JSON format")

    parser = argparse.ArgumentParser(
        prog="shopee-cli",
        description="Shopee Intelligence Agent CLI — High-performance tool for AI agents to audit sellers and winning products.",
        parents=[common_parser]
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # doctor
    p_doc = subparsers.add_parser("doctor", help="Check database and system health", parents=[common_parser])
    p_doc.set_defaults(func=cmd_doctor)

    # seller
    p_seller = subparsers.add_parser("seller", help="Seller intelligence commands", parents=[common_parser])
    seller_subs = p_seller.add_subparsers(dest="seller_command")

    p_s_extract = seller_subs.add_parser("extract", help="Extract and persist seller data", parents=[common_parser])
    p_s_extract.add_argument("target", help="Shop username or Shopee shop URL")
    p_s_extract.set_defaults(func=cmd_seller_extract)

    p_s_get = seller_subs.add_parser("get", help="Get seller 360 profile and rating audit", parents=[common_parser])
    p_s_get.add_argument("target", help="Shop ID or username")
    p_s_get.set_defaults(func=cmd_seller_get)

    p_s_list = seller_subs.add_parser("list", help="List audited sellers", parents=[common_parser])
    p_s_list.add_argument("--min-score", type=float, default=0.0, help="Minimum health score filter")
    p_s_list.add_argument("--limit", type=int, default=20, help="Maximum number of sellers to return")
    p_s_list.set_defaults(func=cmd_seller_list)

    # product
    p_prod = subparsers.add_parser("product", help="Product intelligence commands", parents=[common_parser])
    prod_subs = p_prod.add_subparsers(dest="product_command")

    p_p_get = prod_subs.add_parser("get", help="Get product details and seed reviews", parents=[common_parser])
    p_p_get.add_argument("product_id", help="Product ID or Item ID")
    p_p_get.set_defaults(func=cmd_product_get)

    p_p_list = prod_subs.add_parser("list", help="List winning products", parents=[common_parser])
    p_p_list.add_argument("--min-score", type=float, default=0.0, help="Minimum win potential score")
    p_p_list.add_argument("--limit", type=int, default=20, help="Max results")
    p_p_list.set_defaults(func=cmd_product_list)

    # cross-audit
    p_cross = subparsers.add_parser("cross-audit", help="Cross-audit product win potential with seller credibility", parents=[common_parser])
    p_cross.add_argument("target", help="Product ID or Item ID")
    p_cross.set_defaults(func=cmd_cross_audit)

    args = parser.parse_args()
    if not hasattr(args, "func"):
        parser.print_help()
        sys.exit(1)

    args.func(args)

if __name__ == "__main__":
    main()
