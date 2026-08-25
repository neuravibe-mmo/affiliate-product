"""Portable SQLite bootstrap for Affiliate Win Finder's closed-loop research data."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from runtime_paths import ensure_data_dir


SCHEMAS = {
    "products.db": """
        CREATE TABLE IF NOT EXISTS product_observations (
          id INTEGER PRIMARY KEY, platform TEXT NOT NULL, product_url TEXT NOT NULL,
          product_name TEXT, observed_at TEXT NOT NULL, observation_period TEXT,
          observation_status TEXT NOT NULL, raw_json TEXT, UNIQUE(platform, product_url, observed_at)
        );
    """,
    "sellers.db": """
        CREATE TABLE IF NOT EXISTS seller_observations (
          id INTEGER PRIMARY KEY, platform TEXT NOT NULL, shop_identifier TEXT NOT NULL,
          observed_at TEXT NOT NULL, observation_status TEXT NOT NULL, raw_json TEXT
        );
    """,
    "tiktok_creators.db": """
        CREATE TABLE IF NOT EXISTS creator_observations (
          id INTEGER PRIMARY KEY, creator_identifier TEXT NOT NULL, observed_at TEXT NOT NULL,
          observation_status TEXT NOT NULL, raw_json TEXT
        );
    """,
    "fastmoss_products.db": """
        CREATE TABLE IF NOT EXISTS fastmoss_observations (
          id INTEGER PRIMARY KEY, dataset TEXT NOT NULL, source_url TEXT NOT NULL,
          observed_at TEXT NOT NULL, observation_period TEXT, observation_status TEXT NOT NULL,
          raw_json TEXT
        );
        CREATE TABLE IF NOT EXISTS ai_videos (
          video_id TEXT PRIMARY KEY, category_id TEXT, product_name TEXT, roas REAL,
          source_url TEXT, observed_at TEXT, observation_status TEXT NOT NULL DEFAULT 'unknown'
        );
        CREATE TABLE IF NOT EXISTS ai_video_patterns (
          video_id TEXT, hook_script TEXT, FOREIGN KEY(video_id) REFERENCES ai_videos(video_id)
        );
    """,
    "fastmoss_market.db": """
        CREATE TABLE IF NOT EXISTS market_observations (
          id INTEGER PRIMARY KEY, dataset TEXT NOT NULL, source_url TEXT NOT NULL,
          observed_at TEXT NOT NULL, observation_status TEXT NOT NULL, raw_json TEXT
        );
        CREATE TABLE IF NOT EXISTS market_pulse_analytics (
          category_name TEXT, quadrant_type TEXT, sales_growth_pct REAL,
          recommended_channel TEXT, latest_rank INTEGER, source_url TEXT,
          observed_at TEXT, observation_status TEXT NOT NULL DEFAULT 'unknown'
        );
        CREATE TABLE IF NOT EXISTS marketing_price_tiers (
          price_range TEXT, conversion_sweetspot INTEGER, source_url TEXT,
          observed_at TEXT, observation_status TEXT NOT NULL DEFAULT 'unknown'
        );
    """,
    "fastmoss_mcn_agencies.db": """
        CREATE TABLE IF NOT EXISTS mcn_observations (
          id INTEGER PRIMARY KEY, source_url TEXT NOT NULL, observed_at TEXT NOT NULL,
          observation_status TEXT NOT NULL, raw_json TEXT
        );
    """,
}


def bootstrap_databases() -> dict[str, Path]:
    data_dir = ensure_data_dir()
    paths: dict[str, Path] = {}
    for name, schema in SCHEMAS.items():
        path = data_dir / name
        with sqlite3.connect(path) as connection:
            connection.execute("PRAGMA journal_mode=WAL")
            connection.executescript(schema)
        paths[name] = path
    return paths


def _legacy_table_exists(connection: sqlite3.Connection, name: str) -> bool:
    return connection.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)).fetchone() is not None


def migrate_legacy_databases() -> dict[str, int]:
    """Copy v0.2 intelligence into the six-DB layout and label it stale."""
    paths = bootstrap_databases()
    data_dir = next(iter(paths.values())).parent
    migrated = {"market": 0, "ai_videos": 0, "ai_patterns": 0}
    timestamp = datetime.now(timezone.utc).isoformat()
    old_market = data_dir / "fastmoss_category_trends.db"
    if old_market.exists():
        with sqlite3.connect(old_market) as source, sqlite3.connect(paths["fastmoss_market.db"]) as target:
            if _legacy_table_exists(source, "market_pulse_analytics"):
                rows = source.execute("SELECT category_name, quadrant_type, sales_growth_pct, recommended_channel, latest_rank FROM market_pulse_analytics").fetchall()
                target.executemany(
                    "INSERT INTO market_pulse_analytics (category_name, quadrant_type, sales_growth_pct, recommended_channel, latest_rank, source_url, observed_at, observation_status) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    [(*row, "", timestamp, "stale") for row in rows],
                )
                migrated["market"] = len(rows)
    old_videos = data_dir / "fastmoss_ai_videos.db"
    if old_videos.exists():
        with sqlite3.connect(old_videos) as source, sqlite3.connect(paths["fastmoss_products.db"]) as target:
            if _legacy_table_exists(source, "ai_videos"):
                rows = source.execute("SELECT video_id, category_id, product_name, roas FROM ai_videos").fetchall()
                target.executemany(
                    "INSERT OR IGNORE INTO ai_videos (video_id, category_id, product_name, roas, source_url, observed_at, observation_status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    [(*row, "", timestamp, "stale") for row in rows],
                )
                migrated["ai_videos"] = len(rows)
            if _legacy_table_exists(source, "ai_video_patterns"):
                rows = source.execute("SELECT video_id, hook_script FROM ai_video_patterns").fetchall()
                target.executemany("INSERT INTO ai_video_patterns (video_id, hook_script) VALUES (?, ?)", rows)
                migrated["ai_patterns"] = len(rows)
    return migrated


if __name__ == "__main__":
    for path in bootstrap_databases().values():
        print(path)
