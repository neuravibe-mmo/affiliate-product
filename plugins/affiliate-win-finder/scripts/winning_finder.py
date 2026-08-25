#!/usr/bin/env python3
"""Strict, three-source affiliate product discovery for the Vietnam market."""

from __future__ import annotations

import os
import re
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from runtime_paths import configure_vendor_runtime, get_database_path, get_plugin_root


MIN_COMMISSION_RATE = 10.0
MIN_WIN_INDEX = 80.0
MAX_SELF_SELLING_SHARE = 70.0
MAX_TOP_KOC_CONCENTRATION = 50.0


def _load_vendor_runtime() -> None:
    vendor_path = get_plugin_root() / "vendor"
    if not vendor_path.is_dir():
        raise RuntimeError("Runtime tự chứa của plugin chưa đầy đủ.")
    if str(vendor_path) not in sys.path:
        sys.path.insert(0, str(vendor_path))
    configure_vendor_runtime()


def _canonical_name(name: str) -> str:
    cleaned = re.sub(r"\s*\(Biến thể\s*#\d+\)\s*", "", name or "", flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _token_set(value: str) -> set[str]:
    tokens = re.findall(r"[\wÀ-ỹ]+", _canonical_name(value).lower())
    ignored = {"chính", "hãng", "bán", "chạy", "giá", "rẻ", "mini", "vn"}
    return {token for token in tokens if len(token) > 1 and token not in ignored}


def _similarity(left: str, right: str) -> float:
    left_tokens, right_tokens = _token_set(left), _token_set(right)
    if not left_tokens or not right_tokens:
        return 0.0
    return len(left_tokens & right_tokens) / len(left_tokens | right_tokens)


def _as_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value if value is not None else default)
    except (TypeError, ValueError):
        return default


def _strict_rejection_reason(candidate: dict[str, Any]) -> str | None:
    evidence = candidate.get("evidence") or {}
    if not all(evidence.get(source) for source in ("fastmoss", "tiktok", "shopee")):
        return "Thiếu đối chiếu FastMoss, TikTok Shop hoặc Shopee."
    if not all(candidate.get(f"{source}_url") for source in ("fastmoss", "tiktok", "shopee")):
        return "Thiếu liên kết chứng cứ của một nguồn."
    if _as_float(candidate.get("commission_rate")) < MIN_COMMISSION_RATE:
        return f"Hoa hồng dưới {MIN_COMMISSION_RATE:.0f}%."
    if not candidate.get("best_sku"):
        return "Chưa xác định SKU chủ lực."

    viability = candidate.get("viability") or {}
    if _as_float(viability.get("self_selling_revenue_share")) > MAX_SELF_SELLING_SHARE:
        return "Shop tự bán chiếm tỷ trọng quá cao."
    if _as_float(viability.get("top_koc_concentration_ratio")) > MAX_TOP_KOC_CONCENTRATION:
        return "Doanh số tập trung vào quá ít KOC."
    return None


def affiliate_win_index(candidate: dict[str, Any]) -> float:
    """Compute a 100-point index from the validated six-pillar source data."""
    sales_score = min(25.0, _as_float(candidate.get("total_sold")) / 12_000 * 25.0)
    commission_score = min(20.0, _as_float(candidate.get("commission_rate")) * (20.0 / 15.0))
    fastmoss_score = min(15.0, _as_float(candidate.get("fastmoss_win_score")) * 1.5)
    tiktok_score = min(10.0, _as_float(candidate.get("tiktok_score")))
    shopee_score = min(10.0, _as_float(candidate.get("shopee_score")))
    sku_score = 10.0 if candidate.get("best_sku") else 0.0
    viability_score = min(10.0, _as_float((candidate.get("viability") or {}).get("opportunity_score")) / 10.0)
    return round(sales_score + commission_score + fastmoss_score + tiktok_score + shopee_score + sku_score + viability_score, 1)


def _enrich_candidate(candidate: dict[str, Any]) -> dict[str, Any]:
    enriched = dict(candidate)
    enriched["product_name"] = _canonical_name(str(enriched.get("product_name", "")))
    enriched["affiliate_win_index"] = affiliate_win_index(enriched)
    enriched["verdict"] = "WIN" if enriched["affiliate_win_index"] >= MIN_WIN_INDEX else "NOT_WIN"
    enriched["reasons"] = [
        "Đủ bằng chứng từ FastMoss, TikTok Shop và Shopee.",
        f"Hoa hồng {_as_float(enriched.get('commission_rate')):.1f}%.",
        f"Affiliate Win Index {enriched['affiliate_win_index']:.1f}/100.",
    ]
    return enriched


