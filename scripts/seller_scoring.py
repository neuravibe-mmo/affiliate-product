#!/usr/bin/env python3
"""
AI Seller Health & Reputation Scoring Engine
Evaluates 5 core pillars of shop quality, customer satisfaction, operational reliability, and risk factors.
"""

def calculate_seller_health_score(shop_data, rating_analytics=None):
    """
    Computes a 1.0 to 10.0 Health Score based on 5 weighted pillars:
    - Rating Quality (30%)
    - Customer Service & Response (20%)
    - Brand Credibility & Badges (20%)
    - Fulfillment & Cancellation (15%)
    - Dispute & Negative Feedback Handling (15%)
    """
    ra = rating_analytics or {}

    # 1. Rating Quality (30%)
    star = float(shop_data.get("rating_star", 5.0))
    rating_bad = int(shop_data.get("rating_bad", 0))
    rating_good = int(shop_data.get("rating_good", 0))
    total_ratings = max(1, rating_bad + rating_good + int(shop_data.get("rating_normal", 0)))
    bad_ratio = rating_bad / total_ratings

    score_rating = min(10.0, max(0.0, (star / 5.0) * 10.0 - (bad_ratio * 40.0)))

    # 2. Customer Service & Response (20%)
    resp_rate = float(shop_data.get("response_rate", 100))
    resp_time_sec = int(shop_data.get("response_time_seconds", 300))

    score_response = (resp_rate / 100.0) * 7.0
    if resp_time_sec <= 600: # <= 10 mins
        score_response += 3.0
    elif resp_time_sec <= 3600: # <= 1 hour
        score_response += 2.0
    else:
        score_response += 1.0
    score_response = min(10.0, max(0.0, score_response))

    # 3. Brand Credibility & Badges (20%)
    score_credibility = 4.0 # baseline
    if shop_data.get("is_official_shop"): # Shopee Mall
        score_credibility += 2.5
    elif shop_data.get("is_preferred_plus"): # Shop Yêu Thích+
        score_credibility += 1.5

    if shop_data.get("is_shopee_verified"):
        score_credibility += 0.5

    followers = int(shop_data.get("follower_count", 0))
    if followers >= 100000:
        score_credibility += 1.5
    elif followers >= 10000:
        score_credibility += 1.0
    elif followers >= 1000:
        score_credibility += 0.5

    years = float(shop_data.get("operational_years", 1.0))
    if years >= 3.0:
        score_credibility += 1.5
    elif years >= 1.0:
        score_credibility += 1.0
    score_credibility = min(10.0, max(0.0, score_credibility))

    # 4. Fulfillment & Cancellation (15%)
    cancel_rate = float(shop_data.get("cancellation_rate", 0.0))
    score_fulfillment = max(0.0, 10.0 - (cancel_rate * 1.5))

    # 5. Dispute & Complaint Handling (15%)
    dispute_attitude = ra.get("seller_dispute_attitude", "Professional/Supportive")
    critical_risks = ra.get("critical_risk_flags", "None")

    if dispute_attitude == "Professional/Supportive":
        score_dispute = 9.5
    elif dispute_attitude == "Automated Bot":
        score_dispute = 6.0
    else: # Blaming Customer
        score_dispute = 3.0

    # Check for severe critical risks (cháy, nổ, khói, hàng giả)
    has_severe_risk = False
    if critical_risks and critical_risks != "None":
        has_severe_risk = True
        score_dispute = min(score_dispute, 2.0)

    # Weighted Overall Score
    health_score = (
        score_rating * 0.30 +
        score_response * 0.20 +
        score_credibility * 0.20 +
        score_fulfillment * 0.15 +
        score_dispute * 0.15
    )
    health_score = round(min(10.0, max(1.0, health_score)), 1)

    if health_score >= 8.5 and not has_severe_risk:
        risk_level = "LOW_RISK"
        recommendation = "✅ Gian hàng uy tín cao, vận hành xuất sắc. Rất an toàn để liên kết làm Affiliate hoặc chạy Ads."
    elif health_score >= 6.5 and not has_severe_risk:
        risk_level = "MEDIUM_RISK"
        recommendation = "⚠️ Gian hàng mức độ trung bình khá. Cần lưu ý theo dõi các khiếu nại về đóng gói/vận chuyển."
    else:
        risk_level = "HIGH_RISK"
        recommendation = "🚨 Rủi ro cao! Gian hàng có khiếu nại nghiêm trọng hoặc dịch vụ chăm sóc khách hàng kém."

    return {
        "health_score": health_score,
        "risk_level": risk_level,
        "recommendation": recommendation,
        "breakdown": {
            "rating_quality": round(score_rating, 1),
            "customer_service": round(score_response, 1),
            "brand_credibility": round(score_credibility, 1),
            "fulfillment": round(score_fulfillment, 1),
            "dispute_handling": round(score_dispute, 1)
        }
    }

if __name__ == "__main__":
    test_shop = {
        "is_official_shop": 1,
        "is_shopee_verified": 1,
        "follower_count": 134900,
        "rating_star": 4.91,
        "rating_good": 56322,
        "rating_bad": 448,
        "response_rate": 100,
        "response_time_seconds": 346,
        "operational_years": 3.0
    }
    test_ra = {"seller_dispute_attitude": "Professional/Supportive", "critical_risk_flags": "None"}
    print(calculate_seller_health_score(test_shop, test_ra))
