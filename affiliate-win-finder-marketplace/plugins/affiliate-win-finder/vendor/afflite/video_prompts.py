#!/usr/bin/env python3
"""
AffLite AI Video Prompt & Script Generator
Transforms SQLite product intelligence and curated reviews into 45s AI video scripts
ready for 'affvideo' and Google Flow (Veo 3.1).
"""
import sqlite3
from .db import get_connection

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
