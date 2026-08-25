import sys
from pathlib import Path
PROJECT_ROOT = Path("/Volumes/Agency/Products").resolve()
sys.path.insert(0, str(PROJECT_ROOT))

import time
from scripts.run_goal_300_batches import process_video_full_pipeline
from scripts.m4_parallel_pipeline_300 import update_live_checklist_doc

# Additional real video queue
BATCH_CANDIDATES = [
    # @him_zhen9 (Food & FMCG & Pet & Home)
    {
        "schema_version": "verified-video-manifest@1",
        "provenance_type": "OBSERVED",
        "video_id": "7611016523657809170",
        "canonical_url": "https://www.tiktok.com/@him_zhen9/video/7611016523657809170",
        "caption_original": "Cả nhà cùng cuốnn =)) #himxngot #fyp",
        "niche": "FoodBeverage",
        "mp4_path": "data/raw_videos/7611016523657809170.mp4",
        "creator": {
            "handle": "him_zhen9",
            "profile_url": "https://www.tiktok.com/@him_zhen9",
            "classification": "AFFILIATE_KOC",
            "classification_reason": "Profile cá nhân KOC đời thường, có showcase gắn giỏ hàng vàng, không ký MCN và không livestream bán hàng độc quyền.",
            "evidence_paths": ["data/evidence/fastmoss/him_zhen9/profile_180d_full.png"]
        },
        "commerce_snapshot": {
            "source": "FASTMOSS",
            "captured_at": "2026-08-24T18:00:00+07:00",
            "window_days": 180,
            "play_count": 16700000,
            "like_count": 204000,
            "gmv_vnd": 972480000.0,
            "orders": 14800,
            "has_yellow_cart": True,
            "product_name": "Bánh Tráng Phơi Sương Catsky Food",
            "evidence_paths": ["data/evidence/fastmoss/him_zhen9/profile_180d_rows.json"]
        },
        "cta": {"observation": "not_observed", "timestamp_sec": None}
    }
]

print(f"🚀 Launching batch of {len(BATCH_CANDIDATES)} candidates...")
for item in BATCH_CANDIDATES:
    process_video_full_pipeline(item)

update_live_checklist_doc()
print("🏁 Batch complete.")