def enrich_market_and_content(
    candidate: dict[str, Any],
    market_signal: dict[str, Any] | None,
    content_patterns: list[dict[str, Any]] | None,
) -> dict[str, Any]:
    """Attach explainable FastMoss market and AI-video signals without relaxing WIN gates."""
    enriched = dict(candidate)
    signal = dict(market_signal or {})
    patterns = list(content_patterns or [])
    best_pattern = max(patterns, key=lambda item: _as_float(item.get("roas")), default={})
    enriched["market_opportunity"] = {
        "quadrant_type": signal.get("quadrant_type", "UNKNOWN"),
        "sales_growth_pct": _as_float(signal.get("sales_growth_pct")),
        "recommended_channel": signal.get("recommended_channel", "Chưa có dữ liệu"),
        "price_sweetspot": bool(signal.get("price_sweetspot")),
    }
    enriched["content_opportunity"] = {
        "recommended_hook": best_pattern.get("hook") or enriched.get("hook", "Chưa có mẫu hook"),
        "best_roas": _as_float(best_pattern.get("roas")),
        "pattern_count": len(patterns),
    }
    return enriched


def _table_exists(connection: sqlite3.Connection, table_name: str) -> bool:
    return connection.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (table_name,)
    ).fetchone() is not None


def _price_is_sweetspot(price_range: str, price_vnd: float) -> bool:
    numbers = [float(value) * 1_000 for value in re.findall(r"(\d+(?:\.\d+)?)\s*k", price_range.lower())]
    return len(numbers) >= 2 and numbers[0] <= price_vnd <= numbers[1]


def get_market_opportunity(category: str, price_vnd: float | None = None) -> dict[str, Any]:
    """Read the latest market-pulse and price-tier context from portable FastMoss data."""
    result: dict[str, Any] = {
        "quadrant_type": "UNKNOWN",
        "sales_growth_pct": 0.0,
        "recommended_channel": "Chưa có dữ liệu",
        "price_sweetspot": False,
    }
    db_path = get_database_path("fastmoss_category_trends.db")
    if not db_path.exists():
        return result
    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        if _table_exists(connection, "market_pulse_analytics"):
            row = connection.execute(
                """
                SELECT quadrant_type, sales_growth_pct, recommended_channel
                FROM market_pulse_analytics
                WHERE lower(category_name) LIKE lower(?)
                ORDER BY latest_rank ASC LIMIT 1
                """,
                (f"%{category.strip()}%",),
            ).fetchone()
            if row:
                result.update(dict(row))
        if price_vnd is not None and _table_exists(connection, "marketing_price_tiers"):
            rows = connection.execute(
                "SELECT price_range FROM marketing_price_tiers WHERE conversion_sweetspot = 1"
            ).fetchall()
            result["price_sweetspot"] = any(_price_is_sweetspot(row["price_range"], float(price_vnd)) for row in rows)
    return result


def get_ai_video_patterns(category: str, limit: int = 5) -> list[dict[str, Any]]:
    """Return the best available AI-video hooks for a category from portable FastMoss data."""
    if not 1 <= int(limit) <= 20:
        raise ValueError("limit phải nằm trong khoảng 1–20")
    db_path = get_database_path("fastmoss_ai_videos.db")
    if not db_path.exists():
        return []
    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        if not (_table_exists(connection, "ai_videos") and _table_exists(connection, "ai_video_patterns")):
            return []
        rows = connection.execute(
            """
            SELECT v.video_id, v.category_id, v.product_name, v.roas, p.hook_script AS hook
            FROM ai_videos v
            LEFT JOIN ai_video_patterns p ON p.video_id = v.video_id
            WHERE lower(v.category_id) LIKE lower(?) OR lower(v.product_name) LIKE lower(?)
            ORDER BY v.roas DESC
            LIMIT ?
            """,
            (f"%{category.strip()}%", f"%{category.strip()}%", int(limit)),
        ).fetchall()
    return [dict(row) for row in rows]


