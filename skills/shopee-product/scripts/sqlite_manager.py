#!/usr/bin/env python3
"""
SQLite Database Manager for E-Commerce Product Intelligence
"""
import sqlite3
import json
import os
import sys

DEFAULT_DB_PATH = "/Volumes/Agency/Products/data/products.db"

def get_connection(db_path=DEFAULT_DB_PATH):
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn

def init_db(db_path=DEFAULT_DB_PATH):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS products (
        id TEXT PRIMARY KEY,
        platform TEXT NOT NULL,
        shop_id TEXT,
        item_id TEXT,
        product_name TEXT NOT NULL,
        url TEXT NOT NULL,
        brand TEXT,
        shop_name TEXT,
        shop_followers INTEGER,
        shop_total_ratings INTEGER,
        shop_response_rate TEXT,
        original_price_min REAL,
        original_price_max REAL,
        sale_price_min REAL,
        sale_price_max REAL,
        discount_percentage INTEGER,
        currency TEXT DEFAULT 'VND',
        total_sold INTEGER,
        rating_score REAL,
        rating_count INTEGER,
        ships_from TEXT,
        warranty_months INTEGER,
        warranty_type TEXT,
        category TEXT,
        product_status TEXT DEFAULT 'active',
        win_potential_score REAL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS product_variants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id TEXT NOT NULL,
        sku_name TEXT NOT NULL,
        connectivity TEXT,
        power_type TEXT,
        color TEXT,
        price REAL,
        stock_status TEXT,
        FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS product_specifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id TEXT NOT NULL,
        spec_key TEXT NOT NULL,
        spec_value TEXT NOT NULL,
        category TEXT,
        highlight BOOLEAN DEFAULT 0,
        FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS product_media (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id TEXT NOT NULL,
        media_type TEXT NOT NULL,
        title TEXT,
        source_url TEXT,
        local_path TEXT,
        aspect_ratio TEXT,
        description TEXT,
        FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS product_reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id TEXT NOT NULL,
        username TEXT NOT NULL,
        rating INTEGER NOT NULL,
        review_date TEXT,
        variation_bought TEXT,
        review_text TEXT NOT NULL,
        has_media BOOLEAN DEFAULT 0,
        media_type TEXT,
        media_duration_sec INTEGER,
        seller_response TEXT,
        sentiment TEXT,
        pain_point_tag TEXT,
        objection_tag TEXT,
        ai_usefulness_score REAL,
        is_seed_social_proof BOOLEAN DEFAULT 1,
        FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS ai_marketing_insights (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id TEXT NOT NULL,
        target_audience TEXT,
        core_problem_solved TEXT,
        primary_usp TEXT,
        hook_drama TEXT,
        hook_curiosity TEXT,
        hook_social_proof TEXT,
        pas_framework_script TEXT,
        aida_framework_script TEXT,
        objections_and_counter TEXT,
        win_factors TEXT,
        risk_factors TEXT,
        FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
    );

    CREATE INDEX IF NOT EXISTS idx_reviews_product ON product_reviews(product_id);
    CREATE INDEX IF NOT EXISTS idx_reviews_rating ON product_reviews(rating);
    CREATE INDEX IF NOT EXISTS idx_reviews_sentiment ON product_reviews(sentiment);
    CREATE INDEX IF NOT EXISTS idx_variants_product ON product_variants(product_id);
    """)
    conn.commit()
    conn.close()
    return True

def save_product_data(payload, db_path=DEFAULT_DB_PATH):
    init_db(db_path)
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    p = payload.get("product", {})
    prod_id = p.get("id")
    if not prod_id:
        raise ValueError("Product payload must include 'id'")
        
    cursor.execute("""
    INSERT OR REPLACE INTO products (
        id, platform, shop_id, item_id, product_name, url, brand, shop_name,
        shop_followers, shop_total_ratings, shop_response_rate,
        original_price_min, original_price_max, sale_price_min, sale_price_max,
        discount_percentage, currency, total_sold, rating_score, rating_count,
        ships_from, warranty_months, warranty_type, category, product_status,
        win_potential_score, updated_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
    """, (
        prod_id, p.get("platform", "Shopee"), p.get("shop_id"), p.get("item_id"),
        p.get("product_name"), p.get("url"), p.get("brand"), p.get("shop_name"),
        p.get("shop_followers", 0), p.get("shop_total_ratings", 0), p.get("shop_response_rate"),
        p.get("original_price_min", 0.0), p.get("original_price_max", 0.0),
        p.get("sale_price_min", 0.0), p.get("sale_price_max", 0.0),
        p.get("discount_percentage", 0), p.get("currency", "VND"),
        p.get("total_sold", 0), p.get("rating_score", 5.0), p.get("rating_count", 0),
        p.get("ships_from"), p.get("warranty_months", 0), p.get("warranty_type"),
        p.get("category"), p.get("product_status", "active"), p.get("win_potential_score", 0.0)
    ))
    
    # Variants
    cursor.execute("DELETE FROM product_variants WHERE product_id = ?", (prod_id,))
    for v in payload.get("variants", []):
        cursor.execute("""
        INSERT INTO product_variants (product_id, sku_name, connectivity, power_type, color, price, stock_status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (prod_id, v.get("sku_name"), v.get("connectivity"), v.get("power_type"), v.get("color"), v.get("price"), v.get("stock_status", "IN STOCK")))
        
    # Specifications
    cursor.execute("DELETE FROM product_specifications WHERE product_id = ?", (prod_id,))
    for s in payload.get("specifications", []):
        cursor.execute("""
        INSERT INTO product_specifications (product_id, spec_key, spec_value, category, highlight)
        VALUES (?, ?, ?, ?, ?)
        """, (prod_id, s.get("key"), s.get("value"), s.get("category"), s.get("highlight", 0)))
        
    # Media
    cursor.execute("DELETE FROM product_media WHERE product_id = ?", (prod_id,))
    for m in payload.get("media", []):
        cursor.execute("""
        INSERT INTO product_media (product_id, media_type, title, source_url, local_path, aspect_ratio, description)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (prod_id, m.get("media_type"), m.get("title"), m.get("source_url"), m.get("local_path"), m.get("aspect_ratio"), m.get("description")))
        
    # Reviews
    cursor.execute("DELETE FROM product_reviews WHERE product_id = ?", (prod_id,))
    for r in payload.get("reviews", []):
        cursor.execute("""
        INSERT INTO product_reviews (
            product_id, username, rating, review_date, variation_bought, review_text,
            has_media, media_type, media_duration_sec, seller_response, sentiment,
            pain_point_tag, objection_tag, ai_usefulness_score, is_seed_social_proof
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            prod_id, r.get("username"), r.get("rating", 5), r.get("review_date"),
            r.get("variation_bought"), r.get("review_text"), r.get("has_media", 0),
            r.get("media_type", "none"), r.get("media_duration_sec", 0),
            r.get("seller_response"), r.get("sentiment", "positive"),
            r.get("pain_point_tag"), r.get("objection_tag"),
            r.get("ai_usefulness_score", 4.5), r.get("is_seed_social_proof", 1)
        ))
        
    # Marketing & AI Insights
    ai = payload.get("ai_marketing_insights")
    if ai:
        cursor.execute("DELETE FROM ai_marketing_insights WHERE product_id = ?", (prod_id,))
        cursor.execute("""
        INSERT INTO ai_marketing_insights (
            product_id, target_audience, core_problem_solved, primary_usp,
            hook_drama, hook_curiosity, hook_social_proof,
            pas_framework_script, aida_framework_script,
            objections_and_counter, win_factors, risk_factors
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            prod_id, ai.get("target_audience"), ai.get("core_problem_solved"), ai.get("primary_usp"),
            ai.get("hook_drama"), ai.get("hook_curiosity"), ai.get("hook_social_proof"),
            ai.get("pas_framework_script"), ai.get("aida_framework_script"),
            ai.get("objections_and_counter"), ai.get("win_factors"), ai.get("risk_factors")
        ))
        
    conn.commit()
    conn.close()
    return True

def query_winning_products(min_score=8.0, db_path=DEFAULT_DB_PATH):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
    SELECT p.id, p.product_name, p.shop_name, p.sale_price_min, p.sale_price_max,
           p.rating_score, p.total_sold, p.win_potential_score,
           COUNT(r.id) as review_count,
           ai.primary_usp, ai.target_audience
    FROM products p
    LEFT JOIN product_reviews r ON p.id = r.product_id
    LEFT JOIN ai_marketing_insights ai ON p.id = ai.product_id
    WHERE p.win_potential_score >= ?
    GROUP BY p.id
    ORDER BY p.win_potential_score DESC
    """, (min_score,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

if __name__ == "__main__":
    init_db()
    print("Database initialized at:", DEFAULT_DB_PATH)
