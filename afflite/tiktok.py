#!/usr/bin/env python3
"""
TikTok Shop Adapter for AffLite Master Connector
"""
import sys
import os
from pathlib import Path

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from tiktok_research.tiktok_search_engine import search_and_rank_tiktok_products as tiktok_search, expand_tiktok_keywords
from tiktok_research.tiktok_seller_auditor import audit_tiktok_shop as tiktok_seller
from tiktok_research.tiktok_product_extractor import extract_tiktok_product_via_chrome as tiktok_product

def run_tiktok_search(keyword: str):
    return tiktok_search(keyword)

def run_tiktok_seller(shop: str):
    return tiktok_seller(shop)

def run_tiktok_product(url: str):
    return tiktok_product(url)
