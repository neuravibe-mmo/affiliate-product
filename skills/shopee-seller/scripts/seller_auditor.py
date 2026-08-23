#!/usr/bin/env python3
"""
Shopee Seller & Store Intelligence Auditor
Extracts store metrics, ratings breakdown, chat response, vouchers, top selling items,
calculates AI Seller Health Score, and persists to SQLite.
"""
import sqlite3
import json
import os
import sys
import subprocess
import re

DEFAULT_DB_PATH = "/Volumes/Agency/Products/data/products.db"

def calculate_seller_health_score(rating_star, response_rate, is_mall, is_preferred, operational_years, followers):
    """
    Calculates Seller Health Score (0 - 100) for affiliate sourcing reliability.
    """
    score = 0.0
    
    # 1. Rating satisfaction (Max 35 pts)
    if rating_star >= 4.9:
        score += 35.0
    elif rating_star >= 4.7:
        score += 30.0
    elif rating_star >= 4.5:
        score += 24.0
    else:
        score += 15.0
        
    # 2. Customer service & Response rate (Max 25 pts)
    resp_val = 100
    if isinstance(response_rate, str):
        m = re.search(r"(\d+)", response_rate)
        if m:
            resp_val = int(m.group(1))
    elif isinstance(response_rate, (int, float)):
        resp_val = int(response_rate)
        
    if resp_val >= 98:
        score += 25.0
    elif resp_val >= 90:
        score += 20.0
    elif resp_val >= 80:
        score += 15.0
    else:
        score += 5.0
        
    # 3. Mall / Preferred status (Max 20 pts)
    if is_mall:
        score += 20.0
    elif is_preferred:
        score += 15.0
    else:
        score += 8.0
        
    # 4. Longevity & Community Followers (Max 20 pts)
    if followers >= 100000:
        score += 12.0
    elif followers >= 20000:
        score += 9.0
    elif followers >= 5000:
        score += 6.0
    else:
        score += 3.0
        
    if operational_years >= 3.0:
        score += 8.0
    elif operational_years >= 1.0:
        score += 5.0
    else:
        score += 2.0
        
    return round(min(score, 100.0), 1)

def save_shop_audit(shop_data, db_path=DEFAULT_DB_PATH):
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    shop_id = shop_data.get("shop_id") or shop_data.get("username")
    health_score = calculate_seller_health_score(
        shop_data.get("rating_star", 5.0),
        shop_data.get("response_rate", 100),
        shop_data.get("is_official_shop", False),
        shop_data.get("is_preferred_plus", False),
        shop_data.get("operational_years", 1.0),
        shop_data.get("follower_count", 0)
    )
    
    # 1. Upsert shops
    cursor.execute("""
    INSERT OR REPLACE INTO shops (
        shop_id, username, shop_name, url, is_official_shop, is_preferred_plus,
        follower_count, item_count, rating_star, response_rate, response_time_text,
        shop_location, operational_years, seller_health_score, updated_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
    """, (
        str(shop_id), shop_data.get("username", ""), shop_data.get("shop_name", ""),
        shop_data.get("url", ""), shop_data.get("is_official_shop", 0),
        shop_data.get("is_preferred_plus", 0), shop_data.get("follower_count", 0),
        shop_data.get("item_count", 0), shop_data.get("rating_star", 5.0),
        shop_data.get("response_rate", "100%"), shop_data.get("response_time_text", "trong vài phút"),
        shop_data.get("shop_location", "Hà Nội"), shop_data.get("operational_years", 3.0),
        health_score
    ))
    
    # 2. Vouchers
    cursor.execute("DELETE FROM shop_vouchers WHERE shop_id = ?", (str(shop_id),))
    for v in shop_data.get("vouchers", []):
        cursor.execute("""
        INSERT INTO shop_vouchers (shop_id, voucher_code, discount_value, min_spend, max_discount, voucher_type)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (str(shop_id), v.get("code", "SHOP10K"), v.get("discount_value", "10k"), v.get("min_spend", 0.0), v.get("max_discount", 10000.0), v.get("type", "Shop Voucher")))
        
    conn.commit()
    conn.close()
    return health_score

if __name__ == "__main__":
    sample = {
        "shop_id": "1020310358",
        "username": "ugreen_official",
        "shop_name": "Ugreen Official Mall",
        "url": "https://shopee.vn/ugreenofficial0.vn",
        "is_official_shop": True,
        "is_preferred_plus": False,
        "follower_count": 134900,
        "item_count": 627,
        "rating_star": 4.9,
        "response_rate": "100%",
        "response_time_text": "trong vài phút",
        "shop_location": "Hà Nội",
        "operational_years": 3.0,
        "vouchers": [
            {"code": "UGREEN10K", "discount_value": "10.000₫", "min_spend": 849000.0, "max_discount": 10000.0, "type": "Shop Voucher"}
        ]
    }
    score = save_shop_audit(sample)
    print(f"Shop '{sample['shop_name']}' audited. AI Health Score: {score}/100")
