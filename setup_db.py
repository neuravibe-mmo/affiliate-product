import sqlite3
import json
import os
from pathlib import Path

DB_PATH = os.environ.get("AFFLITE_DB_PATH") or str(Path(__file__).resolve().parent / "data" / "products.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Enable foreign keys & WAL mode
cursor.execute("PRAGMA foreign_keys = ON;")
cursor.execute("PRAGMA journal_mode = WAL;")

# 1. Table: products
cursor.execute("""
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
    product_status TEXT,
    win_potential_score REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
""")

# 2. Table: product_variants
cursor.execute("""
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
""")

# 3. Table: product_specifications
cursor.execute("""
CREATE TABLE IF NOT EXISTS product_specifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id TEXT NOT NULL,
    spec_key TEXT NOT NULL,
    spec_value TEXT NOT NULL,
    category TEXT,
    highlight BOOLEAN DEFAULT 0,
    FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
);
""")

# 4. Table: product_media
cursor.execute("""
CREATE TABLE IF NOT EXISTS product_media (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id TEXT NOT NULL,
    media_type TEXT NOT NULL, -- 'image', 'video', 'infographic', 'review_image', 'review_video'
    title TEXT,
    source_url TEXT,
    local_path TEXT,
    aspect_ratio TEXT,
    description TEXT,
    FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
);
""")

# 5. Table: product_reviews (Tối thiểu 10+ reviews chất lượng làm cò mồi & phân tích)
cursor.execute("""
CREATE TABLE IF NOT EXISTS product_reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id TEXT NOT NULL,
    username TEXT NOT NULL,
    rating INTEGER NOT NULL,
    review_date TEXT,
    variation_bought TEXT,
    review_text TEXT NOT NULL,
    has_media BOOLEAN DEFAULT 0,
    media_type TEXT, -- 'video', 'image', 'none'
    media_duration_sec INTEGER,
    seller_response TEXT,
    sentiment TEXT, -- 'positive', 'neutral', 'negative'
    pain_point_tag TEXT,
    objection_tag TEXT,
    ai_usefulness_score REAL, -- 1.0 to 5.0 for AI Video generation seed
    is_seed_social_proof BOOLEAN DEFAULT 1,
    FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
);
""")

# 6. Table: ai_marketing_insights (Dữ liệu phục vụ AI sinh video, phân tích win/lose)
cursor.execute("""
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
""")

# Create indexes for fast querying
cursor.execute("CREATE INDEX IF NOT EXISTS idx_reviews_product ON product_reviews(product_id);")
cursor.execute("CREATE INDEX IF NOT EXISTS idx_reviews_rating ON product_reviews(rating);")
cursor.execute("CREATE INDEX IF NOT EXISTS idx_reviews_sentiment ON product_reviews(sentiment);")
cursor.execute("CREATE INDEX IF NOT EXISTS idx_variants_product ON product_variants(product_id);")

print("Database schema created successfully.")
conn.commit()
conn.close()
