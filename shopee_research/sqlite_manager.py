#!/usr/bin/env python3
"""
SQLite Database Engine for Shopee Research
Manages products, variants, specs, reviews, media, shops, and search sessions.
"""
import sqlite3
import json
import os
import sys
from pathlib import Path

def get_project_root() -> Path:
    return Path(__file__).resolve().parent.parent

def get_default_db_path() -> str:
    return os.environ.get("AFFLITE_DB_PATH") or os.environ.get("SHOPEE_DB_PATH") or str(get_project_root() / "data" / "products.db")

DEFAULT_DB_PATH = get_default_db_path()

def get_connection(db_path=None):
    if db_path is None:
        db_path = get_default_db_path()
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn

def init_db(db_path=None):
    if db_path is None:
        db_path = get_default_db_path()
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS products (
        id TEXT PRIMARY KEY,
        platform TEXT NOT NULL DEFAULT 'Shopee',
        shop_id TEXT,
        item_id TEXT,
        product_name TEXT NOT NULL,
        url TEXT NOT NULL,
        brand TEXT,
        shop_name TEXT,
        shop_followers INTEGER DEFAULT 0,
        shop_total_ratings INTEGER DEFAULT 0,
        shop_response_rate TEXT,
        original_price_min REAL DEFAULT 0.0,
        original_price_max REAL DEFAULT 0.0,
        sale_price_min REAL DEFAULT 0.0,
        sale_price_max REAL DEFAULT 0.0,
        discount_percentage INTEGER DEFAULT 0,
        currency TEXT DEFAULT 'VND',
        total_sold INTEGER DEFAULT 0,
        rating_score REAL DEFAULT 5.0,
        rating_count INTEGER DEFAULT 0,
        ships_from TEXT,
        warranty_months INTEGER DEFAULT 0,
        warranty_type TEXT,
        category TEXT,
        product_status TEXT DEFAULT 'active',
        win_potential_score REAL DEFAULT 0.0,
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
        stock_status TEXT DEFAULT 'IN STOCK',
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
        media_duration_sec INTEGER DEFAULT 0,
        seller_response TEXT,
        sentiment TEXT DEFAULT 'positive',
        pain_point_tag TEXT,
        objection_tag TEXT,
        ai_usefulness_score REAL DEFAULT 4.5,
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

    CREATE TABLE IF NOT EXISTS shops (
        shop_id TEXT PRIMARY KEY,
        username TEXT NOT NULL,
        shop_name TEXT NOT NULL,
        url TEXT NOT NULL,
        is_official_shop BOOLEAN DEFAULT 0,
        is_preferred_plus BOOLEAN DEFAULT 0,
        follower_count INTEGER DEFAULT 0,
        item_count INTEGER DEFAULT 0,
        rating_star REAL DEFAULT 5.0,
        response_rate TEXT DEFAULT '100%',
        response_time_text TEXT,
        shop_location TEXT,
        operational_years REAL DEFAULT 0.0,
        seller_health_score REAL DEFAULT 0.0,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS shop_vouchers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        shop_id TEXT NOT NULL,
        voucher_code TEXT,
        discount_value TEXT NOT NULL,
        min_spend REAL DEFAULT 0.0,
        max_discount REAL DEFAULT 0.0,
        voucher_type TEXT,
        FOREIGN KEY(shop_id) REFERENCES shops(shop_id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS search_sessions (
        id TEXT PRIMARY KEY,
        seed_idea TEXT NOT NULL,
        expanded_keywords TEXT,
        total_products_found INTEGER DEFAULT 0,
        top_winning_products TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS search_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        keyword TEXT NOT NULL,
        item_id TEXT,
        shop_id TEXT,
        product_name TEXT NOT NULL,
        url TEXT NOT NULL,
        price REAL,
        original_price REAL,
        discount_percentage INTEGER DEFAULT 0,
        total_sold INTEGER DEFAULT 0,
        rating_score REAL DEFAULT 5.0,
        shop_name TEXT,
        is_mall BOOLEAN DEFAULT 0,
        price_tier TEXT,
        affiliate_win_score REAL DEFAULT 0.0,
        image_url TEXT,
        FOREIGN KEY(session_id) REFERENCES search_sessions(id) ON DELETE CASCADE
    );

    CREATE INDEX IF NOT EXISTS idx_reviews_product ON product_reviews(product_id);
    CREATE INDEX IF NOT EXISTS idx_reviews_rating ON product_reviews(rating);
    CREATE INDEX IF NOT EXISTS idx_variants_product ON product_variants(product_id);
    CREATE INDEX IF NOT EXISTS idx_search_session ON search_results(session_id);
    CREATE INDEX IF NOT EXISTS idx_search_win ON search_results(affiliate_win_score);
    CREATE INDEX IF NOT EXISTS idx_shops_health ON shops(seller_health_score);
    """)
    conn.commit()
    conn.close()
    return True

if __name__ == "__main__":
    init_db()
    print("Database schema verified.")
