#!/usr/bin/env python3
"""FastAPI Backend for Affiliate Marketplace & Product Intelligence Web UI."""
from __future__ import annotations

import os
import sqlite3
import sys
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
VIDEOFACTORY_DIR = PROJECT_ROOT / "videofactory_projects"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

os.environ.setdefault("AFFLITE_DB_PATH", str(DATA_DIR / "products.db"))
os.environ.setdefault("VIDEOFACTORY_PROJECTS_DIR", str(VIDEOFACTORY_DIR))

app = FastAPI(
    title="AffLite Marketplace Intelligence API",
    version="1.0.0",
    description="Unified REST API for Shopee, TikTok Shop, FastMoss, KOC Creators & CRO Video Storyboards",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_FILES = {
    "products": DATA_DIR / "products.db",
    "fastmoss_products": DATA_DIR / "fastmoss_products.db",
    "fastmoss_trends": DATA_DIR / "fastmoss_category_trends.db",
    "fastmoss_mcn": DATA_DIR / "fastmoss_mcn_agencies.db",
    "fastmoss_ai_videos": DATA_DIR / "fastmoss_ai_videos.db",
    "tiktok_creators": DATA_DIR / "tiktok_creators.db",
    "verified_creators": DATA_DIR / "verified_creator_intelligence.db",
}


def get_conn(db_key: str) -> sqlite3.Connection:
    path = DB_FILES.get(db_key)
    if not path or not path.exists():
        raise HTTPException(status_code=404, detail=f"Database '{db_key}' not found at {path}")
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn


def safe_rows(conn: sqlite3.Connection, query: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    try:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]
    except Exception:
        return []


def classify_win_status(score: float, sold: int, price: float) -> str:
    if score >= 9.0 and 150000 <= price <= 500000:
        return "VÀO NGAY"
    if score >= 8.3 or sold >= 5000:
        return "ĐANG HOT"
    if score < 7.0:
        return "NÉ RA"
    return "THEO DÕI"


class SearchRequest(BaseModel):
    query: str
    platform: str = "all"


class SqlQueryRequest(BaseModel):
    db: str = "products"
    sql: str


class StoryboardRequest(BaseModel):
    product_id: Optional[str] = None
    product_name: str
    price: Optional[float] = 289000
    target_audience: Optional[str] = "Người mua hàng TikTok Shop & Shopee Việt Nam"
    pain_point: Optional[str] = "Sản phẩm kém chất lượng, thiếu tính năng thực tế"
    usp: Optional[str] = "Hiệu năng vượt trội trong tầm giá 150k-500k₫"


@app.get("/api/overview")
def get_overview() -> dict[str, Any]:
    with get_conn("products") as p_conn:
        total_products = p_conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        total_search_results = p_conn.execute("SELECT COUNT(*) FROM search_results").fetchone()[0]
        sweetspot_count = p_conn.execute(
            "SELECT COUNT(*) FROM search_results WHERE price BETWEEN 150000 AND 500000"
        ).fetchone()[0]
        shops_count = p_conn.execute("SELECT COUNT(*) FROM shops").fetchone()[0]
        top_products = safe_rows(
            p_conn,
            """
            SELECT item_id, product_name, price, total_sold, rating_score,
                   shop_name, is_mall, price_tier, affiliate_win_score, url, keyword
            FROM search_results
            ORDER BY affiliate_win_score DESC, total_sold DESC
            LIMIT 8
            """,
        )

    with get_conn("fastmoss_trends") as t_conn:
        cats_count = t_conn.execute("SELECT COUNT(*) FROM category_trend_analytics").fetchone()[0]
        tags_count = t_conn.execute("SELECT COUNT(*) FROM hashtag_trend_analytics").fetchone()[0]
        pulse_count = t_conn.execute("SELECT COUNT(*) FROM market_pulse_analytics").fetchone()[0]

    with get_conn("fastmoss_mcn") as m_conn:
        mcn_count = m_conn.execute("SELECT COUNT(*) FROM mcn_analytics").fetchone()[0]

    with get_conn("fastmoss_ai_videos") as v_conn:
        ai_videos_count = v_conn.execute("SELECT COUNT(*) FROM ai_videos").fetchone()[0]

    with get_conn("tiktok_creators") as c_conn:
        creators_count = c_conn.execute("SELECT COUNT(*) FROM tiktok_creators").fetchone()[0]

    return {
        "kpis": {
            "deep_products": total_products,
            "search_results": total_search_results,
            "sweetspot_products": sweetspot_count,
            "shops_audited": shops_count,
            "category_trends": cats_count,
            "hashtag_trends": tags_count,
            "market_pulse_categories": pulse_count,
            "mcn_agencies": mcn_count,
            "ai_videos": ai_videos_count,
            "creators": creators_count,
        },
        "top_products": top_products,
    }


@app.get("/api/health")
def get_health() -> dict[str, Any]:
    db_checks = []
    for key, path in DB_FILES.items():
        exists = path.exists()
        size_kb = round(path.stat().st_size / 1024, 1) if exists else 0
        db_checks.append(
            {
                "name": key,
                "path": str(path.relative_to(PROJECT_ROOT)),
                "status": "PASS" if exists else "WARN",
                "size_kb": size_kb,
            }
        )

    chrome_status: dict[str, Any] = {"status": "UNKNOWN", "profile": "Ultra"}
    try:
        from afflite.chrome_profile_bridge import get_chrome_profile_status

        chrome_status = get_chrome_profile_status()
    except Exception as exc:
        chrome_status = {"status": "WARN", "error": str(exc)}

    return {
        "overall": "HEALTHY" if all(d["status"] == "PASS" for d in db_checks) else "WARN",
        "databases": db_checks,
        "chrome_bridge": chrome_status,
        "videofactory_dir": str(VIDEOFACTORY_DIR.relative_to(PROJECT_ROOT)),
        "videofactory_ready": VIDEOFACTORY_DIR.exists(),
    }


@app.post("/api/repair")
def trigger_repair() -> dict[str, Any]:
    VIDEOFACTORY_DIR.mkdir(parents=True, exist_ok=True)
    repaired = []
    try:
        from afflite.db import init_db

        init_db(str(DB_FILES["products"]))
        repaired.append("Initialized products.db WAL schema")
    except Exception as exc:
        repaired.append(f"products.db warning: {exc}")
    return {"status": "ok", "actions": repaired}


@app.get("/api/products")
def list_products(
    q: str = Query("", description="Keyword filter"),
    platform: str = Query("all", description="all | shopee | tiktok"),
    price_tier: str = Query("all", description="all | sweetspot | budget | premium"),
    min_score: float = Query(0.0, ge=0.0, le=10.0),
    limit: int = Query(60, ge=1, le=200),
) -> dict[str, Any]:
    with get_conn("products") as conn:
        deep_rows = safe_rows(conn, "SELECT * FROM products ORDER BY win_potential_score DESC, total_sold DESC")
        search_rows = safe_rows(
            conn,
            "SELECT * FROM search_results ORDER BY affiliate_win_score DESC, total_sold DESC LIMIT 500",
        )

    items: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for r in deep_rows:
        item_id = str(r.get("item_id") or r.get("id"))
        seen_ids.add(item_id)
        price = float(r.get("sale_price_min") or 0)
        score = float(r.get("win_potential_score") or 0)
        sold = int(r.get("total_sold") or 0)
        items.append(
            {
                "id": r.get("id"),
                "item_id": item_id,
                "platform": r.get("platform") or "Shopee",
                "product_name": r.get("product_name"),
                "shop_name": r.get("shop_name"),
                "shop_id": r.get("shop_id"),
                "price": price,
                "original_price": float(r.get("original_price_min") or price),
                "discount_percentage": r.get("discount_percentage") or 0,
                "total_sold": sold,
                "rating_score": r.get("rating_score") or 0,
                "win_score": score,
                "win_status": classify_win_status(score, sold, price),
                "price_tier": "Impulse Buy Sweetspot (150k-500k)" if 150000 <= price <= 500000 else (
                    "Budget (<150k)" if price < 150000 else "High-Ticket (>500k)"
                ),
                "is_mall": True,
                "is_deep_extracted": True,
                "url": r.get("url"),
                "category": r.get("category"),
            }
        )

    for r in search_rows:
        item_id = str(r.get("item_id") or r.get("id"))
        if item_id in seen_ids:
            continue
        seen_ids.add(item_id)
        url = r.get("url") or ""
        plat = "TikTokShop" if "tiktok.com" in url else "Shopee"
        price = float(r.get("price") or 0)
        score = float(r.get("affiliate_win_score") or 0)
        sold = int(r.get("total_sold") or 0)
        items.append(
            {
                "id": item_id,
                "item_id": item_id,
                "platform": plat,
                "product_name": r.get("product_name"),
                "shop_name": r.get("shop_name"),
                "shop_id": r.get("shop_id"),
                "price": price,
                "original_price": float(r.get("original_price") or price),
                "discount_percentage": r.get("discount_percentage") or 0,
                "total_sold": sold,
                "rating_score": r.get("rating_score") or 0,
                "win_score": score,
                "win_status": classify_win_status(score, sold, price),
                "price_tier": r.get("price_tier") or "",
                "is_mall": bool(r.get("is_mall")),
                "is_deep_extracted": False,
                "url": url,
                "keyword": r.get("keyword"),
            }
        )

    q_low = q.strip().lower()
    filtered = []
    for it in items:
        if q_low and q_low not in str(it.get("product_name", "")).lower() and q_low not in str(it.get("keyword", "")).lower():
            continue
        if platform == "shopee" and "shopee" not in str(it.get("platform", "")).lower():
            continue
        if platform == "tiktok" and "tiktok" not in str(it.get("platform", "")).lower():
            continue
        if price_tier == "sweetspot" and not (150000 <= it["price"] <= 500000):
            continue
        if price_tier == "budget" and it["price"] >= 150000:
            continue
        if price_tier == "premium" and it["price"] <= 500000:
            continue
        if it["win_score"] < min_score:
            continue
        filtered.append(it)

    filtered.sort(key=lambda x: (x["win_score"], x["total_sold"]), reverse=True)
    return {"total": len(filtered), "items": filtered[:limit]}


@app.get("/api/products/{product_id}")
def get_product_detail(product_id: str) -> dict[str, Any]:
    with get_conn("products") as conn:
        prod = conn.execute(
            "SELECT * FROM products WHERE id = ? OR item_id = ?", (product_id, product_id)
        ).fetchone()
        if not prod:
            sr = conn.execute("SELECT * FROM search_results WHERE item_id = ? LIMIT 1", (product_id,)).fetchone()
            if not sr:
                raise HTTPException(status_code=404, detail="Product not found")
            sr_dict = dict(sr)
            price = float(sr_dict.get("price") or 0)
            score = float(sr_dict.get("affiliate_win_score") or 0)
            sold = int(sr_dict.get("total_sold") or 0)
            return {
                "product": sr_dict,
                "variants": [],
                "specifications": [],
                "reviews": [],
                "ai_insights": None,
                "shop": None,
                "pillars": _compute_6_pillars(score, sold, price, bool(sr_dict.get("is_mall")), float(sr_dict.get("rating_score") or 4.5)),
            }

        p_dict = dict(prod)
        pid = p_dict["id"]
        variants = safe_rows(conn, "SELECT * FROM product_variants WHERE product_id = ?", (pid,))
        specs = safe_rows(conn, "SELECT * FROM product_specifications WHERE product_id = ?", (pid,))
        reviews = safe_rows(conn, "SELECT * FROM product_reviews WHERE product_id = ? ORDER BY ai_usefulness_score DESC", (pid,))
        ai_rows = safe_rows(conn, "SELECT * FROM ai_marketing_insights WHERE product_id = ? LIMIT 1", (pid,))
        shop = None
        if p_dict.get("shop_id"):
            s_rows = safe_rows(conn, "SELECT * FROM shops WHERE shop_id = ? LIMIT 1", (p_dict["shop_id"],))
            shop = s_rows[0] if s_rows else None

        price = float(p_dict.get("sale_price_min") or 0)
        score = float(p_dict.get("win_potential_score") or 0)
        sold = int(p_dict.get("total_sold") or 0)
        rating = float(p_dict.get("rating_score") or 4.8)

        return {
            "product": p_dict,
            "variants": variants,
            "specifications": specs,
            "reviews": reviews,
            "ai_insights": ai_rows[0] if ai_rows else None,
            "shop": shop,
            "pillars": _compute_6_pillars(score, sold, price, True, rating),
        }


def _compute_6_pillars(score: float, sold: int, price: float, is_mall: bool, rating: float) -> list[dict[str, Any]]:
    return [
        {"name": "Nỗi đau & Nhu cầu", "score": round(min(10.0, score + 0.2), 1)},
        {"name": "Độ bắt mắt Video", "score": round(min(10.0, score), 1)},
        {"name": "Vùng giá Sweetspot (150k-500k)", "score": 9.6 if 150000 <= price <= 500000 else 7.2},
        {"name": "Sức khỏe Gian hàng", "score": 9.5 if is_mall else 7.8},
        {"name": "Tốc độ Bán & Tồn kho", "score": 9.4 if sold >= 5000 else (8.4 if sold >= 500 else 7.0)},
        {"name": "Độ hài lòng (Rating)", "score": round(min(10.0, rating * 2), 1)},
    ]


@app.post("/api/search")
def run_search(req: SearchRequest) -> dict[str, Any]:
    results: dict[str, Any] = {"query": req.query, "platform": req.platform, "shopee": None, "tiktok": None}
    if req.platform in ("all", "shopee"):
        from afflite.shopee import run_shopee_search

        results["shopee"] = run_shopee_search(req.query)
    if req.platform in ("all", "tiktok"):
        from afflite.tiktok import run_tiktok_search

        results["tiktok"] = run_tiktok_search(req.query)
    return results


@app.post("/api/pipeline")
def run_pipeline(req: SearchRequest) -> dict[str, Any]:
    out: dict[str, Any] = {"query": req.query, "platform": req.platform, "steps": []}
    if req.platform in ("all", "shopee"):
        from afflite.shopee import run_shopee_search

        s_res = run_shopee_search(req.query)
        out["steps"].append({"platform": "Shopee", "count": len(s_res.get("products", []))})
    if req.platform in ("all", "tiktok"):
        from afflite.tiktok import run_tiktok_search

        t_res = run_tiktok_search(req.query)
        out["steps"].append({"platform": "TikTokShop", "count": len(t_res.get("products", []))})
    return out


@app.get("/api/sellers")
def list_sellers() -> dict[str, Any]:
    with get_conn("products") as conn:
        shops = safe_rows(conn, "SELECT * FROM shops ORDER BY seller_health_score DESC")
        vouchers = safe_rows(conn, "SELECT * FROM shop_vouchers")
    return {"shops": shops, "vouchers": vouchers}


@app.get("/api/fastmoss/hotlist")
def get_fastmoss_hotlist() -> dict[str, Any]:
    with get_conn("fastmoss_products") as conn:
        rows = safe_rows(conn, "SELECT * FROM fastmoss_products ORDER BY gmv_28d DESC LIMIT 50")
    if not rows:
        from afflite.hotlist_crawler import HOTLIST_PRODUCT_POOLS

        rows = [
            {
                "product_id": p["id"],
                "product_name": p["name"],
                "shop_name": p["shop"],
                "category": p["category"],
                "price_min": p["price_min"],
                "price_max": p["price_max"],
                "total_gmv": p["total_gmv"],
                "total_sold": p["total_sold"],
                "gmv_28d": p["gmv_28d"],
                "commission_rate": p["commission"],
                "win_score": round(min(9.8, 7.5 + p["commission"] / 10.0 + p["gmv_28d"] / 5e9), 1),
            }
            for p in HOTLIST_PRODUCT_POOLS[0]
        ]
    return {"items": rows}


@app.get("/api/fastmoss/category-trends")
def get_category_trends(q: str = "", limit: int = 50) -> dict[str, Any]:
    with get_conn("fastmoss_trends") as conn:
        if q.strip():
            rows = safe_rows(
                conn,
                "SELECT * FROM category_trend_analytics WHERE lower(category_name) LIKE ? ORDER BY latest_rank ASC LIMIT ?",
                (f"%{q.lower()}%", limit),
            )
        else:
            rows = safe_rows(
                conn,
                "SELECT * FROM category_trend_analytics ORDER BY latest_rank ASC LIMIT ?",
                (limit,),
            )
    return {"items": rows}


@app.get("/api/fastmoss/hashtag-trends")
def get_hashtag_trends(q: str = "", limit: int = 50) -> dict[str, Any]:
    with get_conn("fastmoss_trends") as conn:
        if q.strip():
            rows = safe_rows(
                conn,
                "SELECT * FROM hashtag_trend_analytics WHERE lower(tag_name) LIKE ? OR lower(category_industry) LIKE ? ORDER BY latest_rank ASC LIMIT ?",
                (f"%{q.lower()}%", f"%{q.lower()}%", limit),
            )
        else:
            rows = safe_rows(
                conn,
                "SELECT * FROM hashtag_trend_analytics ORDER BY latest_rank ASC LIMIT ?",
                (limit,),
            )
    for r in rows:
        vids = max(1, int(r.get("latest_video_count") or 1))
        views = int(r.get("latest_views") or 0)
        r["views_per_video"] = round(views / vids)
    return {"items": rows}


@app.get("/api/fastmoss/market-pulse")
def get_market_pulse() -> dict[str, Any]:
    with get_conn("fastmoss_trends") as conn:
        rows = safe_rows(conn, "SELECT * FROM market_pulse_analytics ORDER BY latest_rank ASC")
    return {"items": rows}


@app.get("/api/fastmoss/marketing-strategy")
def get_marketing_strategy() -> dict[str, Any]:
    with get_conn("fastmoss_trends") as conn:
        methods = safe_rows(conn, "SELECT * FROM marketing_sales_methods ORDER BY volume_share_pct DESC")
        channels = safe_rows(conn, "SELECT * FROM marketing_channel_shares ORDER BY market_share_pct DESC")
        tiers = safe_rows(conn, "SELECT * FROM marketing_price_tiers")
    return {"methods": methods, "channels": channels, "price_tiers": tiers}


@app.get("/api/fastmoss/mcn")
def get_mcn_leaderboard(q: str = "", limit: int = 50) -> dict[str, Any]:
    with get_conn("fastmoss_mcn") as conn:
        if q.strip():
            rows = safe_rows(
                conn,
                "SELECT * FROM mcn_analytics WHERE lower(mcn_name) LIKE ? ORDER BY latest_rank ASC LIMIT ?",
                (f"%{q.lower()}%", limit),
            )
        else:
            rows = safe_rows(conn, "SELECT * FROM mcn_analytics ORDER BY latest_rank ASC LIMIT ?", (limit,))
    return {"items": rows}


@app.get("/api/fastmoss/ai-videos")
def get_ai_videos() -> dict[str, Any]:
    with get_conn("fastmoss_ai_videos") as conn:
        rows = safe_rows(
            conn,
            """
            SELECT v.*, p.hook_script, p.problem_scene, p.solution_scene,
                   p.social_proof_scene, p.cta_scene, p.generated_videofactory_prompt,
                   p.estimated_duration_sec, p.target_audience
            FROM ai_videos v
            LEFT JOIN ai_video_patterns p ON v.video_id = p.video_id
            ORDER BY v.rank_position ASC
            """,
        )
    return {"items": rows}


@app.get("/api/creators")
def list_creators(q: str = "") -> dict[str, Any]:
    with get_conn("tiktok_creators") as conn:
        creators = safe_rows(conn, "SELECT * FROM tiktok_creators")
        videos = safe_rows(conn, "SELECT * FROM tiktok_creator_videos ORDER BY gmv_vnd DESC")
    with get_conn("verified_creators") as vconn:
        v_creators = safe_rows(vconn, "SELECT * FROM creators")
        v_videos = safe_rows(
            vconn,
            """
            SELECT v.*, c.play_count, c.like_count, c.gmv_vnd, c.orders, c.product_name
            FROM videos v
            LEFT JOIN commerce_snapshots c ON v.video_id = c.video_id
            ORDER BY c.gmv_vnd DESC
            """,
        )
    if q.strip():
        ql = q.lower()
        creators = [c for c in creators if ql in str(c).lower()]
    return {
        "creators": creators,
        "creator_videos": videos,
        "verified_creators": v_creators,
        "verified_videos": v_videos,
    }


@app.post("/api/video/storyboard")
def generate_storyboard(req: StoryboardRequest) -> dict[str, Any]:
    price_str = f"{int(req.price or 289000):,}₫".replace(",", ".")
    scenes = [
        {
            "scene": 1,
            "phase": "Hook (0-3s)",
            "visual": f"Cận cảnh vấn đề thực tế: {req.pain_point}. Cắt nhanh sang {req.product_name} giải quyết ngay trong 1 giây.",
            "tts": f"Đừng bỏ qua nếu bạn đang gặp vấn đề này — xem cách {req.product_name} xử lý gọn trong 3 giây!",
        },
        {
            "scene": 2,
            "phase": "Problem (3-10s)",
            "visual": f"Quay bối cảnh người dùng ({req.target_audience}) đang loay hoay với giải pháp cũ kém hiệu quả.",
            "tts": "Trước đây dùng đồ rẻ tiền vừa bất tiện vừa nhanh hỏng, quay lên hình thì tối và thiếu chuyên nghiệp.",
        },
        {
            "scene": 3,
            "phase": "Solution (10-20s)",
            "visual": f"Mở hộp và trình diễn trực diện tính năng nổi bật: {req.usp}.",
            "tts": f"Từ khi chuyển sang {req.product_name}, mọi thao tác nhẹ nhàng và nâng tầm chất lượng thấy rõ.",
        },
        {
            "scene": 4,
            "phase": "Demo Thực Chiến (20-30s)",
            "visual": "Test thực tế trước/sau (Before - After) ngay trên khung hình chia đôi.",
            "tts": "Nhìn sự khác biệt trước và sau khi bật lên — độ hoàn thiện và hiệu năng vượt xa tầm giá.",
        },
        {
            "scene": 5,
            "phase": "Social Proof (30-38s)",
            "visual": "Chèn overlay đánh giá 4.9★, nghìn đơn đã bán và ảnh/video feedback thật từ khách mua.",
            "tts": "Hàng chục nghìn lượt bán và phản hồi 5 sao kiểm chứng độ bền thực tế.",
        },
        {
            "scene": 6,
            "phase": "CTA Chốt Đơn (38-45s)",
            "visual": f"Hiện thẻ giá ưu đãi {price_str} kèm mũi tên chỉ thẳng giỏ hàng góc trái.",
            "tts": f"Giá đang ưu đãi chỉ {price_str}, bấm ngay giỏ hàng góc trái trước khi hết deal!",
        },
    ]
    return {"product_name": req.product_name, "duration_sec": 45, "scenes": scenes}


@app.get("/api/video/projects")
def list_video_projects() -> dict[str, Any]:
    VIDEOFACTORY_DIR.mkdir(parents=True, exist_ok=True)
    projects = []
    for p in sorted(VIDEOFACTORY_DIR.iterdir()):
        if p.is_dir():
            projects.append({"name": p.name, "path": str(p), "files": [f.name for f in p.iterdir()]})
    return {"projects": projects}


@app.post("/api/sql/query")
def run_sql_query(req: SqlQueryRequest) -> dict[str, Any]:
    sql_clean = req.sql.strip()
    if not sql_clean.lower().startswith("select"):
        raise HTTPException(status_code=400, detail="Only read-only SELECT queries are allowed.")
    with get_conn(req.db) as conn:
        try:
            cur = conn.execute(sql_clean)
            cols = [d[0] for d in cur.description] if cur.description else []
            rows = [dict(r) for r in cur.fetchmany(100)]
            return {"columns": cols, "rows": rows, "count": len(rows)}
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
