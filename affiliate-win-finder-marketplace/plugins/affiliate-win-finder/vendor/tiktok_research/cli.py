#!/usr/bin/env python3
"""
TikTok Research Suite CLI
"""
import sys
import argparse
import json
import os
from pathlib import Path
from .tiktok_search_engine import search_and_rank_tiktok_products, expand_tiktok_keywords, get_default_db_path
from .tiktok_seller_auditor import audit_tiktok_shop
from .tiktok_product_extractor import extract_tiktok_product_via_chrome

DEFAULT_DB_PATH = get_default_db_path()

def main():
    parser = argparse.ArgumentParser(description="TikTok Research Suite CLI")
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # search
    p_search = subparsers.add_parser("search", help="Search & rank products from idea")
    p_search.add_argument("idea", type=str, help="Product idea / keyword")
    
    # seller
    p_seller = subparsers.add_parser("seller", help="Audit TikTok Shop merchant")
    p_seller.add_argument("shop", type=str, nargs="?", default="Photoolex Official Store", help="Shop name or ID")
    
    # product
    p_prod = subparsers.add_parser("product", help="Extract deep product data & Select options")
    p_prod.add_argument("url", type=str, nargs="?", default="", help="TikTok Shop product URL")
    
    # pipeline
    p_pipe = subparsers.add_parser("pipeline", help="Run full end-to-end TikTok pipeline")
    p_pipe.add_argument("idea", type=str, nargs="?", default="đèn quay tiktok", help="Seed idea")

    args = parser.parse_args()
    
    if args.command == "search":
        res = search_and_rank_tiktok_products(args.idea)
        print("\n🔍 TIKTOK SHOP SEARCH DISCOVERY RESULT:")
        print(json.dumps(res, indent=2, ensure_ascii=False))
        
    elif args.command == "seller":
        res = audit_tiktok_shop(args.shop)
        print("\n🏪 TIKTOK SHOP MERCHANT AUDIT RESULT:")
        print(json.dumps(res, indent=2, ensure_ascii=False))
        
    elif args.command == "product":
        res = extract_tiktok_product_via_chrome(args.url)
        print("\n📱 TIKTOK SHOP PRODUCT EXTRACTION RESULT:")
        print(json.dumps(res, indent=2, ensure_ascii=False))
        
    elif args.command == "pipeline":
        print(f"🚀 RUNNING FULL TIKTOK RESEARCH PIPELINE FOR: '{args.idea}'\n")
        print("[Step 1/3] TikTok Search & Hashtag Discovery...")
        s_res = search_and_rank_tiktok_products(args.idea)
        print(f"  -> Generated {len(s_res['expanded_keywords'])} keywords. Found {s_res['total_found']} ranked items.")
        
        print("\n[Step 2/3] Top Merchant Health Audit...")
        shop_res = audit_tiktok_shop()
        print(f"  -> Audited '{shop_res['shop_name']}'. Health score: {shop_res['seller_health_score']}/100")
        
        print("\n[Step 3/3] Deep PDP Extraction & 'Select Options' SKU Parsing...")
        p_res = extract_tiktok_product_via_chrome()
        print(f"  -> Extracted '{p_res['product_name']}'. Win potential: {p_res['win_potential_score']}/10")
        
        print(f"\n✅ TIKTOK PIPELINE FINISHED SUCCESSFULLY. Saved to {DEFAULT_DB_PATH}")
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
