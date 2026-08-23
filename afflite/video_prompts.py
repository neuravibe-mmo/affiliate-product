#!/usr/bin/env python3
"""
AffLite AI Video Prompt & Script Generator
Transforms SQLite product intelligence, curated reviews, and top TikTok creator hooks
into high-converting 45s AI video scripts ready for 'affvideo', VideoFactory (AIEV), and Google Flow (Veo 3.1).
"""
import sqlite3
from typing import Optional, Dict, Any, List

from .db import get_connection
from .tiktok_creator_crawler import get_tiktok_creator_detail, get_tiktok_creator_videos


def generate_video_prompt_package(product_id: str) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    prod = cursor.fetchone()
    if not prod:
        conn.close()
        return {"error": f"Product '{product_id}' not found."}
        
    cursor.execute("SELECT * FROM ai_marketing_insights WHERE product_id = ?", (product_id,))
    insights = cursor.fetchone()
    
    cursor.execute("SELECT * FROM product_reviews WHERE product_id = ? AND media_type != 'none' ORDER BY ai_usefulness_score DESC LIMIT 3", (product_id,))
    reviews = cursor.fetchall()
    
    cursor.execute("SELECT * FROM product_variants WHERE product_id = ?", (product_id,))
    variants = cursor.fetchall()
    
    conn.close()
    
    # Generate 6-Scene Video Storyboard
    scenes = [
        {
            "scene_num": 1,
            "duration": "3s",
            "shot_type": "Hook / Problem Demonstration",
            "visual_prompt_veo": f"Extreme close-up shot of a smartphone camera recording in a dark room with poor lighting, harsh unflattering shadows, skin looking pale, cinematic lighting frustration.",
            "voiceover_vi": insights["hook_drama"] if insights else f"Dừng lại ngay nếu bạn đang quay video thiếu sáng như thế này!"
        },
        {
            "scene_num": 2,
            "duration": "6s",
            "shot_type": "Product Reveal / Hero Shot",
            "visual_prompt_veo": f"Smooth gliding macro camera pan around {prod['product_name']}, sleek modern gadget turning on with vibrant 360 degree RGB light glowing smoothly, 8k photorealistic.",
            "voiceover_vi": f"Chỉ với một cục đèn nhỏ gọn bỏ túi này, mọi khung hình của bạn sẽ sáng rực rỡ như studio chuyên nghiệp!"
        },
        {
            "scene_num": 3,
            "duration": "10s",
            "shot_type": "Key Feature & Magnet Demonstration",
            "visual_prompt_veo": f"Hand snaps the magnetic back of the mini RGB light firmly onto a metallic shelf, adjusting color temperature from warm 2500K golden hour to crisp 9000K daylight.",
            "voiceover_vi": "Mặt lưng hít nam châm cực chắc dính vào mọi bề mặt, tùy chỉnh 360 màu RGB và dải sáng CRI 95 chuẩn màu da không lo bị bợt."
        },
        {
            "scene_num": 4,
            "duration": "10s",
            "shot_type": "Social Proof / User Review Callout",
            "visual_prompt_veo": f"Split screen showing real customer review quote and side-by-side comparison of bright clear skin on live camera.",
            "voiceover_vi": f"Hơn {prod['total_sold']:,} người đã mua và đánh giá 5 sao: 'Pin trâu dùng 10 tiếng, quay đêm hay livestream đều nét căng!'"
        },
        {
            "scene_num": 5,
            "duration": "8s",
            "shot_type": "Variants & Options Showcase",
            "visual_prompt_veo": f"Top-down flatlay shot showcasing multiple color variants and mini tripod 360 accessory package.",
            "voiceover_vi": f"Đầy đủ các phiên bản từ đèn lẻ đến full combo kèm chân tripod mini chỉ từ {prod['sale_price_min']:,.0f}đ."
        },
        {
            "scene_num": 6,
            "duration": "8s",
            "shot_type": "Call to Action (CTA) & Flash Sale",
            "visual_prompt_veo": f"Finger tapping the animated shopping cart icon on lower-left corner of the phone screen with discount voucher badge glowing.",
            "voiceover_vi": f"Đang giảm giá {prod['discount_percentage']}% kèm voucher độc quyền trong giỏ hàng góc trái, bấm săn deal ngay kẻo hết!"
        }
    ]
    
    return {
        "product_id": product_id,
        "product_name": prod["product_name"],
        "platform": prod["platform"],
        "price_range": f"{prod['sale_price_min']:,.0f}đ - {prod['sale_price_max']:,.0f}đ",
        "storyboard_scenes": scenes,
        "total_duration": "45s"
    }


