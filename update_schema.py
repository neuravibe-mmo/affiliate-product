import sqlite3
import os
from pathlib import Path

DB_PATH = os.environ.get("AFFLITE_DB_PATH") or str(Path(__file__).resolve().parent / "data" / "products.db")
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.executescript("""
CREATE TABLE IF NOT EXISTS shops (
    id TEXT PRIMARY KEY, -- shop_id or username
    shop_name TEXT NOT NULL,
    username TEXT,
    shop_url TEXT,
    is_mall BOOLEAN DEFAULT 0,
    is_preferred BOOLEAN DEFAULT 0,
    followers_count INTEGER DEFAULT 0,
    rating_score REAL DEFAULT 5.0,
    total_ratings INTEGER DEFAULT 0,
    response_rate TEXT,
    response_time TEXT,
    joined_time TEXT,
    product_count INTEGER DEFAULT 0,
    seller_health_score REAL DEFAULT 0.0,
    vouchers_info TEXT,
    top_selling_summary TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS search_sessions (
    id TEXT PRIMARY KEY,
    seed_idea TEXT NOT NULL,
    expanded_keywords TEXT, -- JSON array
    total_products_found INTEGER DEFAULT 0,
    top_winning_products TEXT, -- JSON array of top item IDs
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
    discount_percentage INTEGER,
    total_sold INTEGER DEFAULT 0,
    rating_score REAL DEFAULT 5.0,
    shop_name TEXT,
    is_mall BOOLEAN DEFAULT 0,
    price_tier TEXT, -- 'budget', 'mid', 'premium'
    affiliate_win_score REAL DEFAULT 0.0,
    image_url TEXT,
    FOREIGN KEY(session_id) REFERENCES search_sessions(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_search_session ON search_results(session_id);
CREATE INDEX IF NOT EXISTS idx_search_win ON search_results(affiliate_win_score);
CREATE INDEX IF NOT EXISTS idx_shops_rating ON shops(rating_score);
""")

conn.commit()
print("Extended database schema with shops, search_sessions, and search_results successfully.")
conn.close()
