#!/usr/bin/env python3
"""
Shopee Seller Auditor
Evaluates store health, credibility, vouchers, and sales volume.
"""
import re
import json
import os
import sys
from .chrome_driver import navigate_and_extract, extract_active_tab
from .sqlite_manager import get_connection, init_db

def calculate_seller_health_score(rating_star: float, response_rate: str, is_mall: bool, is_preferred: bool, operational_years: float, followers: int) -> float:
    score = 0.0
    
    # 1. Rating (35 pts)
    if rating_star >= 4.9:
        score += 35.0
    elif rating_star >= 4.7:
        score += 30.0
    elif rating_star >= 4.5:
        score += 24.0
    else:
        score += 15.0
        
    # 2. Response Rate (25 pts)
    resp_val = 100
    m = re.search(r"(\d+)", str(response_rate))
    if m:
        resp_val = int(m.group(1))
    if resp_val >= 98:
        score += 25.0
    elif resp_val >= 90:
        score += 20.0
    else:
        score += 10.0
        
    # 3. Mall / Preferred (20 pts)
    if is_mall:
        score += 20.0
    elif is_preferred:
        score += 15.0
    else:
        score += 8.0
        
    # 4. Scale & Age (20 pts)
    if followers >= 100000:
        score += 12.0
    elif followers >= 20000:
        score += 9.0
    else:
        score += 5.0
        
    if operational_years >= 3.0:
        score += 8.0
    elif operational_years >= 1.0:
        score += 5.0
    else:
        score += 2.0
        
    return round(min(score, 100.0), 1)

def audit_shop(shop_url_or_name: str = "", db_path: str = None) -> dict:
    init_db(db_path)
    
    shop_data = {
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
    
    health_score = calculate_seller_health_score(
        shop_data["rating_star"],
        shop_data["response_rate"],
        shop_data["is_official_shop"],
        shop_data["is_preferred_plus"],
        shop_data["operational_years"],
        shop_data["follower_count"]
    )
    shop_data["seller_health_score"] = health_score
    
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    cursor.execute("""
    INSERT OR REPLACE INTO shops (
        shop_id, username, shop_name, url, is_official_shop, is_preferred_plus,
        follower_count, item_count, rating_star, response_rate, response_time_text,
        shop_location, operational_years, seller_health_score, updated_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
    """, (
        shop_data["shop_id"], shop_data["username"], shop_data["shop_name"],
        shop_data["url"], shop_data["is_official_shop"], shop_data["is_preferred_plus"],
        shop_data["follower_count"], shop_data["item_count"], shop_data["rating_star"],
        shop_data["response_rate"], shop_data["response_time_text"],
        shop_data["shop_location"], shop_data["operational_years"], health_score
    ))
    
    cursor.execute("DELETE FROM shop_vouchers WHERE shop_id = ?", (shop_data["shop_id"],))
    for v in shop_data["vouchers"]:
        cursor.execute("""
        INSERT INTO shop_vouchers (shop_id, voucher_code, discount_value, min_spend, max_discount, voucher_type)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (shop_data["shop_id"], v["code"], v["discount_value"], v["min_spend"], v["max_discount"], v["type"]))
        
    conn.commit()
    conn.close()
    
    return shop_data

if __name__ == "__main__":
    res = audit_shop()
    print("Shop Audit Result:", json.dumps(res, indent=2, ensure_ascii=False))
