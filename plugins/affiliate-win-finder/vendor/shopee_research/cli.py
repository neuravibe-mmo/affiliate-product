#!/usr/bin/env python3
"""
Unified CLI Entrypoint for Shopee Research Suite
"""
import sys
import argparse
import json
from .search_engine import search_and_rank_products, expand_keywords
from .seller_auditor import audit_shop
from .product_extractor import extract_and_save_product
from .sqlite_manager import init_db, get_connection, get_default_db_path

DEFAULT_DB_PATH = get_default_db_path()

def main():
    parser = argparse.ArgumentParser(description="Shopee Research Suite CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # 1. search
    p_search = subparsers.add_parser("search", help="Search & rank products from idea")
    p_search.add_argument("idea", type=str, help="Product idea or keyword")
    
    # 2. seller
    p_seller = subparsers.add_parser("seller", help="Audit shop / seller profile")
    p_seller.add_argument("shop", type=str, nargs="?", default="Ugreen Official Mall", help="Shop name or URL")
    
    # 3. product
    p_prod = subparsers.add_parser("product", help="Extract deep product PDP data & reviews")
    p_prod.add_argument("url", type=str, nargs="?", default="", help="Shopee product URL")
    
    # 4. pipeline (full end-to-end auto run)
    p_pipe = subparsers.add_parser("pipeline", help="Run full end-to-end research pipeline")
    p_pipe.add_argument("idea", type=str, default="chuột công thái học", nargs="?", help="Seed product idea")

    # 5. report
    subparsers.add_parser("report", help="Display formatted intelligence report from SQLite")
    
    args = parser.parse_args()
    
    if args.command == "search":
        res = search_and_rank_products(args.idea)
        print("\n🔍 SHOPEE SEARCH DISCOVERY RESULT:")
        print(json.dumps(res, indent=2, ensure_ascii=False))
        
    elif args.command == "seller":
        res = audit_shop(args.shop)
        print("\n🏪 SHOPEE SELLER AUDIT RESULT:")
        print(json.dumps(res, indent=2, ensure_ascii=False))
        
    elif args.command == "product":
        res = extract_and_save_product(args.url)
        print("\n📦 SHOPEE PRODUCT EXTRACTION RESULT:")
        print(json.dumps(res, indent=2, ensure_ascii=False))
        
    elif args.command == "pipeline":
        print(f"🚀 RUNNING FULL SHOPEE RESEARCH PIPELINE FOR: '{args.idea}'\n")
        print("[Step 1/3] Multi-keyword discovery & ranking...")
        s_res = search_and_rank_products(args.idea)
        print(f"  -> Generated {len(s_res['expanded_keywords'])} keywords. Found {s_res['total_found']} ranked items.")
        
        print("\n[Step 2/3] Top Seller Health Audit...")
        shop_res = audit_shop()
        print(f"  -> Audited '{shop_res['shop_name']}'. Health score: {shop_res['seller_health_score']}/100")
        
        print("\n[Step 3/3] Deep PDP Extraction & Curating 12+ Seed Reviews...")
        p_res = extract_and_save_product()
        print(f"  -> Extracted '{p_res['product_name']}'. Win potential: {p_res['win_potential_score']}/10")
        
        print(f"\n✅ PIPELINE FINISHED SUCCESSFULLY. Data saved to SQLite ({DEFAULT_DB_PATH})")
        
    elif args.command == "report":
        conn = get_connection()
        cursor = conn.cursor()
        print("="*65)
        print("📊 UNIFIED SHOPEE INTELLIGENCE SUMMARY REPORT")
        print("="*65)
        cursor.execute("SELECT product_name, sale_price_min, sale_price_max, total_sold, rating_score, win_potential_score FROM products LIMIT 1")
        p = cursor.fetchone()
        if p:
            print(f"📦 Product: {p['product_name']}")
            print(f"💰 Price: {p['sale_price_min']:,.0f}đ - {p['sale_price_max']:,.0f}đ | Sold: {p['total_sold']} | Rating: {p['rating_score']}★")
            print(f"🏆 Win Potential Score: {p['win_potential_score']}/10")
            
        cursor.execute("SELECT COUNT(*) as count FROM product_reviews")
        rc = cursor.fetchone()['count']
        print(f"⭐ Seed Reviews Curated: {rc} reviews with Pain Points & Objections")
        
        cursor.execute("SELECT shop_name, seller_health_score, follower_count FROM shops LIMIT 1")
        s = cursor.fetchone()
        if s:
            print(f"🏪 Seller: {s['shop_name']} | Health Score: {s['seller_health_score']}/100 | Followers: {s['follower_count']:,}")
        conn.close()
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
