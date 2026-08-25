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
from urllib.parse import urlparse

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from runtime_paths import configure_vendor_runtime, get_database_path, get_plugin_root


MIN_COMMISSION_RATE = 10.0
MIN_WIN_INDEX = 80.0
MAX_SELF_SELLING_SHARE = 70.0
MAX_TOP_KOC_CONCENTRATION = 50.0
MAX_DISCOVERY_LIMIT = 100

ROUTE_CAPABILITIES = {
    "shopee_product": ["shopee-product-intelligence", "chrome-session"],
    "tiktok_product": ["tiktok-product-intelligence", "chrome-session"],
    "shopee_seller": ["shopee-seller-audit", "chrome-session"],
    "tiktok_seller": ["tiktok-seller-audit", "chrome-session"],
    "cross_platform_discovery": ["fastmoss-hotlist", "tiktok-discovery", "shopee-discovery", "affiliate-validation"],
    "fastmoss_trend_scan": ["fastmoss-hotlist", "fastmoss-category-trends", "fastmoss-market-pulse"],
}


def build_provenance(source_url: str, observed_at: str, period: str) -> dict[str, str]:
    """Build explicit evidence metadata; missing observations are never treated as live data."""
    complete = bool(source_url and observed_at and period)
    return {
        "source_url": source_url or "",
        "observed_at": observed_at or "",
        "period": period or "",
        "observation_status": "observed" if complete else "unknown",
    }


def route_affiliate_target(target: str | None) -> str:
    value = (target or "").strip().lower()
    if not value:
        return "fastmoss_trend_scan"
    parsed = urlparse(value)
    path = parsed.path.rstrip("/")
    if "shopee." in parsed.netloc:
        return "shopee_seller" if path.startswith("/shop") else "shopee_product"
    if "tiktok.com" in parsed.netloc:
        return "tiktok_seller" if "/shop" in path else "tiktok_product"
    return "cross_platform_discovery"


