"""
Policy Guard: Scans products for TikTok Shop / Shopee policy risks and restricted claims.
Detects prohibited keywords, exaggerated marketing claims, counterfeit indicators, and dangerous categories.
"""
import re
from typing import Dict, List, Any

# Exaggerated medical/cosmetic claims prohibited on TikTok Shop & Shopee
PROHIBITED_MEDICAL_CLAIMS = [
    r"trị dứt điểm",
    r"chữa khỏi hoàn toàn",
    r"thuốc đặc trị",
    r"đặc trị tận gốc",
    r"cam kết 100%",
    r"hiệu quả 100%",
    r"khỏi hẳn",
    r"giảm cân cấp tốc",
    r"trắng da sau 1 đêm",
    r"trắng cấp tốc",
    r"tăng chiều cao cấp tốc",
    r"thay thế thuốc chữa bệnh",
]

# Counterfeit / Intellectual Property violations
COUNTERFEIT_KEYWORDS = [
    r"hàng rep 1:1",
    r"rep 1:1",
    r"super fake",
    r"auth tuồn",
    r"tuồn auth",
    r"hàng f1",
    r"f1 chuẩn auth",
    r"hàng xuất dư xịn sò",
    r"nhái",
]

# Restricted / High-risk categories & substances
RESTRICTED_SUBSTANCES = [
    r"chất gây nghiện",
    r"hóa chất độc hại",
    r"vũ khí",
    r"dao kiếm",
    r"súng",
    r"thuốc kích dục",
    r"bóng cười",
]

def scan_policy_risk(product_name: str, description: str = "", category: str = "") -> Dict[str, Any]:
    """
    Scans product title, description, and category for compliance risks.
    
    Returns:
        Dict containing:
            - policy_risk_level: 'LOW_RISK' | 'MEDIUM_RISK' | 'HIGH_RISK'
            - safety_score: float (0.0 to 100.0)
            - is_safe: bool
            - violations: List[str]
            - warnings: List[str]
    """
    text_to_scan = f"{product_name} {description} {category}".lower()
    violations: List[str] = []
    warnings: List[str] = []
    
    # 1. Check Prohibited Medical Claims
    for pattern in PROHIBITED_MEDICAL_CLAIMS:
        if re.search(pattern, text_to_scan, re.IGNORECASE):
            violations.append(f"Tuyên bố công dụng y tế/mỹ phẩm bị cấm: '{pattern}'")
            
    # 2. Check Counterfeit / IP Violations
    for pattern in COUNTERFEIT_KEYWORDS:
        if re.search(pattern, text_to_scan, re.IGNORECASE):
            violations.append(f"Dấu hiệu vi phạm bản quyền / hàng giả nhái: '{pattern}'")
            
    # 3. Check Restricted Substances
    for pattern in RESTRICTED_SUBSTANCES:
        if re.search(pattern, text_to_scan, re.IGNORECASE):
            violations.append(f"Sản phẩm thuộc danh mục cấm/kiểm soát gắt gao: '{pattern}'")
            
    # 4. Check Sensitive Categories that require special paperwork
    sensitive_cats = ["thực phẩm chức năng", "thuốc", "y tế", "hóa chất"]
    for cat in sensitive_cats:
        if cat in category.lower():
            warnings.append(f"Ngành hàng nhạy cảm ({category}): Cần giấy công bố hợp quy và cẩn trọng kịch bản video.")

    # Calculate Safety Score (0 - 100)
    if violations:
        safety_score = max(10.0, 100.0 - (len(violations) * 35.0))
        risk_level = "HIGH_RISK" if len(violations) >= 2 or safety_score < 50 else "MEDIUM_RISK"
        is_safe = False
    elif warnings:
        safety_score = max(70.0, 100.0 - (len(warnings) * 15.0))
        risk_level = "MEDIUM_RISK"
        is_safe = True
    else:
        safety_score = 100.0
        risk_level = "LOW_RISK"
        is_safe = True

    return {
        "policy_risk_level": risk_level,
        "safety_score": round(safety_score, 1),
        "is_safe": is_safe,
        "violations": violations,
        "warnings": warnings,
        "recommendation": (
            "An toàn để gắn link và chạy video affiliate."
            if is_safe and risk_level == "LOW_RISK"
            else "Cẩn thận từ ngữ trong kịch bản và tiêu đề video để tránh bị quét gậy."
            if is_safe
            else "CẢNH BÁO: Sản phẩm có nguy cơ vi phạm chính sách cao. Khuyến nghị NÉ RA."
        )
    }
