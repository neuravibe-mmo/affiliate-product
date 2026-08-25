#!/usr/bin/env python3
"""Build a deterministic, portable .plugin archive without user data."""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path


PACKAGE_ROOT_NAME = "affiliate-win-finder"
AFFLITE_RUNTIME_FILES = {
    "__init__.py",
    "ai_videos_crawler.py",
    "ai_videos_db.py",
    "category_trends_db.py",
    "fastmoss_extractor.py",
    "fastmoss_products_db.py",
    "hotlist_crawler.py",
    "human_browser.py",
    "market_pulse_crawler.py",
    "marketing_strategy_crawler.py",
    "shopee.py",
    "tiktok.py",
}


def _plugin_version(plugin_root: Path) -> str:
    manifest = plugin_root / ".codex-plugin" / "plugin.json"
    return json.loads(manifest.read_text(encoding="utf-8"))["version"].split("+", 1)[0]


def _vendor_files(plugin_root: Path) -> list[Path]:
    vendor_root = plugin_root / "vendor"
    files = [vendor_root / "afflite" / name for name in AFFLITE_RUNTIME_FILES]
    for package in ("shopee_research", "tiktok_research"):
        files.extend(path for path in (vendor_root / package).rglob("*.py") if "__pycache__" not in path.parts)
    return [path for path in files if path.is_file()]


def _source_files(plugin_root: Path) -> list[Path]:
    files: list[Path] = []
    for directory in (plugin_root / ".codex-plugin", plugin_root / "scripts", plugin_root / "skills"):
        files.extend(path for path in directory.rglob("*") if path.is_file() and "__pycache__" not in path.parts)
    files.extend(path for path in (plugin_root / ".mcp.json", plugin_root / "INSTALL.md") if path.is_file())
    files.extend(_vendor_files(plugin_root))
    return sorted(set(files), key=lambda path: path.relative_to(plugin_root).as_posix())


def _archive_name(plugin_root: Path, version: str) -> str:
    return f"{plugin_root.name}-{version}.plugin"


def build_package(plugin_root: Path, output_dir: Path) -> dict[str, Path]:
    plugin_root = plugin_root.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    version = _plugin_version(plugin_root)
    archive = output_dir / _archive_name(plugin_root, version)

    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as bundle:
        for source in _source_files(plugin_root):
            relative = source.relative_to(plugin_root).as_posix()
            info = zipfile.ZipInfo(f"{PACKAGE_ROOT_NAME}/{relative}", date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, source.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)

    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    checksum = output_dir / f"{archive.name}.sha256"
    checksum.write_text(f"{digest}  {archive.name}\n", encoding="utf-8")
    return {"archive": archive, "checksum": checksum}


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    result = build_package(root, root / "dist")
    print(result["archive"])
    print(result["checksum"])