def _job_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def run_affiliate_job(
    target: str | None = None,
    mode: str = "auto",
    limit: int = MAX_DISCOVERY_LIMIT,
    executor: Callable[[str, str | None, int], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Autopilot entrypoint that selects a safe JTBD route from a URL, keyword, or no input."""
    if mode != "auto":
        raise ValueError("mode hiện chỉ hỗ trợ auto")
    if not 1 <= int(limit) <= MAX_DISCOVERY_LIMIT:
        raise ValueError("limit phải nằm trong khoảng 1–100")
    route = route_affiliate_target(target)
    try:
        result = (executor or _execute_route)(route, target, int(limit))
    except Exception as exc:
        result = {"status": "partial_failure", "results": [], "errors": [str(exc)], "warnings": []}
    return {
        "status": result.get("status", "success"),
        "route": route,
        "target": (target or "").strip(),
        "used_capabilities": ROUTE_CAPABILITIES[route],
        "results": result.get("results", result.get("candidates", [])),
        "evidence": result.get("evidence", []),
        "warnings": result.get("warnings", []),
        "errors": result.get("errors", []),
        "refreshed_at": _job_timestamp(),
    }


def _execute_route(route: str, target: str | None, limit: int) -> dict[str, Any]:
    if route == "cross_platform_discovery":
        discovery = discover_winning_products(target or "", limit)
        return {**discovery, "results": discovery["candidates"]}
    if route == "fastmoss_trend_scan":
        result = query_fastmoss_intelligence("hotlist", refresh=True, limit=limit)
        return {**result, "results": result.get("records", [])}
    if route.endswith("_product"):
        result = get_product_intelligence(target or "")
    else:
        platform = "shopee" if route.startswith("shopee") else "tiktok"
        result = audit_marketplace_seller(platform, target or "")
    return {**result, "results": [result] if result.get("status") == "success" else []}


def _partial_error(message: str) -> dict[str, Any]:
    return {"status": "partial_failure", "errors": [message], "warnings": [], "evidence": []}


def search_marketplace_products(platform: str, query: str, limit: int = MAX_DISCOVERY_LIMIT) -> dict[str, Any]:
    if platform not in {"shopee", "tiktok", "both"}:
        raise ValueError("platform phải là shopee, tiktok hoặc both")
    if not query or not query.strip():
        raise ValueError("query không được để trống")
    _load_vendor_runtime()
    records: dict[str, Any] = {}
    errors: list[str] = []
    for name in (["shopee", "tiktok"] if platform == "both" else [platform]):
        try:
            if name == "shopee":
                from afflite.shopee import run_shopee_search
                records[name] = run_shopee_search(query.strip()).get("top_winning_products", [])[:int(limit)]
            else:
                from afflite.tiktok import run_tiktok_search
                records[name] = run_tiktok_search(query.strip()).get("top_winning_products", [])[:int(limit)]
        except Exception as exc:
            errors.append(f"{name}: {exc}")
    return {
        "status": "partial_failure" if errors else "success",
        "platform": platform,
        "query": query.strip(),
        "records": records,
        "errors": errors,
        "warnings": [],
        "refreshed_at": _job_timestamp(),
    }


def get_product_intelligence(url: str) -> dict[str, Any]:
    if not url or not url.startswith(("https://", "http://")):
        raise ValueError("url sản phẩm hợp lệ là bắt buộc")
    _load_vendor_runtime()
    try:
        if "shopee." in url.lower():
            from shopee_research.product_extractor import extract_and_save_product
            record = extract_and_save_product(url, db_path=str(get_database_path("products.db")))
            platform = "shopee"
        elif "tiktok.com" in url.lower():
            from tiktok_research.tiktok_product_extractor import extract_tiktok_product_via_chrome
            record = extract_tiktok_product_via_chrome(url, db_path=str(get_database_path("products.db")))
            platform = "tiktok"
        else:
            raise ValueError("URL phải thuộc Shopee hoặc TikTok Shop")
    except Exception as exc:
        return _partial_error(str(exc))
    return {
        "status": "success", "platform": platform, "record": record,
        "provenance": build_provenance(url, _job_timestamp(), "current listing"),
        "errors": [], "warnings": [],
    }


def audit_marketplace_seller(platform: str, shop: str) -> dict[str, Any]:
    if platform not in {"shopee", "tiktok"}:
        raise ValueError("platform phải là shopee hoặc tiktok")
    if not shop.strip():
        raise ValueError("shop không được để trống")
    _load_vendor_runtime()
    try:
        if platform == "shopee":
            from shopee_research.seller_auditor import audit_shop
            record = audit_shop(shop, db_path=str(get_database_path("sellers.db")))
        else:
            from tiktok_research.tiktok_seller_auditor import audit_tiktok_shop
            record = audit_tiktok_shop(shop, db_path=str(get_database_path("sellers.db")))
    except Exception as exc:
        return _partial_error(str(exc))
    return {"status": "success", "platform": platform, "record": record, "errors": [], "warnings": []}


def query_fastmoss_intelligence(
    dataset: str, query: str | None = None, category: str | None = None, refresh: bool = False, limit: int = MAX_DISCOVERY_LIMIT
) -> dict[str, Any]:
    """Query only observed FastMoss datasets; unsupported or unavailable data remains explicit."""
    allowed = {"hotlist", "market_pulse", "ai_videos", "hashtag", "niche", "mcn", "category_trends", "marketing_strategy"}
    if dataset not in allowed:
        raise ValueError("dataset FastMoss không được hỗ trợ")
    if dataset == "market_pulse":
        return {"status": "success", "records": [get_market_opportunity(category or query or "")], "errors": [], "warnings": []}
    if dataset == "ai_videos":
        return {"status": "success", "records": get_ai_video_patterns(category or query or "", min(int(limit), 20)), "errors": [], "warnings": []}
    if refresh:
        return _partial_error("Cần Chrome đã đăng nhập để refresh dữ liệu FastMoss; không dùng dữ liệu mẫu.")
    return {"status": "no_qualified_candidates", "records": [], "errors": [], "warnings": ["Chưa có dữ liệu FastMoss đã quan sát trong cache."]}


def validate_affiliate_candidate(candidate: dict[str, Any]) -> dict[str, Any]:
    risk_reasons = assess_risk(candidate)
    reason = _strict_rejection_reason(candidate)
    if risk_reasons:
        reason = reason or "Ứng viên có rủi ro cần review."
    eligible = reason is None and not risk_reasons
    return {"status": "success", "decision": "ELIGIBLE" if eligible else "REVIEW", "reason": reason, "risk_reasons": risk_reasons, "candidate": _enrich_candidate(candidate) if eligible else candidate}


def generate_affiliate_video_brief(candidate: dict[str, Any]) -> dict[str, Any]:
    provenance = candidate.get("provenance") or {}
    if provenance.get("observation_status") != "observed":
        return _partial_error("Chỉ tạo video brief từ sản phẩm có provenance đã quan sát.")
    name = _canonical_name(str(candidate.get("product_name", "Sản phẩm")))
    hook = str((candidate.get("content_opportunity") or {}).get("recommended_hook") or candidate.get("hook") or f"Vấn đề nào {name} giải quyết?")
    scenes = [
        {"scene": 1, "purpose": "Hook", "script": hook},
        {"scene": 2, "purpose": "Problem", "script": "Mô tả nhu cầu thực tế, không cường điệu."},
        {"scene": 3, "purpose": "Product", "script": f"Giới thiệu {name} theo thông số đã quan sát."},
        {"scene": 4, "purpose": "Proof", "script": "Dùng review/đánh giá có nguồn, không bịa social proof."},
        {"scene": 5, "purpose": "SKU", "script": "Nêu SKU/biến thể phù hợp nếu dữ liệu đã xác nhận."},
        {"scene": 6, "purpose": "CTA", "script": "Kêu gọi kiểm tra thông tin và ưu đãi hiện hành trên sàn."},
    ]
    return {
        "status": "success", "product_name": name, "scenes": scenes,
        "compliance_notes": ["Không đưa claim y tế/hiệu quả không có chứng cứ.", "Không bịa giá, ưu đãi, review hoặc doanh số."],
        "asset_checklist": ["PDP/SKU đã quan sát", "review có nguồn", "ảnh/video được phép sử dụng"],
    }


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
    if candidate.get("observation_status") in {"stale", "unknown"}:
        return "Dữ liệu quan sát đã cũ hoặc chưa xác thực."
    if candidate.get("risk_status") and candidate.get("risk_status") != "ELIGIBLE":
        return "Ứng viên chưa qua risk gate."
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


def assess_risk(candidate: dict[str, Any]) -> list[str]:
    """Return observed policy/claim/IP/seller/content risk flags for review."""
    reasons: list[str] = []
    for field in ("policy_risk", "claim_risk", "ip_risk", "health_risk", "seller_risk", "content_risk"):
        if str(candidate.get(field, "")).strip().lower() in {"high", "medical", "prohibited", "unknown", "review"}:
            reasons.append(field)
    return reasons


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


def new_creator_opportunity_score(candidate: dict[str, Any]) -> float:
    """Reward demand that is not already captured by seller self-sales or a few KOCs."""
    viability = candidate.get("viability") or {}
    self_selling = min(100.0, max(0.0, _as_float(viability.get("self_selling_revenue_share"))))
    koc_concentration = min(100.0, max(0.0, _as_float(viability.get("top_koc_concentration_ratio"))))
    commission_bonus = min(8.0, max(0.0, _as_float(candidate.get("commission_rate")) - MIN_COMMISSION_RATE))
    longtail_bonus = min(8.0, _as_float(viability.get("longtail_creators_count")) / 5.0)
    return round(max(0.0, min(100.0, 100.0 - self_selling * 0.7 - koc_concentration * 0.9 + commission_bonus + longtail_bonus)), 1)


def _new_creator_fit(score: float) -> str:
    if score >= 70.0:
        return "RECOMMENDED"
    if score >= 45.0:
        return "CAUTION"
    return "AVOID"


def _enrich_candidate(candidate: dict[str, Any]) -> dict[str, Any]:
    enriched = dict(candidate)
    enriched["product_name"] = _canonical_name(str(enriched.get("product_name", "")))
    enriched["affiliate_win_index"] = affiliate_win_index(enriched)
    enriched["new_creator_opportunity_score"] = new_creator_opportunity_score(enriched)
    enriched["new_creator_fit"] = _new_creator_fit(enriched["new_creator_opportunity_score"])
    enriched["verdict"] = "WIN" if enriched["affiliate_win_index"] >= MIN_WIN_INDEX else "NOT_WIN"
    enriched["reasons"] = [
        "Đủ bằng chứng từ FastMoss, TikTok Shop và Shopee.",
        f"Hoa hồng {_as_float(enriched.get('commission_rate')):.1f}%.",
        f"Affiliate Win Index {enriched['affiliate_win_index']:.1f}/100.",
        f"New Creator Opportunity {enriched['new_creator_opportunity_score']:.1f}/100 ({enriched['new_creator_fit']}).",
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
    db_path = get_database_path("fastmoss_market.db")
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
    db_path = get_database_path("fastmoss_products.db")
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
    """Keep non-observed legacy crawlers out of the strict WIN pipeline."""
    return ["FastMoss intelligence refresh cần live extractor có provenance; pool mẫu đã bị vô hiệu hóa."]


def rank_candidates(candidates: Iterable[dict[str, Any]], limit: int = MAX_DISCOVERY_LIMIT) -> list[dict[str, Any]]:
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
    return sorted(
        ranked,
        key=lambda item: (item["new_creator_opportunity_score"], item["affiliate_win_index"], _as_float(item.get("gmv_28d"))),
        reverse=True,
    )[:max(1, min(limit, MAX_DISCOVERY_LIMIT))]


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
    limit: int = MAX_DISCOVERY_LIMIT,
    refresh: Callable[[str], Any] | None = None,
) -> dict[str, Any]:
    if not query or not query.strip():
        raise ValueError("query không được để trống")
    if not 1 <= int(limit) <= MAX_DISCOVERY_LIMIT:
        raise ValueError("limit phải nằm trong khoảng 1–100")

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
