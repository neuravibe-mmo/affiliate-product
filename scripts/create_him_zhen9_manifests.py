#!/usr/bin/env python3
import json
import hashlib
from pathlib import Path

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1024*1024), b""):
            h.update(b)
    return h.hexdigest()

manifests = [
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
            "classification_reason": "Profile cá nhân KOC đời thường, có showcase, bán nhiều nhóm sản phẩm và không ký MCN; không có dấu hiệu Brand Official hoặc shop bán lẻ.",
            "evidence_paths": [
                "data/evidence/fastmoss/him_zhen9/profile_180d_full.png",
                "data/evidence/fastmoss/him_zhen9/profile_180d_dom.txt"
            ]
        },
        "commerce_snapshot": {
            "source": "FASTMOSS",
            "captured_at": "2026-08-24T18:14:29+07:00",
            "window_days": 180,
            "play_count": 16700000,
            "like_count": 203740,
            "gmv_vnd": 972480000.0,
            "orders": 14800,
            "has_yellow_cart": True,
            "product_name": "Combo Bánh Tráng Phơi Sương Catsky Food Sốt Bơ Me",
            "evidence_paths": [
                "data/evidence/fastmoss/him_zhen9/profile_180d_rows.json"
            ]
        },
        "cta": {
            "observation": "not_observed",
            "timestamp_sec": None
        }
    },
    {
        "schema_version": "verified-video-manifest@1",
        "provenance_type": "OBSERVED",
        "video_id": "7621045436492696839",
        "canonical_url": "https://www.tiktok.com/@him_zhen9/video/7621045436492696839",
        "caption_original": "Top 1 trong lòng #himxngot #fyp",
        "niche": "FoodBeverage",
        "mp4_path": "data/raw_videos/7621045436492696839.mp4",
        "creator": {
            "handle": "him_zhen9",
            "profile_url": "https://www.tiktok.com/@him_zhen9",
            "classification": "AFFILIATE_KOC",
            "classification_reason": "Profile cá nhân KOC đời thường, có showcase, bán nhiều nhóm sản phẩm và không ký MCN; không có dấu hiệu Brand Official hoặc shop bán lẻ.",
            "evidence_paths": [
                "data/evidence/fastmoss/him_zhen9/profile_180d_full.png",
                "data/evidence/fastmoss/him_zhen9/profile_180d_dom.txt"
            ]
        },
        "commerce_snapshot": {
            "source": "FASTMOSS",
            "captured_at": "2026-08-24T18:14:29+07:00",
            "window_days": 180,
            "play_count": 6410000,
            "like_count": 51280,
            "gmv_vnd": 237410000.0,
            "orders": 3870,
            "has_yellow_cart": True,
            "product_name": "Combo Bánh Tráng Phơi Sương Catsky Food Sốt Bơ Me",
            "evidence_paths": [
                "data/evidence/fastmoss/him_zhen9/profile_180d_rows.json"
            ]
        },
        "cta": {
            "observation": "not_observed",
            "timestamp_sec": None
        }
    },
    {
        "schema_version": "verified-video-manifest@1",
        "provenance_type": "OBSERVED",
        "video_id": "7614508592963554568",
        "canonical_url": "https://www.tiktok.com/@him_zhen9/video/7614508592963554568",
        "caption_original": "Tuyệt vời 😋😋 #himxngot #fyp",
        "niche": "FoodBeverage",
        "mp4_path": "data/raw_videos/7614508592963554568.mp4",
        "creator": {
            "handle": "him_zhen9",
            "profile_url": "https://www.tiktok.com/@him_zhen9",
            "classification": "AFFILIATE_KOC",
            "classification_reason": "Profile cá nhân KOC đời thường, có showcase, bán nhiều nhóm sản phẩm và không ký MCN; không có dấu hiệu Brand Official hoặc shop bán lẻ.",
            "evidence_paths": [
                "data/evidence/fastmoss/him_zhen9/profile_180d_full.png",
                "data/evidence/fastmoss/him_zhen9/profile_180d_dom.txt"
            ]
        },
        "commerce_snapshot": {
            "source": "FASTMOSS",
            "captured_at": "2026-08-24T18:15:00+07:00",
            "window_days": 180,
            "play_count": 950530,
            "like_count": 14160,
            "gmv_vnd": 194790000.0,
            "orders": 3310,
            "has_yellow_cart": True,
            "product_name": "Xốt Phô Mai Tanzy Foods 500g",
            "evidence_paths": [
                "data/evidence/fastmoss/him_zhen9/profile_180d_page2_rows.json"
            ]
        },
        "cta": {
            "observation": "not_observed",
            "timestamp_sec": None
        }
    }
]

for m in manifests:
    vid = m["video_id"]
    out_path = Path(f"data/manifests/{vid}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(m, f, indent=2, ensure_ascii=False)
    print(f"Wrote manifest: {out_path}")
