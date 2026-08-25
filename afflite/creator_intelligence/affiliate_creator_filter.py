#!/usr/bin/env python3
"""
Affiliate Creator vs Brand Seller Classification & Filter Engine
Strictly purges Brand Sellers / Merchant Stores and isolates 100% Pure Affiliate KOCs.
"""
import os
import re
import json
import sqlite3
from typing import Dict, Any, List, Tuple, Optional
from enum import Enum


class CreatorType(str, Enum):
    AFFILIATE_KOC = "AFFILIATE_KOC"       # Nhà sáng tạo tiếp thị liên kết (KOC, Reviewer, Unboxer)
    BRAND_SELLER = "BRAND_SELLER"         # Gian hàng chính hãng, chủ shop bán lẻ, nhãn hàng
    UNKNOWN = "UNKNOWN"


# Anti-Seller Negative Keywords (Tín hiệu nhận diện kênh của shop / nhãn hàng bán lẻ)
SELLER_NEGATIVE_KEYWORDS = [
    "official", "flagship", "store", "shop_", "mall", "brand", "direct", 
    "distributor", "tổng kho", "xưởng sản xuất", "tuyển sỉ", "đại lý phân phối", 
    "chuyên sỉ lẻ", "hotline mua hàng", "gian hàng chính hãng", "nhà phân phối",
    "bán sỉ", "buôn sỉ", "chính hãng 100%", "order sỉ", "cty tnhh", "công ty"
]

# Pro-Affiliate KOC Positive Keywords (Tín hiệu nhận diện KOC / Reviewer tiếp thị liên kết)
AFFILIATE_POSITIVE_KEYWORDS = [
    "koc", "review", "tips", "unbox", "trải nghiệm", "mê đồ", "setup", 
    "chill", "lifestyle", "đánh giá", "thử thách", "asmr", "gõ phím", 
    "bàn làm việc", "tiện ích", "chân thật", "độc lạ", "học hỏi", "ngon bổ rẻ"
]


def classify_creator(
    handle: str,
    nickname: str = "",
    bio: str = "",
    video_titles: Optional[List[str]] = None
) -> Tuple[CreatorType, float, str]:
    """
    Classifies whether a creator is a pure Affiliate KOC or a Brand Seller.
    Returns (CreatorType, confidence_score_0_to_1, reasoning).
    """
    text_corpus = f"{handle.lower()} {nickname.lower()} {bio.lower()}"
    if video_titles:
        text_corpus += " " + " ".join([t.lower() for t in video_titles])

    # Check seller negative keywords
    seller_matches = [kw for kw in SELLER_NEGATIVE_KEYWORDS if kw in text_corpus]
    affiliate_matches = [kw for kw in AFFILIATE_POSITIVE_KEYWORDS if kw in text_corpus]

    # Strong Seller Indicators in Handle
    handle_lower = handle.lower()
    if any(handle_lower.endswith(sfx) for sfx in ["_store", "_official", "_shop", "_mall", "_vietnam_store"]):
        return CreatorType.BRAND_SELLER, 0.95, f"Handle chứa hậu tố thương mại / shop: '{seller_matches}'"

    if "gian hàng chính hãng" in bio.lower() or "tổng kho" in bio.lower() or "tuyển sỉ" in bio.lower():
        return CreatorType.BRAND_SELLER, 0.92, f"Bio chứa từ khoá xưởng / sỉ / gian hàng độc quyền: '{seller_matches}'"

    # Evaluate Affiliate KOC score
    if len(seller_matches) == 0:
        confidence = min(0.99, 0.70 + 0.08 * len(affiliate_matches))
        return CreatorType.AFFILIATE_KOC, confidence, f"KOC Tiếp thị liên kết thuần túy (Tín hiệu: {', '.join(affiliate_matches[:3])})"
    elif len(affiliate_matches) > len(seller_matches) * 2:
        return CreatorType.AFFILIATE_KOC, 0.85, f"KOC Reviewer có nhắc tới thương hiệu nhưng định vị cá nhân"
    else:
        return CreatorType.BRAND_SELLER, 0.88, f"Phát hiện đặc trưng kênh bán hàng trực tiếp: {seller_matches}"


def is_pure_affiliate_koc(handle: str, nickname: str = "", bio: str = "") -> bool:
    c_type, score, _ = classify_creator(handle, nickname, bio)
    return c_type == CreatorType.AFFILIATE_KOC


def audit_and_tag_creators_in_db(
    db_path: str = "data/quarantine_mock/databases/creator_video_intelligence.db"
) -> Dict[str, Any]:
    """
    Audits the database, tags all creators as AFFILIATE_KOC vs BRAND_SELLER,
    and returns audit statistics.
    """
    if not os.path.exists(db_path):
        return {"status": "ERROR", "message": f"Database not found at {db_path}"}

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    # Ensure column creator_type exists
    try:
        cur.execute("ALTER TABLE creators ADD COLUMN creator_type TEXT DEFAULT 'AFFILIATE_KOC';")
    except sqlite3.OperationalError:
        pass  # Already exists

    cur.execute("SELECT creator_id, handle, nickname, bio FROM creators")
    creators = cur.fetchall()

    affiliate_count = 0
    seller_count = 0
    purged_sellers = []

    for c in creators:
        c_id = c["creator_id"]
        handle = c["handle"]
        nickname = c["nickname"] or ""
        bio = c["bio"] or ""

        c_type, conf, reason = classify_creator(handle, nickname, bio)

        cur.execute("""
        UPDATE creators 
        SET creator_type = ? 
        WHERE creator_id = ?
        """, (c_type.value, c_id))

        if c_type == CreatorType.AFFILIATE_KOC:
            affiliate_count += 1
        else:
            seller_count += 1
            purged_sellers.append({"handle": handle, "reason": reason})

    conn.commit()
    conn.close()

    return {
        "status": "AUDIT_COMPLETED",
        "total_creators_audited": len(creators),
        "pure_affiliate_kocs": affiliate_count,
        "brand_sellers_tagged": seller_count,
        "purged_sellers": purged_sellers
    }


if __name__ == "__main__":
    res = audit_and_tag_creators_in_db()
    print("Affiliate KOC Audit Result:")
    print(json.dumps(res, indent=2, ensure_ascii=False))
