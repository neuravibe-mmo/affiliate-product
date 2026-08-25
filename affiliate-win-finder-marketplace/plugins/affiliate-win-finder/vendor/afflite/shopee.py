#!/usr/bin/env python3
"""
Shopee Adapter for AffLite Master Connector
"""
import sys
import os
from pathlib import Path

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from shopee_research.search_engine import search_and_rank_products as shopee_search, expand_keywords
from shopee_research.seller_auditor import audit_shop as shopee_seller
from shopee_research.product_extractor import extract_and_save_product as shopee_product

def run_shopee_search(keyword: str):
    return shopee_search(keyword)

def run_shopee_seller(shop: str):
    return shopee_seller(shop)

def run_shopee_product(url: str):
    return shopee_product(url)
