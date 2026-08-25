#!/usr/bin/env python3
"""
AffLite Smart URL & Product Resolver
Accepts ANY URL (Shopee, TikTok Shop, FastMoss), Natural Product Name, or ID.
Auto-extracts IDs, discovers platform, and queries products.db (Native) + fastmoss_products.db (FastMoss).
"""
import sys, os
import re
import urllib.parse
import sqlite3

sys.path.insert(0, "/Volumes/Agency/Products")
try:
    from .db import get_connection
    from .fastmoss_products_db import get_fastmoss_products_connection
except Exception:
    from afflite.db import get_connection
    from afflite.fastmoss_products_db import get_fastmoss_products_connection

def parse_url_or_input(input_str: str) -> dict:
    input_str = input_str.strip()
    
    # 1. FastMoss URL
    if "fastmoss.com" in input_str:
        fm_match = re.search(r"detail/(\d+)", input_str)
        clean_id = fm_match.group(1) if fm_match else ""
        return {"type": "url", "platform": "FastMoss", "clean_id": clean_id, "raw": input_str}

    # 2. TikTok Shop URL (tiktok.com/view/product/... or shop.tiktok.com/...)
    if "tiktok.com" in input_str:
        tt_match = re.search(r"product/(\d+)", input_str)
        clean_id = tt_match.group(1) if tt_match else ""
        return {"type": "url", "platform": "TikTokShop", "clean_id": clean_id, "raw": input_str}

    # 3. Shopee URL (shopee.vn/...-i.1020310358.44426785177 or product/1020310358/44426785177)
    if "shopee.vn" in input_str or "shopee." in input_str:
        sp_match1 = re.search(r"-i\.(\d+)\.(\d+)", input_str)
        if sp_match1:
            clean_id = sp_match1.group(2)
            return {"type": "url", "platform": "Shopee", "clean_id": clean_id, "shop_id": sp_match1.group(1), "raw": input_str}
        sp_match2 = re.search(r"product/(\d+)/(\d+)", input_str)
        if sp_match2:
            clean_id = sp_match2.group(2)
            return {"type": "url", "platform": "Shopee", "clean_id": clean_id, "shop_id": sp_match2.group(1), "raw": input_str}
        return {"type": "url", "platform": "Shopee", "clean_id": "", "raw": input_str}

    # 4. Numeric ID only
    if input_str.isdigit():
        return {"type": "id", "platform": "unknown", "clean_id": input_str, "raw": input_str}

    # 5. Natural keyword / Product Name
    return {"type": "keyword", "platform": "unknown", "clean_id": "", "raw": input_str}

def resolve_product_in_db(input_str: str) -> dict:
    parsed = parse_url_or_input(input_str)
    clean_id = parsed.get("clean_id", "")
    raw = parsed.get("raw", "")

    # Stage 1: Try resolving in Native products.db
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Exact match by ID or item_id
        cursor.execute("SELECT * FROM products WHERE id = ? OR item_id = ?", (raw, raw))
        row = cursor.fetchone()
        if row:
            conn.close()
            return dict(row)

        if clean_id:
            cursor.execute("""
                SELECT * FROM products 
                WHERE id = ? OR id LIKE ? OR item_id = ? OR item_id LIKE ?
                LIMIT 1
            """, (clean_id, f"%{clean_id}%", clean_id, f"%{clean_id}%"))
            row = cursor.fetchone()
            if row:
                conn.close()
                return dict(row)

        if parsed["type"] == "url":
            cursor.execute("SELECT * FROM products WHERE url = ? OR url LIKE ? LIMIT 1", (raw, f"%{clean_id}%" if clean_id else f"%{raw[:30]}%"))
            row = cursor.fetchone()
            if row:
                conn.close()
                return dict(row)

        terms = [t.lower() for t in raw.split() if len(t) >= 2]
        if terms:
            cursor.execute("SELECT * FROM products")
            all_prods = [dict(r) for r in cursor.fetchall()]
            best_match = None
            best_score = 0
            for p in all_prods:
                target_text = (p["product_name"] + " " + (p["brand"] or "")).lower()
                score = sum(1 for t in terms if t in target_text)
                if score > best_score:
                    best_score = score
                    best_match = p
            if best_match and best_score > 0:
                conn.close()
                return best_match
                
        conn.close()
    except Exception:
        pass

    # Stage 2: Try resolving in FastMoss Dedicated fastmoss_products.db
    try:
        f_conn = get_fastmoss_products_connection()
        f_cur = f_conn.cursor()

        f_cur.execute("SELECT * FROM fastmoss_products WHERE product_id = ? OR product_id = ?", (raw, f"fastmoss_{raw}"))
        row = f_cur.fetchone()
        if row:
            d = dict(row)
            d["id"] = d["product_id"]
            d["platform"] = "FastMoss / TikTokShop"
            d["sale_price_min"] = d.get("price_min", 0)
            d["sale_price_max"] = d.get("price_max", 0)
            d["win_potential_score"] = d.get("win_score", 9.0)
            f_conn.close()
            return d

        if clean_id:
            f_cur.execute("""
                SELECT * FROM fastmoss_products 
                WHERE product_id = ? OR product_id LIKE ?
                LIMIT 1
            """, (clean_id, f"%{clean_id}%"))
            row = f_cur.fetchone()
            if row:
                d = dict(row)
                d["id"] = d["product_id"]
                d["platform"] = "FastMoss / TikTokShop"
                d["sale_price_min"] = d.get("price_min", 0)
                d["sale_price_max"] = d.get("price_max", 0)
                d["win_potential_score"] = d.get("win_score", 9.0)
                f_conn.close()
                return d

        if terms:
            f_cur.execute("SELECT * FROM fastmoss_products")
            all_fm = [dict(r) for r in f_cur.fetchall()]
            best_match = None
            best_score = 0
            for p in all_fm:
                target_text = (p["product_name"] + " " + (p["category"] or "")).lower()
                score = sum(1 for t in terms if t in target_text)
                if score > best_score:
                    best_score = score
                    best_match = p
            if best_match and best_score > 0:
                best_match["id"] = best_match["product_id"]
                best_match["platform"] = "FastMoss / TikTokShop"
                best_match["sale_price_min"] = best_match.get("price_min", 0)
                best_match["sale_price_max"] = best_match.get("price_max", 0)
                best_match["win_potential_score"] = best_match.get("win_score", 9.0)
                f_conn.close()
                return best_match

        f_conn.close()
    except Exception:
        pass

    # Stage 3: Fallback to last updated product from native DB
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products ORDER BY updated_at DESC LIMIT 1")
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    except Exception:
        return None

if __name__ == "__main__":
    test_inputs = [
        "https://www.tiktok.com/view/product/1729463065317050819?_d=f43lm6g4kighlk",
        "https://shopee.vn/-UGREEN-Chu%E1%BB%99t-D%E1%BB%8Dc-Ergonomic-4000DPI-i.1020310358.44426785177",
        "https://www.fastmoss.com/vi/e-commerce/detail/1736384311671555227",
        "chuột ugreen",
        "đèn photoolex",
        "giá đỡ laptop"
    ]
    for inp in test_inputs:
        res = resolve_product_in_db(inp)
        print(f"\nInput: '{inp[:55]}...'")
        if res:
            print(f"  -> [{res.get('platform')}]: {res['product_name'][:45]}... (ID: {res.get('id', res.get('product_id'))})")
        else:
            print("  -> Not found in DB")
