"""Portable macOS runtime paths for Affiliate Win Finder."""

from __future__ import annotations

import os
from pathlib import Path


def get_plugin_root() -> Path:
    return Path(__file__).resolve().parents[1]


def get_data_dir() -> Path:
    configured = os.environ.get("AFFILIATE_WIN_FINDER_DATA_DIR")
    if configured:
        return Path(configured).expanduser()
    return Path.home() / "Library" / "Application Support" / "AffiliateWinFinder" / "data"


def ensure_data_dir() -> Path:
    data_dir = get_data_dir()
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def get_database_path(name: str) -> Path:
    if Path(name).name != name:
        raise ValueError("Tên database không hợp lệ")
    return get_data_dir() / name


def configure_vendor_runtime() -> None:
    """Give vendored AffLite adapters a portable shared SQLite location."""
    os.environ.setdefault("AFFILIATE_WIN_FINDER_DATA_DIR", str(get_data_dir()))
    os.environ.setdefault("AFFLITE_DB_PATH", str(get_database_path("products.db")))
