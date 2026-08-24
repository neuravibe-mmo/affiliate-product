"""
Classifier: The 8-Pillar Decision Matrix & Opportunity Engine for E-commerce Affiliate Products.
Classifies products into 4 Datangon-style states: VÀO NGAY, ĐANG HOT, NÉ RA, ĐANG GIẢM.
"""
from typing import Dict, Any, Optional
from .policy_guard import scan_policy_risk
from .indicators import (
    calculate_velocity_ratio,
    calculate_saturation_index,
    assess_ad_spending,
    calculate_commission_economics
)
from .imputation import impute_missing_product_fields
from .exceptions import detect_anomaly_spike, detect_early_emerging_product, sanitize_math_bounds

def evaluate_product(raw_product_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Evaluates an e-commerce affiliate product against the 8-pillar scoring matrix.
    
    Returns structured opportunity analysis with:
        - badge: 'VÀO NGAY' | 'ĐANG HOT' | 'NÉ RA' | 'ĐANG GIẢM'
        - badge_color: 'green' | 'yellow' | 'red' | 'grey'
        - opportunity_score: float (0.0 to 100.0)
        - market_insight: str
        - recommended_hook_type: str
        - suggested_hook_line: str
        - metrics_breakdown: detailed indicators
    """
    # 1. Impute & Normalize Data
    data = impute_missing_product_fields(raw_product_data)
    
    product_name = data.get("product_name") or data.get("name") or data.get("title") or "Sản phẩm Affiliate"
    category = data.get("category") or data.get("category_name") or ""
    description = data.get("description") or ""
    
    orders_30d = float(data.get("orders_30d", 0))
    total_sold = float(data.get("total_sold", 0))
    gmv_30d = float(data.get("gmv_30d", 0))
    price = float(data.get("price", 100000))
    rating = float(data.get("rating", 4.7))
    new_vid_ratio = float(data.get("new_videos_ratio_30d", 0.30))
    comm_rate = float(data.get("commission_rate", 0.08))
    
    # 2. Pillar 1: Policy Safety Scan
    policy_res = scan_policy_risk(product_name, description, category)
    
    # 3. Pillar 2: Growth Velocity Ratio
    raw_v = data.get("velocity_ratio")
    velocity = calculate_velocity_ratio(orders_30d, total_sold, active_months=3.0, raw_velocity=raw_v)
    
    # 4. Pillar 3: Content Saturation & Creator Freshness
    total_vids = data.get("total_videos") or (orders_30d * 0.08)
    sat_res = calculate_saturation_index(total_vids, orders_30d, new_vid_ratio)
    
    # 5. Pillar 4: Ad Spending & Paid GMV Assessment
    ad_spend = data.get("ad_spend_28d") or data.get("ad_spend") or 0.0
    ad_res = assess_ad_spending(ad_spend_28d_vnd=ad_spend, revenue_28d_vnd=gmv_30d, raw_roas=data.get("roas_28d"))
    
    # 6. Pillar 5: Commission Economics
    econ_res = calculate_commission_economics(price, comm_rate)
    
    # 7. Pillar 6: Exception & Anomaly Checks
    spike_res = detect_anomaly_spike(orders_30d, total_sold)
    emerging_res = detect_early_emerging_product(total_sold, orders_30d)

    # 8. Decision Matrix: 4-State Lifecycle Classification
    # Priority A: Policy Risk Gate
    if policy_res["policy_risk_level"] == "HIGH_RISK":
        badge = "NÉ RA"
        badge_color = "red"
        insight = "CẢNH BÁO: Sản phẩm có nguy cơ vi phạm chính sách / Khóa giỏ hàng rất cao."
        hook_type = "POLICY_RISK_WARNING"
        hook_line = "Cảnh báo: Không nên gắn link sản phẩm này để tránh rủi ro cho kênh."

    # Priority B: Paid Ads Fuel Trap
    elif ad_res["is_paid_fuel_trap"]:
        badge = "NÉ RA"
        badge_color = "red"
        insight = "Từng hot, nay quá nhiều người bán, thu nhập mỗi creator đã thấp (Shop đốt Ads quá nặng, KOC tự nhiên khó ăn)."
        hook_type = "SATURATION_WARNING"
        hook_line = "Thị trường bị chiếm lĩnh bởi quảng cáo trả phí của shop."

    # Priority C: Zombie / Inactive Drop (Đang giảm)
    elif velocity < 0.10 or (orders_30d < 50 and total_sold > 500 and velocity < 0.30):
        badge = "ĐANG GIẢM"
        badge_color = "grey"
        insight = "Đang bán chậm lại, gần như không có đơn trong 30 ngày qua."
        hook_type = "INACTIVE_NO_VIDEO"
        hook_line = "Sản phẩm đã qua giai đoạn thanh khoản, không khuyến nghị làm video."

    # Priority D: Saturated Decay / Creator Burnout (Né ra)
    elif (total_sold >= 20000 and velocity < 1.00 and (new_vid_ratio < 0.20 or sat_res["competition_level"] == "HIGH")) or (velocity < 0.70 and total_sold >= 10000):
        badge = "NÉ RA"
        badge_color = "red"
        insight = "Từng hot, nay quá nhiều người bán, thu nhập mỗi creator đã thấp."
        hook_type = "SATURATION_WARNING"
        hook_line = "Thị trường đã bão hòa nội dung, cần góc quay hoàn toàn đột phá nếu muốn cạnh tranh."

    # Priority E: Early Win / Blue Ocean (Vào ngay)
    elif (velocity >= 1.10 and rating >= 4.2 and (new_vid_ratio >= 0.20 or total_sold < 50000)) or emerging_res["is_early_emerging"]:
        badge = "VÀO NGAY"
        badge_color = "green"
        insight = "Cơ hội đang mở: nhu cầu tăng, còn ít người bán — vào sớm có lợi thế."
        hook_type = "SECRET_NEW_DISCOVERY"
        hook_line = f"Phát hiện món đồ mới toanh giải quyết nỗi đau cho tệp khách mà 90% mọi người chưa biết..."

    # Priority F: Market Peak High Liquidity (Đang hot)
    elif (gmv_30d >= 1000000000 or orders_30d >= 10000) and total_sold >= 50000 and velocity >= 0.85:
        badge = "ĐANG HOT"
        badge_color = "yellow"
        insight = "Thị trường lớn, đang bán chạy — nhưng cạnh tranh cũng cao hơn."
        hook_type = "VIRAL_PROOF_COMPARISON"
        hook_line = f"Tại sao món này bán được hơn {int(orders_30d):,} cái trong tháng qua? Có thực sự tốt như đồn?"

    # Fallback Rules
    elif velocity >= 1.10:
        badge = "VÀO NGAY"
        badge_color = "green"
        insight = "Cơ hội đang mở: nhu cầu tăng, còn ít người bán — vào sớm có lợi thế."
        hook_type = "SECRET_NEW_DISCOVERY"
        hook_line = "Khám phá giải pháp mới đang tăng trưởng đơn hàng nhanh chóng."
    elif velocity >= 0.80:
        badge = "ĐANG HOT"
        badge_color = "yellow"
        insight = "Thị trường lớn, đang bán chạy — nhưng cạnh tranh cũng cao hơn."
        hook_type = "VIRAL_PROOF_COMPARISON"
        hook_line = "Review kiểm chứng sản phẩm bán chạy top đầu ngành."
    else:
        badge = "NÉ RA"
        badge_color = "red"
        insight = "Từng hot, nay quá nhiều người bán, thu nhập mỗi creator đã thấp."
        hook_type = "SATURATION_WARNING"
        hook_line = "Tốc độ bán đang chậm lại so với giai đoạn trước."

    # 9. Calculate Composite Opportunity Score (0 - 100)
    # Velocity Score Component (Max 100 at V=1.6x)
    vel_score = min(100.0, max(10.0, (velocity / 1.5) * 100.0))
    # Safety Component
    safe_score = policy_res["safety_score"]
    # Ad Component
    ad_score = ad_res["ad_score"]
    # Saturation Component
    sat_score = sat_res["saturation_score"]
    # Economics Component
    econ_score = econ_res["economics_score"]
    # Rating Component
    rating_score = min(100.0, max(20.0, (rating / 5.0) * 100.0))

    composite_score = (
        vel_score * 0.30 +
        ad_score * 0.20 +
        sat_score * 0.15 +
        safe_score * 0.15 +
        econ_score * 0.10 +
        rating_score * 0.10
    )

    # Penalty for Né ra and Đang giảm
    if badge == "NÉ RA":
        composite_score = min(49.0, composite_score * 0.6)
    elif badge == "ĐANG GIẢM":
        composite_score = min(25.0, composite_score * 0.3)
    elif badge == "VÀO NGAY":
        composite_score = max(75.0, composite_score)

    return {
        "product_name": product_name,
        "category": category,
        "price_vnd": price,
        "rating": rating,
        "total_sold": int(total_sold),
        "orders_30d": int(orders_30d),
        "gmv_30d_vnd": gmv_30d,
        "velocity_ratio": velocity,
        "new_videos_ratio_30d": round(new_vid_ratio, 2),
        "commission_rate_pct": econ_res["commission_rate_pct"],
        "payout_per_unit_vnd": econ_res["payout_per_unit_vnd"],
        
        # Classification Core
        "badge": badge,
        "badge_color": badge_color,
        "opportunity_score": round(composite_score, 1),
        "market_insight": insight,
        "recommended_hook_type": hook_type,
        "suggested_hook_line": hook_line,
        
        # Breakdown Pillars
        "policy_guard": policy_res,
        "ad_spending": ad_res,
        "saturation": sat_res,
        "economics": econ_res,
        "anomaly": spike_res,
        "emerging": emerging_res,
        "fallback_tier": data.get("_fallback_tier", "TIER_1_FASTMOSS"),
        "imputed_fields": data.get("_imputed_fields", [])
    }
