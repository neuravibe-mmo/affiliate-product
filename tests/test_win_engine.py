"""
Unit Tests for Datangon-Inspired Product Opportunity & Lifecycle Engine (afflite.win_engine).
Validates 4-State Lifecycle Matrix, 8-Pillar Scoring, 3-Tier Fallback, Policy Guard, and VideoFactory Integration.
"""
import pytest
import os
import json
from afflite.win_engine import (
    evaluate_product,
    scan_policy_risk,
    calculate_velocity_ratio,
    calculate_saturation_index,
    assess_ad_spending,
    calculate_commission_economics,
    impute_missing_product_fields,
    render_terminal_product_card
)
from afflite.video_factory_bridge import create_videofactory_project

# 1. Datangon Ground Truth Test 1: Khăn ướt LAMY -> VÀO NGAY (🟢)
def test_ground_truth_vao_ngay_lamy():
    product_data = {
        "product_name": "[GÓI TO] Combo 10 gói 100 tờ khăn ướt LAMY cao cấp",
        "category": "Mẹ & Bé / Khăn ướt",
        "price": 120000.0,
        "rating": 4.85,
        "total_sold": 76000,
        "orders_30d": 27200,
        "gmv_30d": 4800000000.0,
        "velocity_ratio": 1.16,
        "new_videos_ratio_30d": 0.44,
        "commission_rate": 0.10,
        "ad_spend_28d": 50000000.0,
        "roas_28d": 6.8
    }
    res = evaluate_product(product_data)
    assert res["badge"] == "VÀO NGAY"
    assert res["badge_color"] == "green"
    assert res["opportunity_score"] >= 75.0
    assert res["velocity_ratio"] == 1.16
    assert "Cơ hội đang mở" in res["market_insight"]
    assert res["recommended_hook_type"] == "SECRET_NEW_DISCOVERY"

# 2. Datangon Ground Truth Test 2: Khăn giấy TopGia -> ĐANG HOT (🟡)
def test_ground_truth_dang_hot_topgia():
    product_data = {
        "product_name": "Thùng 30 gói Khăn giấy rút TopGia chính hãng",
        "category": "Nhà cửa & Đời sống / Giấy ăn",
        "price": 149000.0,
        "rating": 4.92,
        "total_sold": 2100000,
        "orders_30d": 346500,
        "gmv_30d": 22500000000.0,
        "velocity_ratio": 0.87,
        "new_videos_ratio_30d": 0.32,
        "commission_rate": 0.08
    }
    res = evaluate_product(product_data)
    assert res["badge"] == "ĐANG HOT"
    assert res["badge_color"] == "yellow"
    assert "Thị trường lớn, đang bán chạy" in res["market_insight"]
    assert res["recommended_hook_type"] == "VIRAL_PROOF_COMPARISON"

# 3. Datangon Ground Truth Test 3: Nước tẩy bồn cầu Flashman -> NÉ RA (🔴)
def test_ground_truth_ne_ra_flashman():
    product_data = {
        "product_name": "Chai xịt tẩy bồn cầu siêu sạch Flashman 500ml",
        "category": "Vệ sinh nhà cửa",
        "price": 45000.0,
        "rating": 4.65,
        "total_sold": 1700000,
        "orders_30d": 1200,
        "gmv_30d": 54000000.0,
        "velocity_ratio": 0.92,
        "new_videos_ratio_30d": 0.01,  # Only 1% new videos -> Creator burnout
        "commission_rate": 0.05
    }
    res = evaluate_product(product_data)
    assert res["badge"] == "NÉ RA"
    assert res["badge_color"] == "red"
    assert "Từng hot, nay quá nhiều người bán" in res["market_insight"]
    assert res["opportunity_score"] < 50.0

# 4. Datangon Ground Truth Test 4: Đèn đội đầu D1-SK -> ĐANG GIẢM (⚪)
def test_ground_truth_dang_giam_headlight():
    product_data = {
        "product_name": "Đèn pin đội đầu siêu sáng D1-SK chống nước",
        "category": "Dụng cụ & Đèn pin",
        "price": 89000.0,
        "rating": 4.4,
        "total_sold": 45000,
        "orders_30d": 0,
        "gmv_30d": 0.0,
        "velocity_ratio": 0.02,
        "new_videos_ratio_30d": 0.0
    }
    res = evaluate_product(product_data)
    assert res["badge"] == "ĐANG GIẢM"
    assert res["badge_color"] == "grey"
    assert "Đang bán chậm lại" in res["market_insight"]
    assert res["opportunity_score"] < 30.0