def _refresh_supporting_intelligence() -> list[str]:
    """Refresh optional market and creative context without weakening core validation."""
    warnings: list[str] = []
    jobs = []
    try:
        from afflite.market_pulse_crawler import crawl_fastmoss_market_pulse
        from afflite.marketing_strategy_crawler import crawl_fastmoss_marketing_strategy
        from afflite.ai_videos_crawler import crawl_fastmoss_ai_videos

        jobs = [
            ("Market pulse", lambda: crawl_fastmoss_market_pulse(max_pages=1, region="VN")),
            ("Marketing strategy", lambda: crawl_fastmoss_marketing_strategy(region="VN")),
            ("AI-video", lambda: crawl_fastmoss_ai_videos(max_pages=1, download_thumbs=False)),
        ]
    except Exception as exc:
        return [f"Không tải được intelligence bổ trợ: {exc}"]

    for label, refresh in jobs:
        try:
            result = refresh()
            if result.get("status") != "success":
                warnings.append(f"{label}: {result.get('message', 'không thể refresh')}")
        except Exception as exc:
            warnings.append(f"{label}: {exc}")
    return warnings


def rank_candidates(candidates: Iterable[dict[str, Any]], limit: int = 10) -> list[dict[str, Any]]:
    """Deduplicate, apply strict gates, and return only real WIN candidates."""
    grouped: dict[str, dict[str, Any]] = {}
    for candidate in candidates:
        normalised = dict(candidate)
        normalised["product_name"] = _canonical_name(str(normalised.get("product_name", "")))
        key = normalised["product_name"].casefold()
        existing = grouped.get(key)
        if existing is None or _as_float(normalised.get("gmv_28d")) > _as_float(existing.get("gmv_28d")):
            grouped[key] = normalised

    ranked: list[dict[str, Any]] = []
    for candidate in grouped.values():
        if _strict_rejection_reason(candidate):
            continue
        enriched = _enrich_candidate(candidate)
        if enriched["verdict"] == "WIN":
            ranked.append(enriched)
    return sorted(ranked, key=lambda item: item["affiliate_win_index"], reverse=True)[:max(1, min(limit, 10))]


def get_winning_product_details(candidate_id: str, candidates: Iterable[dict[str, Any]]) -> dict[str, Any]:
    for candidate in candidates:
        if candidate.get("product_id") == candidate_id:
            return candidate
    raise KeyError(f"Không tìm thấy sản phẩm win: {candidate_id}")


def _read_latest_fastmoss_rows(db_path: Path) -> list[dict[str, Any]]:
    if not db_path.exists():
        return []
    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        session = connection.execute(
            "SELECT session_id FROM fastmoss_hotlist_snapshots ORDER BY id DESC LIMIT 1"
        ).fetchone()
        if not session:
            return []
        rows = connection.execute(
            """
            SELECT product_id, product_name, category, price_min, total_sold, gmv_28d,
                   commission_rate, win_score
            FROM fastmoss_hotlist_snapshots
            WHERE session_id = ?
            """,
            (session["session_id"],),
        ).fetchall()
    return [dict(row) for row in rows]


def _lookup_sku_and_viability(db_path: Path, product_id: str) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    if not db_path.exists():
        return (None, {})
    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        sku = connection.execute(
            """
            SELECT sku_name AS name, price, sales_volume_share
            FROM fastmoss_sku_analytics
            WHERE product_id = ?
            ORDER BY is_best_seller DESC, sales_volume_share DESC
            LIMIT 1
            """,
            (product_id,),
        ).fetchone()
        viability = connection.execute(
            """
            SELECT self_selling_revenue_share, top_koc_concentration_ratio, opportunity_score
            FROM fastmoss_affiliate_viability WHERE product_id = ?
            """,
            (product_id,),
        ).fetchone()
    return (dict(sku) if sku else None, dict(viability) if viability else {})


def _closest_match(product_name: str, listings: list[dict[str, Any]]) -> dict[str, Any] | None:
    matches = [(listing, _similarity(product_name, str(listing.get("product_name", "")))) for listing in listings]
    if not matches:
        return None
    listing, score = max(matches, key=lambda pair: pair[1])
    return listing if score >= 0.35 else None


