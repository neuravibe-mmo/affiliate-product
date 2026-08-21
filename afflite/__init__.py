"""
AffLite Master Connector — Multi-Platform Affiliate E-Commerce Intelligence
"""
from .shopee import run_shopee_search, run_shopee_seller, run_shopee_product
from .tiktok import run_tiktok_search, run_tiktok_seller, run_tiktok_product
from .video_prompts import generate_video_prompt_package
from .db import get_connection
