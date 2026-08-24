"""
Imputation: 3-Tier Fallback & Proxy Estimators for missing e-commerce intelligence fields.
Ensures the Win Engine never crashes when FastMoss is unavailable or fields are absent.
"""
from typing import Dict, Any, List

# Category benchmark commission rates for fallback imputation
CATEGORY_BENCHMARK_COMMISSION = {
    "thời trang": 12.0,
    "mỹ phẩm": 12.0,
    "làm đẹp": 10.0,
    "chăm sóc cá nhân": 10.0,
    "sức khỏe": 10.0,
    "nhà cửa": 8.0,
    "đời sống": 8.0,
    "tiện ích": 8.0,
    "đồ gia dụng": 8.0,
    "mẹ & bé": 8.0,
    "thực phẩm": 8.0,
    "đồ ăn": 8.0,
    "điện tử": 4.0,
    "phụ kiện": 8.0,
    "công nghệ": 4.0,
}

def get_category_benchmark_commission(category: str) -> float:
    cat_lower = (category or "").lower()
    for k, v in CATEGORY_BENCHMARK_COMMISSION.items():
        if k in cat_lower:
            return v
    return 8.0  # Default 8%

def impute_missing_product_fields(raw_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyzes raw input data, detects missing metrics, and populates proxy estimates.
    
    Determines Fallback Tier:
        - TIER_1_FASTMOSS: Has FastMoss live GMV, video metrics, ad spend.
        - TIER_2_NATIVE: Has Shopee/TikTok public metrics (monthly sold, rating, reviews).
        - TIER_3_CACHE: Minimal cached or estimated data.
    """
    data = dict(raw_data)
    imputed_fields: List[str] = []
    
    # 1. Price & Currency
    price = data.get("price") or data.get("price_min") or 0.0
    if isinstance(price, (int, float)) and price > 0:
        data["price"] = float(price)
    else:
        data["price"] = 150000.0  # Default average price
        imputed_fields.append("price")

    # 2. Total Sold & 30-Day Orders
    total_sold = data.get("total_sold") or data.get("sales_count") or 0
    orders_30d = data.get("orders_30d") or data.get("sold_monthly") or data.get("monthly_sold") or 0
    
    # If orders_30d is missing but gmv_30d exists
    gmv_30d = data.get("gmv_30d") or data.get("gmv_28d") or 0.0
    if orders_30d == 0 and gmv_30d > 0 and data["price"] > 0:
        orders_30d = int(gmv_30d / data["price"])
        imputed_fields.append("orders_30d")
        
    data["total_sold"] = int(total_sold)
    data["orders_30d"] = int(orders_30d)
    
    # 3. GMV 30d
    if gmv_30d > 0:
        data["gmv_30d"] = float(gmv_30d)
    else:
        data["gmv_30d"] = float(orders_30d * data["price"])
        if orders_30d > 0:
            imputed_fields.append("gmv_30d")

    # 4. Growth Velocity Ratio
    raw_v = data.get("velocity_ratio") or data.get("growth_velocity") or data.get("velocity")
    if raw_v is not None and float(raw_v) > 0:
        data["velocity_ratio"] = round(float(raw_v), 2)
    else:
        # Impute velocity from 30d orders vs total sold
        if total_sold > 0 and orders_30d > 0:
            est_v = round(orders_30d / max(1.0, total_sold / 3.0), 2)
            data["velocity_ratio"] = min(3.5, est_v)
        elif orders_30d > 0:
            data["velocity_ratio"] = 1.25  # Healthy emerging
        else:
            data["velocity_ratio"] = 0.02  # Inactive
        imputed_fields.append("velocity_ratio")

    # 5. Video Metrics & Freshness Ratio (Proxy via Review Velocity if absent)
    new_vid_ratio = data.get("new_videos_ratio_30d") or data.get("video_new_ratio_30n")
    if new_vid_ratio is not None:
        # Convert e.g. 44% (0.44 or 44) to decimal 0.44
        ratio = float(new_vid_ratio)
        data["new_videos_ratio_30d"] = (ratio / 100.0) if ratio > 1.0 else ratio
    else:
        # Proxy via Review Velocity: recent reviews / total reviews
        total_rev = data.get("review_count") or data.get("total_reviews") or 0
        recent_rev = data.get("recent_reviews_30d") or 0
        if total_rev > 0 and recent_rev > 0:
            data["new_videos_ratio_30d"] = min(0.80, round(recent_rev / total_rev, 2))
        else:
            # Fallback estimation based on velocity
            v = data["velocity_ratio"]
            if v >= 1.2:
                data["new_videos_ratio_30d"] = 0.45
            elif v >= 0.8:
                data["new_videos_ratio_30d"] = 0.25
            else:
                data["new_videos_ratio_30d"] = 0.05
        imputed_fields.append("new_videos_ratio_30d")

    # 6. Commission Rate
    comm = data.get("commission_rate") or data.get("commission") or data.get("rate")
    if comm is not None and float(comm) > 0:
        c = float(comm)
        data["commission_rate"] = (c / 100.0) if c > 1.0 else c
    else:
        cat = data.get("category") or data.get("category_name") or ""
        benchmark_pct = get_category_benchmark_commission(cat)
        data["commission_rate"] = benchmark_pct / 100.0
        imputed_fields.append("commission_rate")

    # 7. Rating
    rating = data.get("rating") or data.get("rating_star") or data.get("star") or 4.7
    data["rating"] = min(5.0, max(1.0, float(rating)))

    # Determine Fallback Tier
    if "ad_spend_28d" in data or "video_new_ratio_30n" in raw_data or "benchmark_videos" in data:
        fallback_tier = "TIER_1_FASTMOSS"
    elif "sold_monthly" in raw_data or "review_count" in raw_data or "shopee" in str(data.get("platform", "")).lower():
        fallback_tier = "TIER_2_NATIVE"
    else:
        fallback_tier = "TIER_3_CACHE"

    data["_imputed_fields"] = imputed_fields
    data["_fallback_tier"] = fallback_tier
    return data