def refresh_marketplace_sources(query: str) -> dict[str, Any]:
    """Refresh sources via the existing marketplace and form only exact-enough tri-source candidates."""
    _load_vendor_runtime()

    errors: list[str] = []
    warnings = _refresh_supporting_intelligence()
    fastmoss_rows: list[dict[str, Any]] = []
    tiktok_listings: list[dict[str, Any]] = []
    shopee_listings: list[dict[str, Any]] = []

    try:
        from afflite.hotlist_crawler import crawl_fastmoss_hotlist

        hotlist = crawl_fastmoss_hotlist(region="VN", max_pages=1)
        if hotlist.get("status") != "success":
            raise RuntimeError(hotlist.get("message", "FastMoss refresh failed"))
        fastmoss_rows = _read_latest_fastmoss_rows(get_database_path("fastmoss_products.db"))
    except Exception as exc:  # source boundary: preserve partial diagnostics
        errors.append(f"FastMoss: {exc}")

    try:
        from afflite.tiktok import run_tiktok_search

        tiktok_listings = run_tiktok_search(query).get("top_winning_products", [])
    except Exception as exc:
        errors.append(f"TikTok Shop: {exc}")

    try:
        from afflite.shopee import run_shopee_search

        shopee_listings = run_shopee_search(query).get("top_winning_products", [])
    except Exception as exc:
        errors.append(f"Shopee: {exc}")

    if errors:
        return {"candidates": [], "errors": errors, "warnings": warnings}

    db_path = get_database_path("fastmoss_products.db")
    candidates: list[dict[str, Any]] = []
    for fastmoss in fastmoss_rows:
        tiktok = _closest_match(str(fastmoss["product_name"]), tiktok_listings)
        shopee = _closest_match(str(fastmoss["product_name"]), shopee_listings)
        sku, viability = _lookup_sku_and_viability(db_path, str(fastmoss["product_id"]))
        candidate = {
                "product_id": fastmoss["product_id"],
                "product_name": fastmoss["product_name"],
                "category": fastmoss["category"],
                "price_vnd": fastmoss["price_min"],
                "total_sold": fastmoss["total_sold"],
                "gmv_28d": fastmoss["gmv_28d"],
                "commission_rate": fastmoss["commission_rate"],
                "fastmoss_win_score": fastmoss["win_score"],
                "fastmoss_url": f"https://www.fastmoss.com/vi/e-commerce/detail/{fastmoss['product_id']}",
                "tiktok_url": tiktok.get("url") if tiktok else None,
                "tiktok_score": tiktok.get("affiliate_win_score") if tiktok else 0,
                "shopee_url": shopee.get("url") if shopee else None,
                "shopee_score": shopee.get("affiliate_win_score") if shopee else 0,
                "best_sku": sku,
                "viability": viability,
                "hook": f"{_canonical_name(str(fastmoss['product_name']))}: giải quyết nhu cầu đang tăng trưởng.",
                "evidence": {"fastmoss": True, "tiktok": bool(tiktok), "shopee": bool(shopee)},
        }
        candidates.append(
            enrich_market_and_content(
                candidate,
                get_market_opportunity(str(fastmoss["category"]), fastmoss["price_min"]),
                get_ai_video_patterns(str(fastmoss["category"])),
            )
        )
    return {"candidates": candidates, "errors": [], "warnings": warnings}


def discover_winning_products(
    query: str,
    limit: int = 10,
    refresh: Callable[[str], Any] | None = None,
) -> dict[str, Any]:
    if not query or not query.strip():
        raise ValueError("query không được để trống")
    if not 1 <= int(limit) <= 10:
        raise ValueError("limit phải nằm trong khoảng 1–10")

    run_refresh = refresh or refresh_marketplace_sources
    timestamp = datetime.now(timezone.utc).isoformat()
    try:
        refreshed = run_refresh(query.strip())
    except Exception as exc:
        return {"status": "partial_failure", "query": query.strip(), "refreshed_at": timestamp, "candidates": [], "errors": [str(exc)], "warnings": []}

    if isinstance(refreshed, dict):
        candidates = refreshed.get("candidates", [])
        errors = refreshed.get("errors", [])
        warnings = refreshed.get("warnings", [])
    else:
        candidates, errors, warnings = refreshed, [], []
    if errors:
        return {"status": "partial_failure", "query": query.strip(), "refreshed_at": timestamp, "candidates": [], "errors": list(errors), "warnings": list(warnings)}

    ranked = rank_candidates(candidates, limit=int(limit))
    return {
        "status": "success" if ranked else "no_qualified_candidates",
        "query": query.strip(),
        "region": "VN",
        "currency": "VND",
        "refreshed_at": timestamp,
        "candidates": ranked,
        "errors": [],
        "warnings": list(warnings),
    }