def generate_creator_hook_video_storyboard(
    creator_cid: str,
    product_name: Optional[str] = None,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Connects TikTok Affiliate creator hook patterns and conversion metrics to the VideoFactory (AIEV)
    AI video storyboard pipeline, producing a high-converting 6-scene CRO storyboard formatted for Veo 3.1.
    """
    # 1. Query creator intelligence and top videos
    detail = get_tiktok_creator_detail(creator_cid, report_only=True, db_path=db_path)
    
    if detail.get("status") == "SUCCESS" and detail.get("profile"):
        profile = detail["profile"]
        metrics = detail.get("metrics") or {}
        top_videos = detail.get("top_videos") or []
        handle = profile.get("handle") or creator_cid.lstrip("@")
        nickname = profile.get("nickname") or handle
        categories = profile.get("main_categories") or []
        
        if top_videos:
            best_video = top_videos[0]
            hook_pattern = best_video.get("ai_hook_pattern") or ""
            linked_name = best_video.get("linked_product_name") or ""
        else:
            best_video = {}
            hook_pattern = ""
            linked_name = ""

        # Determine target ROAS based on sales tier
        sales_tier = metrics.get("sales_tier", "Gold")
        if sales_tier == "Diamond":
            target_roas = "4.5x - 6.5x"
        elif sales_tier == "Gold":
            target_roas = "3.8x - 5.2x"
        elif sales_tier == "Silver":
            target_roas = "3.2x - 4.2x"
        else:
            target_roas = "3.0x - 4.0x"

        # Determine product name
        if product_name:
            final_product = product_name
        elif linked_name:
            final_product = linked_name
        elif categories:
            cat = categories[0] if isinstance(categories, list) else str(categories)
            final_product = f"Sản phẩm {cat} TikTok Shop"
        else:
            final_product = "Sản phẩm Hot Trend TikTok Shop"

        if not hook_pattern:
            hook_pattern = f"Hook gây tò mò thị giác & chứng minh hiệu quả thực tế từ {nickname}"

    else:
        # Fallback when CID is unknown or unindexed
        handle = creator_cid.lstrip("@") if not creator_cid.startswith("cid_") else "creator_partner"
        final_product = product_name or "Sản phẩm Hot Trend TikTok Shop"
        hook_pattern = f"Hook đòn bẩy kết quả thực tế & giải quyết nỗi đau thường gặp khi dùng {final_product}"
        target_roas = "3.5x - 5.0x"

    # 2. Build 6-Scene CRO Storyboard (Total 45s: 3s + 6s + 10s + 10s + 8s + 8s)
    scenes = [
        {
            "scene_num": 1,
            "duration": "3s",
            "duration_sec": 3.0,
            "shot_type": "Creator AI Hook / Problem Pattern",
            "visual_prompt_veo": f"Dynamic close-up shot of @{handle} delivering viral high-energy hook: {hook_pattern}. Dramatic studio lighting, cinematic 8k resolution.",
            "voiceover_vi": f"Dừng lại 3 giây! {hook_pattern}. Nếu bạn đang quan tâm đến {final_product}, đừng bỏ lỡ video này!",
            "caption": f"🔥 {hook_pattern[:35].upper()}",
            "sfx": "whoosh_impact.mp3",
        },
        {
            "scene_num": 2,
            "duration": "6s",
            "duration_sec": 6.0,
            "shot_type": "Hero Product Showcase",
            "visual_prompt_veo": f"Smooth gliding macro camera pan around {final_product}, showing pristine details, modern premium packaging and glowing aesthetic reflections in 8K photorealistic quality.",
            "voiceover_vi": f"Đây chính là {final_product} - siêu phẩm đang được @{handle} và hàng nghìn bạn trẻ săn đón rầm rộ trên TikTok Shop!",
            "caption": f"✨ SIÊU PHẨM {final_product[:30].upper()}",
            "sfx": "magical_shine.mp3",
        },
        {
            "scene_num": 3,
            "duration": "10s",
            "duration_sec": 10.0,
            "shot_type": "Core Benefit & Pain Point Elimination",
            "visual_prompt_veo": f"Split screen demonstration showing immediate before-and-after problem resolution using {final_product}, clear demonstration of superior performance.",
            "voiceover_vi": f"Giải quyết triệt để mọi nỗi lo thường ngày, mang lại hiệu quả vượt trội ngay từ lần đầu sử dụng mà không mất nhiều thời gian.",
            "caption": "⚡️ HIỆU QUẢ VƯỢT TRỘI",
            "sfx": "snap_click.mp3",
        },
        {
            "scene_num": 4,
            "duration": "10s",
            "duration_sec": 10.0,
            "shot_type": "Creator Endorsement & Social Proof",
            "visual_prompt_veo": f"Authentic POV review by @{handle} showcasing verified 5-star ratings and enthusiastic customer testimonials for {final_product}.",
            "voiceover_vi": f"Được chính @{handle} kiểm chứng thực tế và nhận được hàng nghìn đánh giá 5 sao từ người dùng thật.",
            "caption": f"⭐️ @{handle.upper()} REVIEW 5 SAO",
            "sfx": "ding_success.mp3",
        },
        {
            "scene_num": 5,
            "duration": "8s",
            "duration_sec": 8.0,
            "shot_type": "Variant Options & Price Anchor",
            "visual_prompt_veo": f"Top-down flatlay shot showcasing multiple color and combo variant packages of {final_product} with attractive flash sale price badge overlays.",
            "voiceover_vi": f"Đầy đủ các phiên bản và combo quà tặng hấp dẫn, giá siêu hời phù hợp cho mọi nhu cầu.",
            "caption": "🎁 COMBO ĐỘC QUYỀN - GIÁ SỐC",
            "sfx": "pop_bubble.mp3",
        },
        {
            "scene_num": 6,
            "duration": "8s",
            "duration_sec": 8.0,
            "shot_type": "Urgency CTA & Cart Link Click",
            "visual_prompt_veo": f"Finger tapping the pulsating animated yellow TikTok Shop shopping cart icon at lower-left corner with limited-time voucher discount badge glowing.",
            "voiceover_vi": f"Ưu đãi có hạn chỉ trong video này, bấm ngay vào giỏ hàng màu vàng góc trái để nhận voucher giảm giá độc quyền nhé!",
            "caption": "🛒 BẤM GIỎ HÀNG GÓC TRÁI NGAY!",
            "sfx": "cash_register.mp3",
        },
    ]

    return {
        "status": "SUCCESS",
        "creator_cid": creator_cid,
        "creator_handle": handle,
        "product_name": final_product,
        "creator_hook": hook_pattern,
        "target_roas": target_roas,
        "scenes": scenes,
        "storyboard_scenes": scenes,
        "total_duration": "45s",
    }