# 5. Policy Risk Guard Gate Test
def test_policy_guard_high_risk():
    product_data = {
        "product_name": "Kem thuốc đặc trị trị dứt điểm mụn nám cam kết 100% auth tuồn",
        "category": "Mỹ phẩm đặc trị",
        "price": 250000.0,
        "total_sold": 5000,
        "orders_30d": 3000,
        "velocity_ratio": 1.5
    }
    res = evaluate_product(product_data)
    assert res["badge"] == "NÉ RA"
    assert res["policy_guard"]["policy_risk_level"] == "HIGH_RISK"
    assert res["policy_guard"]["is_safe"] is False
    assert len(res["policy_guard"]["violations"]) >= 2
    assert "vi phạm chính sách" in res["market_insight"]

# 6. Paid Ad Spend Trap Test
def test_paid_ad_fuel_trap():
    product_data = {
        "product_name": "Áo thun polo nam basic form rộng",
        "category": "Thời trang nam",
        "price": 199000.0,
        "total_sold": 100000,
        "orders_30d": 15000,
        "gmv_30d": 2985000000.0,
        "ad_spend_28d": 2600000000.0,  # 87% paid ad ratio!
        "roas_28d": 1.15
    }
    res = evaluate_product(product_data)
    assert res["badge"] == "NÉ RA"
    assert res["ad_spending"]["is_paid_fuel_trap"] is True
    assert "Shop đốt Ads quá nặng" in res["market_insight"]

# 7. 3-Tier Fallback & Imputation Resilience Test
def test_tier_2_native_fallback_missing_fastmoss():
    # Only minimal Shopee/TikTok native crawl data
    raw_ecom_data = {
        "title": "Bình giữ nhiệt Lock&Lock LHC4131 500ml",
        "sold_monthly": 4200,
        "total_sold": 18000,
        "price": 285000,
        "rating_star": 4.9,
        "total_reviews": 3500,
        "recent_reviews_30d": 950,
        "platform": "shopee"
    }
    res = evaluate_product(raw_ecom_data)
    assert res["fallback_tier"] == "TIER_2_NATIVE"
    assert res["velocity_ratio"] >= 0.7
    assert res["opportunity_score"] > 0
    assert len(res["imputed_fields"]) > 0

# 8. Terminal Rich Formatter Test
def test_terminal_formatter_output():
    product_data = {
        "product_name": "Combo 10 gói khăn ướt LAMY",
        "category": "Mẹ & Bé",
        "price": 120000.0,
        "rating": 4.85,
        "total_sold": 76000,
        "orders_30d": 27200,
        "velocity_ratio": 1.16,
        "commission_rate": 0.10
    }
    res = evaluate_product(product_data)
    card_str = render_terminal_product_card(res)
    assert "VÀO NGAY" in card_str
    assert "1.16x" in card_str

# 9. VideoFactory Bridge Integration Test
def test_videofactory_bridge_with_win_engine(tmp_path):
    # Test video factory bridge with mock or existing product
    vf_dir = str(tmp_path / "video-projects")
    os.makedirs(vf_dir, exist_ok=True)
    
    res = create_videofactory_project("prod_shopee_led_desk_lamp", vf_dir=vf_dir)
    assert res["status"] == "success"
    assert "opportunity_badge" in res
    assert res["opportunity_badge"] in ["VÀO NGAY", "ĐANG HOT", "NÉ RA", "ĐANG GIẢM"]
    
    # Verify project.json and meta.json exist with opportunity_evaluation
    proj_json_path = os.path.join(res["project_path"], "project.json")
    assert os.path.exists(proj_json_path)
    with open(proj_json_path, "r", encoding="utf-8") as f:
        meta = json.load(f)
        assert "opportunity_evaluation" in meta
        assert meta["opportunity_evaluation"]["badge"] == res["opportunity_badge"]
