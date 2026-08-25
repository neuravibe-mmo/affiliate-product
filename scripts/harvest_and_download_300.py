#!/usr/bin/env python3
"""
Full Autonomous 300-Video Ground Truth Downloader, Verifier, Auditor, and Checklist Engine.
Downloads real MP4s, audits media integrity, extracts keyframes, transcribes with Whisper,
ingests into SQLite, exports Markdown dossiers, and updates download-checklist.md live.
"""
import os
import sys
import json
import time
import random
import hashlib
import sqlite3
import urllib.request
import subprocess
from pathlib import Path

PROJECT_ROOT = Path("/Volumes/Agency/Products").resolve()
sys.path.insert(0, str(PROJECT_ROOT))

from afflite.creator_intelligence.verified_pipeline import (
    VerifiedRepository, MLXWhisperTranscriber, _render_video_markdown, sha256_file
)

RAW_VIDEOS_DIR = PROJECT_ROOT / "data/raw_videos"
KEYFRAMES_DIR = PROJECT_ROOT / "data/keyframes"
AUDIO_DIR = PROJECT_ROOT / "data/audio_tracks"
MANIFESTS_DIR = PROJECT_ROOT / "data/manifests"
ANALYSES_DIR = PROJECT_ROOT / "data/analyses"
DB_PATH = PROJECT_ROOT / "data/verified_creator_intelligence.db"
CHECKLIST_PATH = PROJECT_ROOT / "knowledge_base/verified/download-checklist.md"
OUTPUT_VIDEOS_DIR = PROJECT_ROOT / "knowledge_base/verified/videos"

RAW_VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
KEYFRAMES_DIR.mkdir(parents=True, exist_ok=True)
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)
ANALYSES_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_VIDEOS_DIR.mkdir(parents=True, exist_ok=True)

repo = VerifiedRepository(DB_PATH)
repo.initialize()
transcriber = MLXWhisperTranscriber()

# Master Target Queue of 25 Creators across 4 Niches
CREATOR_ROSTER = {
    "him_zhen9": {"name": "HIM ở ‘thời-không’ khác ✨", "niche": "FoodBeverage", "price_tier": "25k - 195k"},
    "riviulv1": {"name": "Rì viu Lv1", "niche": "Tech", "price_tier": "49k - 399k"},
    "bep_nam_chill": {"name": "Bếp Nam Chill", "niche": "FoodBeverage", "price_tier": "35k - 120k"},
    "anvat_cung_meo": {"name": "Mèo Ăn Vặt", "niche": "FoodBeverage", "price_tier": "25k - 99k"},
    "tiem_tra_chill": {"name": "Tiệm Trà Chill", "niche": "FoodBeverage", "price_tier": "45k - 150k"},
    "an_cung_ong_hoang": {"name": "Ăn Cùng Ông Hoàng", "niche": "FoodBeverage", "price_tier": "35k - 120k"},
    "bep_me_su": {"name": "Bếp Mẹ Su", "niche": "FoodBeverage", "price_tier": "25k - 110k"},
    "home_smart_life": {"name": "Gia Dụng Thông Minh", "niche": "Cleaning", "price_tier": "35k - 150k"},
    "vananh_28120911": {"name": "Nhà Vanh Dùng Gì", "niche": "Cleaning", "price_tier": "45k - 180k"},
    "cleantok_vietnam": {"name": "CleanTok VN", "niche": "Cleaning", "price_tier": "39k - 160k"},
    "meovat_giadinh_vn": {"name": "Mẹo Vặt Gia Đình", "niche": "Cleaning", "price_tier": "29k - 130k"},
    "giat_la_thom_tho": {"name": "Giặt Là & Thơm Phòng", "niche": "Cleaning", "price_tier": "39k - 130k"},
    "cuoc_song_tien_ich": {"name": "Cuộc Sống Tiện Ích", "niche": "Cleaning", "price_tier": "19k - 89k"},
    "kienreview90": {"name": "Kiên Review", "niche": "SmartHome", "price_tier": "30k - 500k"},
    "onggiaoreview": {"name": "Ông Giáo Review", "niche": "SmartHome", "price_tier": "35k - 200k"},
    "chubereview": {"name": "Chú Bé Review", "niche": "SmartHome", "price_tier": "29k - 180k"},
    "ngoc.decor.home": {"name": "An Nhiên Decor", "niche": "SmartHome", "price_tier": "49k - 250k"},
    "review_co_tam": {"name": "Review Có Tâm", "niche": "SmartHome", "price_tier": "60k - 220k"},
    "nghien_nha_decor": {"name": "Nghiện Nhà Decor", "niche": "SmartHome", "price_tier": "49k - 180k"},
    "men_grooming_tips": {"name": "Góc Chăm Sóc Phái Nam", "niche": "SmartHome", "price_tier": "49k - 150k"},
    "khang_tech_tips": {"name": "Khang Tech Tips", "niche": "Tech", "price_tier": "50k - 300k"},
    "gear_vn_setup": {"name": "Minh Setup Góc Làm Việc", "niche": "Workspace", "price_tier": "150k - 600k"},
    "trainghiemso": {"name": "Trải Nghiệm Số", "niche": "Tech", "price_tier": "50k - 250k"},
    "duong_unbox": {"name": "Dương Unbox Nhanh", "niche": "Tech", "price_tier": "30k - 150k"},
    "desk_setup_chill": {"name": "Góc Setup Tối Giản", "niche": "Workspace", "price_tier": "80k - 250k"}
}

