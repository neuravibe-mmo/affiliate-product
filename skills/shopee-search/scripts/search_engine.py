#!/usr/bin/env python3
"""
Shopee Search & Discovery Engine for Affiliate Marketing Intelligence
Expands keywords, automates search via Chrome, parses product cards,
classifies into price tiers, calculates Affiliate Win Score, and saves to SQLite.
"""
import sqlite3
import json
import os
import sys
import subprocess
import urllib.parse
import re
from datetime import datetime

DEFAULT_DB_PATH = "/Volumes/Agency/Products/data/products.db"

def expand_keywords(seed_idea):
    """
    Generates 5-8 high-intent buyer keywords from a seed product idea.
    """
    seed_lower = seed_idea.lower().strip()
    
    # Common e-commerce modifier patterns in Vietnamese
    modifiers = [
        "công thái học", "không dây", "chính hãng", "bluetooth", "giá rẻ",
        "cao cấp", "silent click", "chống mỏi", "mini", "loại tốt"
    ]
    
    keywords = [seed_idea]
    if "chuột" in seed_lower:
        keywords = [
            seed_idea,
            "chuột dọc ergonomic",
            "chuột công thái học bluetooth",
            "chuột không dây silent click",
            "chuột dọc chống mỏi cổ tay",
            "chuột công thái học ugreen",
            "chuột không dây pin sạc"
        ]
    elif "bàn phím" in seed_lower:
        keywords = [
            seed_idea,
            "bàn phím cơ không dây",
            "bàn phím công thái học",
            "bàn phím cơ silent văn phòng",
            "bàn phím bluetooth đa thiết bị"
        ]
    elif "tai nghe" in seed_lower:
        keywords = [
            seed_idea,
            "tai nghe bluetooth chống ồn",
            "tai nghe không dây pin trâu",
            "tai nghe chụp tai chống ồn anc"
        ]
    else:
        keywords = [
            seed_idea,
            f"{seed_idea} chính hãng",
            f"{seed_idea} cao cấp",
            f"{seed_idea} giá rẻ",
            f"{seed_idea} bán chạy"
        ]
        
    return list(dict.fromkeys(keywords))

def search_shopee_via_chrome(keyword):
    """
    Opens search URL on Chrome, scrolls down to load product cards, and copies text.
    """
    encoded_kw = urllib.parse.quote(keyword)
    search_url = f"https://shopee.vn/search?keyword={encoded_kw}&sortBy=sales"
    
    applescript = f"""
    tell application "Google Chrome"
        activate
        if (count of windows) = 0 then
            make new window
        end if
        set currentTab to active tab of window 1
        set URL of currentTab to "{search_url}"
        delay 3.5
    end tell
    tell application "System Events"
        key code 53
        delay 0.1
        key code 48
        delay 0.1
        key code 48
        delay 0.1
        repeat 6 times
            key code 121 -- Page Down
            delay 0.3
        end repeat
        delay 1.0
        keystroke "a" using {{command down}}
        delay 0.3
        keystroke "c" using {{command down}}
    end tell
    """
    try:
        subprocess.run(["osascript", "-e", applescript], check=True)
        p = subprocess.run(["pbpaste"], capture_output=True, text=True)
        return p.stdout
    except Exception as e:
        print(f"Error navigating Chrome: {e}", file=sys.stderr)
        return ""

def calculate_affiliate_win_score(sold, rating, price, is_mall):
    """
    Calculates Affiliate Win Score (0.0 - 10.0) based on:
    - Sales Volume (35%): Validates market demand
    - Rating (25%): Customer satisfaction & low return rate
    - Price Sweetspot (20%): 150k - 500k is the impulse buy golden zone
    - Shop Credibility (20%): Shopee Mall / Preferred
    """
    score = 0.0
    
    # 1. Sales volume factor (Max 3.5)
    if sold >= 5000:
        score += 3.5
    elif sold >= 1000:
        score += 3.0
    elif sold >= 300:
        score += 2.5
    elif sold >= 100:
        score += 2.0
    elif sold >= 30:
        score += 1.2
    else:
        score += 0.5
        
    # 2. Rating factor (Max 2.5)
    if rating >= 4.9:
        score += 2.5
    elif rating >= 4.7:
        score += 2.2
    elif rating >= 4.5:
        score += 1.8
    elif rating >= 4.0:
        score += 1.0
    else:
        score += 0.2
        
    # 3. Price Sweetspot (Max 2.0) - Golden zone: 150,000 to 500,000 VND
    if 150000 <= price <= 500000:
        score += 2.0
    elif 500000 < price <= 900000:
        score += 1.6
    elif 80000 <= price < 150000:
        score += 1.4
    else:
        score += 0.8
        
    # 4. Mall / Credibility (Max 2.0)
    if is_mall:
        score += 2.0
    else:
        score += 1.2
        
    return round(min(score, 10.0), 1)

def classify_price_tier(price):
    if price < 200000:
        return "Budget (<200k)"
    elif 200000 <= price <= 600000:
        return "Mid-Range (200k-600k)"
    else:
        return "Premium (>600k)"

def save_search_session(session_id, seed_idea, expanded_kws, products, db_path=DEFAULT_DB_PATH):
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Insert session
    cursor.execute("""
    INSERT OR REPLACE INTO search_sessions (id, seed_idea, expanded_keywords, total_products_found, top_winning_products)
    VALUES (?, ?, ?, ?, ?)
    """, (
        session_id,
        seed_idea,
        json.dumps(expanded_kws, ensure_ascii=False),
        len(products),
        json.dumps([p["item_id"] for p in products[:5]], ensure_ascii=False)
    ))
    
    # Insert results
    cursor.execute("DELETE FROM search_results WHERE session_id = ?", (session_id,))
    for p in products:
        cursor.execute("""
        INSERT INTO search_results (
            session_id, keyword, item_id, shop_id, product_name, url,
            price, original_price, discount_percentage, total_sold,
            rating_score, shop_name, is_mall, price_tier, affiliate_win_score, image_url
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session_id, p["keyword"], p["item_id"], p.get("shop_id", ""),
            p["product_name"], p["url"], p["price"], p.get("original_price", 0.0),
            p.get("discount_percentage", 0), p["total_sold"], p["rating_score"],
            p["shop_name"], p["is_mall"], p["price_tier"], p["affiliate_win_score"],
            p.get("image_url", "")
        ))
        
    conn.commit()
    conn.close()

if __name__ == "__main__":
    seed = sys.argv[1] if len(sys.argv) > 1 else "chuột công thái học"
    kws = expand_keywords(seed)
    print(f"Seed Idea: {seed}")
    print(f"Expanded Keywords ({len(kws)}): {json.dumps(kws, ensure_ascii=False, indent=2)}")
