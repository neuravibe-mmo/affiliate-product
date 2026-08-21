#!/usr/bin/env python3
import sqlite3
import os
from pathlib import Path

def get_project_root() -> Path:
    """Returns project root directory."""
    return Path(__file__).resolve().parent.parent

def get_default_db_path() -> str:
    """Returns database path from env or defaults to <root>/data/products.db."""
    return os.environ.get("AFFLITE_DB_PATH") or os.environ.get("SHOPEE_DB_PATH") or str(get_project_root() / "data" / "products.db")

DEFAULT_DB_PATH = get_default_db_path()

def get_connection(db_path=None):
    if db_path is None:
        db_path = get_default_db_path()
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 5000;")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn

def init_db(db_path=None):
    if db_path is None:
        db_path = get_default_db_path()
    try:
        from shopee_research.sqlite_manager import init_db as s_init
        return s_init(db_path)
    except Exception:
        conn = get_connection(db_path)
        conn.close()
        return True
