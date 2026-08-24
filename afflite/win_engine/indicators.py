"""
Indicators: Core mathematical metrics calculation for e-commerce affiliate opportunity analysis.
Calculates Velocity, Saturation Index, Ad Spend Assessment, and Commission Economics.
"""
import math
from typing import Dict, Any, Optional

def calculate_velocity_ratio(
    orders_30d: float,
    total_sold: float,
    active_months: float = 3.0,
    raw_velocity: Optional[float] = None
) -> float:
    """
    Calculates Growth Velocity Ratio (V).
    If raw_velocity (e.g. from FastMoss/Datangon) is provided, validates and returns it.
    Otherwise computes V = orders_30d / monthly_average_baseline.
    """
    if raw_velocity is not None and raw_velocity >= 0.0:
        return round(float(raw_velocity), 2)
    
    if orders_30d <= 0:
        return 0.0
    
    if total_sold <= 0:
        # New product with 30d orders only -> High early velocity
        return 1.50
    
    months = max(1.0, active_months)
    monthly_baseline = max(1.0, total_sold / months)
    velocity = orders_30d / monthly_baseline
    return round(max(0.0, min(5.0, velocity)), 2)

def calculate_saturation_index(
    total_videos: float,
    orders_30d: float,
    new_videos_ratio_30d: float = 0.30
) -> Dict[str, Any]:
    """
    Calculates Content Saturation Index (Sc) and Creator Competition Level.
    
    Sc = total_videos / max(1, orders_30d)
    Lower Sc means higher order conversion per video (Blue Ocean).
    Higher Sc means high competition / ad fatigue.
    """
    vids = max(0.0, float(total_videos))
    orders = max(1.0, float(orders_30d))
    
    raw_sc = vids / orders
    
    # Saturation levels
    if raw_sc < 0.05:
        level = "LOW"
        desc = "Cạnh tranh thấp (Đại dương xanh), ít video nhưng nhiều đơn."
        saturation_score = 90.0
    elif raw_sc <= 0.20:
        level = "MODERATE"
        desc = "Cạnh tranh vừa phải, thị trường sôi động."
        saturation_score = 70.0
    else:
        level = "HIGH"
        desc = "Cạnh tranh rất gay gắt, quá nhiều video tranh giành số đơn."
        saturation_score = 30.0

    # Creator Freshness: Adjust if new creators are still jumping in
    if new_videos_ratio_30d >= 0.30:
        freshness_label = "ACTIVE_NEW_CREATORS"
    elif new_videos_ratio_30d >= 0.15:
        freshness_label = "STABLE"
    else:
        freshness_label = "CREATOR_EXODUS"

    return {
        "saturation_index": round(raw_sc, 4),
        "competition_level": level,
        "saturation_score": saturation_score,
        "freshness_label": freshness_label,
        "description": desc
    }

def assess_ad_spending(
    ad_spend_28d_vnd: float = 0.0,
    revenue_28d_vnd: float = 0.0,
    shop_ads_video_ratio: Optional[float] = None,
    raw_roas: Optional[float] = None
) -> Dict[str, Any]:
    """
    Evaluates whether the GMV is powered by Organic Creator Traffic or Paid Ad Fuel.
    
    Returns:
        - ad_dependency: 'ORGANIC_DOMINANT' | 'BALANCED' | 'PAID_ADS_HEAVY'
        - roas: float
        - is_paid_fuel_trap: bool (True if shop burns huge ads with low organic yield)
        - ad_score: float (0 - 100)
    """
    spend = max(0.0, float(ad_spend_28d_vnd))
    rev = max(0.0, float(revenue_28d_vnd))
    
    if raw_roas is not None and raw_roas > 0:
        roas = float(raw_roas)
    elif spend > 0 and rev > 0:
        roas = round(rev / spend, 2)
    else:
        roas = 0.0

    paid_ratio = (spend / rev) if rev > 0 else 0.0
    
    # Check fallback proxy if ad_spend is 0 but shop_ads_video_ratio is given
    if spend == 0 and shop_ads_video_ratio is not None:
        paid_ratio = min(1.0, shop_ads_video_ratio)

    if spend == 0 and roas == 0 and shop_ads_video_ratio is None:
        # No ad data available -> Neutral organic assumption
        dependency = "ORGANIC_DOMINANT"
        is_trap = False
        ad_score = 85.0
        desc = "Doanh số chủ yếu từ lượng xem và mua tự nhiên (Organic Traffic)."
    elif paid_ratio < 0.25 or roas >= 4.0:
        dependency = "ORGANIC_DOMINANT"
        is_trap = False
        ad_score = 95.0
        desc = f"Hiệu quả tự nhiên rất mạnh (ROAS {roas}x, chi phí Ads thấp)."
    elif paid_ratio <= 0.60 or roas >= 2.0:
        dependency = "BALANCED"
        is_trap = False
        ad_score = 75.0
        desc = f"Cân bằng giữa Ads và Organic (ROAS {roas}x)."
    else:
        dependency = "PAID_ADS_HEAVY"
        is_trap = True
        ad_score = 30.0
        desc = f"CẢNH BÁO: Doanh số phụ thuộc quảng cáo quá lớn (Paid ratio {paid_ratio*100:.0f}%, ROAS thấp {roas}x). KOC tự nhiên khó có đơn."

    return {
        "ad_dependency": dependency,
        "roas": roas,
        "paid_revenue_ratio": round(paid_ratio, 2),
        "is_paid_fuel_trap": is_trap,
        "ad_score": ad_score,
        "description": desc
    }

def calculate_commission_economics(
    price_vnd: float,
    commission_rate: float
) -> Dict[str, Any]:
    """
    Evaluates creator financial yield per sold unit and overall economic score.
    """
    price = max(0.0, float(price_vnd))
    rate = max(0.0, float(commission_rate))
    
    # Rate can be either decimal 0.10 or percentage 10.0
    rate_pct = rate if rate > 1.0 else rate * 100.0
    rate_dec = rate_pct / 100.0
    
    payout_vnd = price * rate_dec
    
    if payout_vnd >= 50000:
        tier = "VERY_HIGH"
        score = 100.0
    elif payout_vnd >= 20000:
        tier = "HIGH"
        score = 85.0
    elif payout_vnd >= 8000:
        tier = "MODERATE"
        score = 65.0
    else:
        tier = "LOW"
        score = 35.0

    return {
        "price_vnd": price,
        "commission_rate_pct": round(rate_pct, 1),
        "payout_per_unit_vnd": round(payout_vnd, 0),
        "commission_tier": tier,
        "economics_score": score
    }