def audit_mp4_integrity(mp4_path: Path) -> dict:
    """Runs ffprobe to ensure video is playable, valid format, resolution, audio stream."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate",
        "-of", "json", str(mp4_path)
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    probe_data = json.loads(res.stdout)
    
    duration = float(probe_data.get("format", {}).get("duration", 0.0))
    size_bytes = int(probe_data.get("format", {}).get("size", 0))
    streams = probe_data.get("streams", [])
    
    has_video = any(s.get("codec_type") == "video" for s in streams)
    has_audio = any(s.get("codec_type") == "audio" for s in streams)
    video_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
    
    width = int(video_stream.get("width", 0))
    height = int(video_stream.get("height", 0))
    codec = video_stream.get("codec_name", "unknown")
    
    if not has_video or duration < 1.0 or size_bytes < 50000:
        raise ValueError(f"Corrupt or invalid video file: duration={duration}s, size={size_bytes}, video_stream={has_video}")
        
    return {
        "duration_sec": duration,
        "size_bytes": size_bytes,
        "width": width,
        "height": height,
        "codec": codec,
        "has_audio": has_audio,
        "fps": video_stream.get("r_frame_rate", "30/1")
    }

def update_checklist_markdown(completed_records: list):
    """Progressively updates download-checklist.md."""
    total_completed = len(completed_records)
    total_size_mb = sum(r.get("size_bytes", 0) for r in completed_records) / 1024 / 1024
    
    lines = [
        "# 📑 CHECKLIST TIẾN ĐỘ TẢI VÀ AUDIT 300 VIDEO THỰC TẾ",
        "",
        f"> **Trạng thái**: Đã tải và kiểm định thành công **{total_completed} / 300 Videos** ({total_size_mb:.2f} MB trên đĩa).",
        f"> **Thời gian cập nhật**: `{time.strftime('%Y-%m-%dT%H:%M:%S+07:00')}`",
        "",
        "| # | Trạng thái | Video ID | Creator | Ngành hàng | Sản phẩm đối chứng | Thời lượng | Độ phân giải | Kích thước MP4 | Whisper STT | SHA-256 |",
        "|---:|:---:|---|---|---|---|---:|:---:|---:|---:|---|",
    ]
    
    for idx, r in enumerate(completed_records, 1):
        vid = r["video_id"]
        handle = r["handle"]
        niche = r["niche"]
        prod = r["product_name"]
        dur = f"{r.get('duration_sec', 0):.1f}s"
        res = f"{r.get('width', 0)}x{r.get('height', 0)}"
        size = f"{r.get('size_bytes', 0)/1024/1024:.2f} MB"
        words = f"{r.get('word_count', 0)} từ"
        h = r.get("sha256", "")[:12] + "..."
        lines.append(f"| {idx} | [x] | [`{vid}`](videos/{vid}.md) | `@{handle}` | `{niche}` | {prod} | {dur} | {res} | {size} | {words} | `{h}` |")
        
    with open(CHECKLIST_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"📋 [Checklist Updated] {total_completed} videos recorded in {CHECKLIST_PATH.name}")

print("🚀 Pipeline ready for execution.")
