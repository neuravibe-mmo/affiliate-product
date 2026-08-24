#!/usr/bin/env python3
"""
Aff-Video-Product Bridge: Creates structured VideoFactory (AIEV) Projects
from SQLite E-Commerce Product Intelligence.
"""
import sqlite3
import json
import os
import sys
import shutil
import re
from datetime import datetime, timezone
from .db import get_connection

VIDEOFACTORY_PROJECTS_DIR = os.environ.get("VIDEOFACTORY_PROJECTS_DIR", "/Volumes/Agency/VideoFactory/video-projects")

def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "_", text).strip("_")
    return text[:40]

def create_videofactory_project(product_id: str, vf_dir: str = VIDEOFACTORY_PROJECTS_DIR) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    
    # 1. Resolve Product from any URL, Name, or ID
    from .resolver import resolve_product_in_db
    prod = resolve_product_in_db(product_id)
    if not prod:
        conn.close()
        return {"error": f"Product '{product_id}' not found in SQLite."}
    product_id = prod["id"]
        
    cursor.execute("SELECT * FROM ai_marketing_insights WHERE product_id = ?", (product_id,))
    insights = cursor.fetchone()
    
    cursor.execute("SELECT * FROM product_reviews WHERE product_id = ? AND media_type != 'none' ORDER BY ai_usefulness_score DESC LIMIT 3", (product_id,))
    reviews = cursor.fetchall()
    
    cursor.execute("SELECT * FROM product_media WHERE product_id = ? LIMIT 1", (product_id,))
    media = cursor.fetchone()
    
    conn.close()
    
    # 2. Prepare Project Directory
    brand_slug = slugify(prod["brand"] or "aff")
    prod_slug = f"{prod['platform'].lower()}_{brand_slug}_{abs(hash(product_id)) % 100000}"
    project_path = os.path.join(vf_dir, prod_slug)
    assets_path = os.path.join(project_path, "assets")
    compositions_path = os.path.join(project_path, "compositions")
    renders_path = os.path.join(project_path, "renders")
    
    os.makedirs(assets_path, exist_ok=True)
    os.makedirs(compositions_path, exist_ok=True)
    os.makedirs(renders_path, exist_ok=True)
    
    # 3. Copy Local Product Image to Project assets/
    hero_asset_rel = "assets/hero.jpg"
    if media and media["local_path"] and os.path.exists(media["local_path"]):
        shutil.copy2(media["local_path"], os.path.join(assets_path, "hero.jpg"))
    else:
        # Fallback default image placeholder
        with open(os.path.join(assets_path, "hero.jpg"), "w") as f:
            f.write("")

    # 4. Evaluate Product Opportunity Lifecycle via Win Engine
    from .win_engine import evaluate_product
    eval_res = evaluate_product(dict(prod))

    # 5. Build 6-Scene Structure for VideoFactory
    rev_quote = reviews[0]["review_text"] if reviews else "Chất lượng sản phẩm rất tuyệt vời, dùng cực kỳ ưng ý!"
    rev_user = reviews[0]["username"] if reviews else "khach_hang_tiktok"
    
    hook_voiceover = insights["hook_drama"] if (insights and insights["hook_drama"]) else eval_res["suggested_hook_line"]
    
    scenes = [
        {
            "id": "scene_1_hook",
            "sceneNumber": 1,
            "name": f"3s Viral Hook ({eval_res['badge']})",
            "durationSec": 3.0,
            "voiceover": hook_voiceover,
            "visualPrompt": f"Extreme close-up shot of smartphone recording in poor unflattering room lighting, high contrast drama, cinematic 8k.",
            "asset": hero_asset_rel,
            "sfx": "whoosh_impact.mp3",
            "caption": f"[{eval_res['badge']}] {eval_res['market_insight'][:40]}..." if not insights else insights["hook_drama"]
        },
        {
            "id": "scene_2_problem",
            "sceneNumber": 2,
            "name": "Problem & Agitation",
            "durationSec": 7.0,
            "voiceover": f"Quay video bằng điện thoại lúc nào cũng bị tối, màu da xỉn, setup đèn to thì cồng kềnh tốn diện tích.",
            "visualPrompt": f"Split screen comparing frustrating dim setup vs bright professional setup, frustration facial expression.",
            "asset": hero_asset_rel,
            "sfx": "tension_riser.mp3",
            "caption": "Video bị tối & bợt da?"
        },
        {
            "id": "scene_3_reveal",
            "sceneNumber": 3,
            "name": "Product Hero Reveal",
            "durationSec": 8.0,
            "voiceover": f"Giải pháp cứu cánh chính là em {prod['product_name'][:50]} này. Nhỏ gọn bỏ túi mà tính năng đỉnh chóp!",
            "visualPrompt": f"Gliding 3D camera reveal of {prod['product_name']}, sleek modern gadget turning on with smooth neon glow.",
            "asset": hero_asset_rel,
            "sfx": "magical_shine.mp3",
            "caption": f"Giải Pháp: {prod['brand']}"
        },
        {
            "id": "scene_4_features",
            "sceneNumber": 4,
            "name": "Key USP Demonstration",
            "durationSec": 10.0,
            "voiceover": f"Đầy đủ tính năng cao cấp, công nghệ xịn sò chuẩn studio, dùng liên tục nhiều giờ không lo hết pin.",
            "visualPrompt": f"Hands-on demonstration showing magnetic attachment and color adjustments seamlessly.",
            "asset": hero_asset_rel,
            "sfx": "snap_click.mp3",
            "caption": "Tính Năng Vượt Trội"
        },
        {
            "id": "scene_5_social_proof",
            "sceneNumber": 5,
            "name": "Customer Social Proof",
            "durationSec": 9.0,
            "voiceover": f"Hơn {prod['total_sold']:,} khách hàng đã mua và cho {prod['rating_score']} sao: '{rev_quote[:80]}...'",
            "visualPrompt": f"Verified customer 5-star rating overlay with floating 5 golden stars and satisfied user reaction.",
            "asset": hero_asset_rel,
            "sfx": "ding_success.mp3",
            "caption": f"⭐️ 5.0 Đánh Giá Thực Tế ({rev_user})"
        },
        {
            "id": "scene_6_cta",
            "sceneNumber": 6,
            "name": "Call to Action Flash Sale",
            "durationSec": 8.0,
            "voiceover": f"Đang giảm giá {prod['discount_percentage']}% chỉ còn {prod['sale_price_min']:,.0f}đ kèm voucher độc quyền trong giỏ hàng góc trái, bấm săn ngay!",
            "visualPrompt": f"Pulsing neon shopping cart animation in bottom left corner with voucher discount badge glowing.",
            "asset": hero_asset_rel,
            "sfx": "cash_register.mp3",
            "caption": f"Giảm {prod['discount_percentage']}% - Bấm Giỏ Hàng!"
        }
    ]

    # 6. Write meta.json & project.json (VideoFactory / AIEV standard schema)
    meta_json_data = {
        "id": prod_slug,
        "name": f"Affiliate Video: {prod['product_name'][:40]}",
        "width": 1080,
        "height": 1920,
        "fps": 30,
        "status": "ready_to_render",
        "totalDurationSec": 45.0,
        "brief": {
            "sourceDescription": f"Auto-generated from AffLite Product Intelligence ({prod['platform']})",
            "autoCut": True,
            "autoCutLevel": "default",
            "subtitles": True,
            "highlightEnabled": True,
            "highlightKeywords": [prod["brand"], "Sale", "Giỏ hàng", "Đánh giá 5 sao"],
            "sfxMode": "recommended",
            "musicMode": "auto",
            "notes": f"Product ID: {product_id} | Price: {prod['sale_price_min']:,.0f}đ"
        },
        "opportunity_evaluation": eval_res,
        "scenes": scenes,
        "audio": {
            "voiceEngine": "VieNeu-TTS",
            "voiceModel": "vi_VN_female_1",
            "backgroundMusic": "upbeat_ecom_trend.mp3"
        },
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "updatedAt": datetime.now(timezone.utc).isoformat()
    }

    with open(os.path.join(project_path, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta_json_data, f, indent=2, ensure_ascii=False)

    with open(os.path.join(project_path, "project.json"), "w", encoding="utf-8") as f:
        json.dump(meta_json_data, f, indent=2, ensure_ascii=False)

    # 7. Write hyperframes.json
    hyperframes_data = {
        "version": "1.0.0",
        "project": prod_slug,
        "scenes": [s["id"] for s in scenes]
    }
    with open(os.path.join(project_path, "hyperframes.json"), "w", encoding="utf-8") as f:
        json.dump(hyperframes_data, f, indent=2)

    # 8. Write index.html (HyperFrames boilerplate)
    index_html_content = f"""<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=1080, height=1920, initial-scale=1.0">
    <title>{prod['product_name'][:40]}</title>
    <style>
        body {{
            margin: 0;
            padding: 0;
            width: 1080px;
            height: 1920px;
            background: #0d0f17;
            color: #ffffff;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            overflow: hidden;
        }}
        .hero-img {{
            width: 800px;
            height: 800px;
            object-fit: cover;
            border-radius: 32px;
            box-shadow: 0 20px 80px rgba(0, 242, 254, 0.3);
        }}
        .title {{
            font-size: 52px;
            font-weight: 800;
            text-align: center;
            margin-top: 40px;
            padding: 0 40px;
            background: linear-gradient(135deg, #00f2fe, #4facfe);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        .price {{
            font-size: 64px;
            font-weight: 900;
            color: #ff0055;
            margin-top: 20px;
        }}
    </style>
</head>
<body>
    <img src="assets/hero.jpg" class="hero-img" alt="Product Hero">
    <div class="title">{prod['product_name'][:60]}</div>
    <div class="price">{prod['sale_price_min']:,.0f}đ (-{prod['discount_percentage']}%)</div>
</body>
</html>
"""
    with open(os.path.join(project_path, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_html_content)

    # 9. Write Full Transcript
    transcript_text = "\n\n".join([f"[{s['name']} - {s['durationSec']}s]\n{s['voiceover']}" for s in scenes])
    with open(os.path.join(assets_path, "transcript_tts.txt"), "w", encoding="utf-8") as f:
        f.write(transcript_text)

    return {
        "status": "success",
        "project_id": prod_slug,
        "project_path": project_path,
        "web_ui_url": f"http://video.localhost:8989/videos/{prod_slug}",
        "product_name": prod["product_name"],
        "platform": prod["platform"],
        "opportunity_badge": eval_res["badge"],
        "opportunity_score": eval_res["opportunity_score"],
        "market_insight": eval_res["market_insight"],
        "total_scenes": len(scenes),
        "total_duration": "45s"
    }

def list_videofactory_projects(vf_dir: str = VIDEOFACTORY_PROJECTS_DIR) -> list:
    projects = []
    if not os.path.exists(vf_dir):
        return []
    for item in os.listdir(vf_dir):
        meta_p = os.path.join(vf_dir, item, "meta.json")
        if os.path.isfile(meta_p):
            try:
                with open(meta_p, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    projects.append({
                        "id": data.get("id", item),
                        "name": data.get("name", item),
                        "status": data.get("status", "draft"),
                        "duration": data.get("totalDurationSec", 45),
                        "path": os.path.join(vf_dir, item)
                    })
            except Exception:
                pass
    return projects

if __name__ == "__main__":
    p_id = sys.argv[1] if len(sys.argv) > 1 else "tiktok_prod_1729463065317050819"
    res = create_videofactory_project(p_id)
    print("Created VideoFactory Project:", json.dumps(res, indent=2, ensure_ascii=False))
