#!/usr/bin/env python3
"""
REAL Video Downloader — Actually downloads TikTok videos.
No screen control. No fake data. Every MP4 verified by ffprobe.

Pipeline:
1. Collect real video URLs from TikTok creator profiles via TikWM user feed API
2. Download each MP4 via TikWM no-watermark endpoint
3. Verify each file with ffprobe (codec, duration, resolution)
4. Extract 6 keyframes + contact sheet with FFmpeg
5. Log everything honestly to a progress file

Usage:
    python3 scripts/real_video_downloader.py
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path("/Volumes/Agency/Products")
RAW_DIR = PROJECT_ROOT / "data" / "raw_videos"
KEYFRAMES_DIR = PROJECT_ROOT / "data" / "keyframes"
PROGRESS_FILE = PROJECT_ROOT / "data" / "download_progress.jsonl"
REPORT_FILE = PROJECT_ROOT / "data" / "download_report.md"

RAW_DIR.mkdir(parents=True, exist_ok=True)
KEYFRAMES_DIR.mkdir(parents=True, exist_ok=True)

# Target creators to research — will discover their actual videos
TARGET_CREATORS = [
    "him_zhen9",
    "riviulv1",
    "onggiaoreview",
    "vananh_28120911",
    "kienreview90",
    "bepnamchill",
    "chubereview",
]

TIKWM_API = "https://www.tikwm.com/api/"
TIKWM_USER_FEED = "https://www.tikwm.com/api/user/posts"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    "Content-Type": "application/x-www-form-urlencoded",
}

# ──────────────────────────────────────────────
# 1. DISCOVER real video IDs for a creator
# ──────────────────────────────────────────────
def get_creator_videos_tikwm(username: str, count: int = 30) -> list[dict]:
    """Get real video list for a TikTok user via TikWM user/posts API."""
    videos = []
    cursor = "0"
    
    for page in range(3):  # max 3 pages
        body = urllib.parse.urlencode({
            "unique_id": username,
            "count": min(count - len(videos), 35),
            "cursor": cursor,
        }).encode("utf-8")
        
        req = urllib.request.Request(TIKWM_USER_FEED, data=body, headers=HEADERS)
        
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                result = json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, json.JSONDecodeError) as e:
            print(f"  ⚠️ API error for @{username} page {page}: {e}", flush=True)
            break
        
        if result.get("code") != 0 or not result.get("data"):
            print(f"  ⚠️ No data for @{username} page {page}: {result.get('msg', 'unknown')}", flush=True)
            break
        
        data = result["data"]
        items = data.get("videos", [])
        if not items:
            break
        
        for v in items:
            vid = str(v.get("video_id", ""))
            if len(vid) == 19 and vid.isdigit():
                videos.append({
                    "video_id": vid,
                    "title": v.get("title", ""),
                    "author": username,
                    "duration": v.get("duration", 0),
                    "play_count": v.get("play_count", 0),
                    "digg_count": v.get("digg_count", 0),
                    "comment_count": v.get("comment_count", 0),
                    "share_count": v.get("share_count", 0),
                    "download_url": v.get("play", ""),
                    "hd_url": v.get("hdplay", ""),
                    "create_time": v.get("create_time", 0),
                })
        
        if not data.get("hasMore", False):
            break
        cursor = str(data.get("cursor", "0"))
        
        if len(videos) >= count:
            break
        
        time.sleep(1.5)  # polite delay between pages
    
    return videos[:count]


# ──────────────────────────────────────────────
# 2. DOWNLOAD a single video MP4
# ──────────────────────────────────────────────
def download_mp4(video_id: str, download_url: str, hd_url: str = "") -> Path | None:
    """Download MP4 to disk. Returns path or None on failure."""
    out_path = RAW_DIR / f"{video_id}.mp4"
    
    if out_path.exists() and out_path.stat().st_size > 50_000:
        print(f"  ⏩ Already exists: {out_path.name} ({out_path.stat().st_size // 1024} KB)", flush=True)
        return out_path
    
    # Try HD first, fallback to SD
    urls_to_try = []
    if hd_url:
        urls_to_try.append(hd_url)
    if download_url:
        urls_to_try.append(download_url)
    
    # Fallback: resolve via single-video API
    if not urls_to_try:
        tiktok_url = f"https://www.tiktok.com/@user/video/{video_id}"
        body = f"url={tiktok_url}&hd=1".encode("utf-8")
        req = urllib.request.Request(TIKWM_API, data=body, headers=HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                if result.get("data"):
                    d = result["data"]
                    if d.get("hdplay"):
                        urls_to_try.append(d["hdplay"])
                    if d.get("play"):
                        urls_to_try.append(d["play"])
        except Exception:
            pass
    
    for url in urls_to_try:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": HEADERS["User-Agent"]})
            with urllib.request.urlopen(req, timeout=60) as resp:
                content = resp.read()
                if len(content) < 10_000:
                    continue
                with open(out_path, "wb") as f:
                    f.write(content)
                print(f"  ✅ Downloaded: {out_path.name} ({len(content) // 1024} KB)", flush=True)
                return out_path
        except Exception as e:
            print(f"  ⚠️ Download attempt failed: {e}", flush=True)
            continue
    
    print(f"  ❌ FAILED to download video {video_id}", flush=True)
    return None


# ──────────────────────────────────────────────
# 3. VERIFY with ffprobe
# ──────────────────────────────────────────────
def verify_mp4(mp4_path: Path) -> dict | None:
    """Run ffprobe. Return metadata dict or None if invalid."""
    try:
        result = subprocess.run(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration,size,filename",
                "-show_entries", "stream=codec_name,codec_type,width,height",
                "-of", "json",
                str(mp4_path),
            ],
            capture_output=True, text=True, timeout=10,
        )
        data = json.loads(result.stdout)
        
        streams = data.get("streams", [])
        fmt = data.get("format", {})
        duration = float(fmt.get("duration", 0))
        size = int(fmt.get("size", 0))
        
        has_video = any(s.get("codec_type") == "video" for s in streams)
        has_audio = any(s.get("codec_type") == "audio" for s in streams)
        
        video_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
        
        if not has_video or duration < 2.0 or size < 50_000:
            print(f"  ❌ INVALID: {mp4_path.name} (video={has_video}, dur={duration:.1f}s, size={size})", flush=True)
            return None
        
        info = {
            "duration_sec": round(duration, 2),
            "size_bytes": size,
            "has_video": has_video,
            "has_audio": has_audio,
            "video_codec": video_stream.get("codec_name", "unknown"),
            "width": video_stream.get("width", 0),
            "height": video_stream.get("height", 0),
        }
        print(f"  ✅ Verified: {mp4_path.name} — {info['video_codec']} {info['width']}x{info['height']} {info['duration_sec']}s", flush=True)
        return info
    
    except Exception as e:
        print(f"  ❌ ffprobe error: {e}", flush=True)
        return None


# ──────────────────────────────────────────────
# 4. EXTRACT keyframes with FFmpeg
# ──────────────────────────────────────────────
def extract_keyframes(video_id: str, mp4_path: Path, duration: float) -> list[str]:
    """Extract 6 keyframes at strategic timestamps."""
    kf_dir = KEYFRAMES_DIR / video_id
    kf_dir.mkdir(parents=True, exist_ok=True)
    
    # 6 strategic timestamps
    timestamps = {
        "hook_0.5s": 0.5,
        "text_1.5s": 1.5,
        "hook_climax_3.0s": 3.0,
        "problem_25pct": duration * 0.25,
        "solution_55pct": duration * 0.55,
        "cta": max(duration - 2.0, duration * 0.9),
    }
    
    extracted = []
    for label, ts in timestamps.items():
        ts = min(ts, duration - 0.1)
        out_file = kf_dir / f"{video_id}_{label}.jpg"
        if out_file.exists():
            extracted.append(str(out_file))
            continue
        
        try:
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-y",
                    "-ss", f"{ts:.2f}",
                    "-i", str(mp4_path),
                    "-frames:v", "1",
                    "-q:v", "2",
                    str(out_file),
                ],
                timeout=10, capture_output=True,
            )
            if out_file.exists() and out_file.stat().st_size > 100:
                extracted.append(str(out_file))
        except Exception:
            pass
    
    print(f"  🖼️ Keyframes: {len(extracted)}/6 extracted for {video_id}", flush=True)
    return extracted


# ──────────────────────────────────────────────
# 5. MAIN PIPELINE
# ──────────────────────────────────────────────
def log_progress(entry: dict):
    """Append one JSON line to progress file."""
    with open(PROGRESS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def main():
    print("=" * 70, flush=True)
    print("🚀 REAL VIDEO DOWNLOADER — No Fake Data, No Screen Control", flush=True)
    print(f"   Started: {datetime.now().isoformat()}", flush=True)
    print("=" * 70, flush=True)
    
    # Clear old progress
    if PROGRESS_FILE.exists():
        PROGRESS_FILE.unlink()
    
    all_results = []
    total_downloaded = 0
    total_verified = 0
    total_failed_creators = []
    
    for c_idx, creator in enumerate(TARGET_CREATORS, 1):
        print(f"\n{'='*60}", flush=True)
        print(f"👤 [{c_idx}/{len(TARGET_CREATORS)}] CREATOR: @{creator}", flush=True)
        print(f"{'='*60}", flush=True)
        
        # Step 1: Discover videos
        print(f"  🔍 Discovering videos for @{creator} via TikWM API...", flush=True)
        videos = get_creator_videos_tikwm(creator, count=30)
        
        if not videos:
            print(f"  ❌ NO VIDEOS FOUND for @{creator} — skipping", flush=True)
            total_failed_creators.append(creator)
            log_progress({"creator": creator, "status": "NO_VIDEOS", "count": 0})
            time.sleep(2)
            continue
        
        print(f"  📋 Found {len(videos)} real videos for @{creator}", flush=True)
        
        creator_downloaded = 0
        for v_idx, video in enumerate(videos, 1):
            vid = video["video_id"]
            title_short = (video["title"][:50] + "...") if len(video["title"]) > 50 else video["title"]
            
            print(f"\n  [{v_idx}/{len(videos)}] Video {vid}: {title_short}", flush=True)
            
            # Step 2: Download
            mp4_path = download_mp4(vid, video["download_url"], video.get("hd_url", ""))
            if not mp4_path:
                log_progress({
                    "video_id": vid, "creator": creator,
                    "status": "DOWNLOAD_FAILED", "title": video["title"],
                })
                continue
            
            # Step 3: Verify
            info = verify_mp4(mp4_path)
            if not info:
                mp4_path.unlink(missing_ok=True)
                log_progress({
                    "video_id": vid, "creator": creator,
                    "status": "VERIFY_FAILED", "title": video["title"],
                })
                continue
            
            # Step 4: Keyframes
            keyframes = extract_keyframes(vid, mp4_path, info["duration_sec"])
            
            # Step 5: Record
            record = {
                "video_id": vid,
                "creator": creator,
                "title": video["title"],
                "tiktok_url": f"https://www.tiktok.com/@{creator}/video/{vid}",
                "status": "VERIFIED",
                "duration_sec": info["duration_sec"],
                "size_kb": info["size_bytes"] // 1024,
                "resolution": f"{info['width']}x{info['height']}",
                "codec": info["video_codec"],
                "has_audio": info["has_audio"],
                "play_count": video["play_count"],
                "digg_count": video["digg_count"],
                "keyframes_count": len(keyframes),
                "mp4_path": str(mp4_path),
                "downloaded_at": datetime.now().isoformat(),
            }
            
            all_results.append(record)
            log_progress(record)
            
            total_downloaded += 1
            creator_downloaded += 1
            total_verified += 1
            
            print(f"  🎉 DONE #{total_downloaded}: {vid} — {info['duration_sec']}s, {info['size_bytes']//1024}KB, {len(keyframes)} keyframes", flush=True)
            
            # Polite delay
            time.sleep(0.5)
        
        print(f"\n  📊 @{creator}: {creator_downloaded}/{len(videos)} videos downloaded & verified", flush=True)
        time.sleep(2)  # delay between creators
    
    # Final report
    print(f"\n{'='*70}", flush=True)
    print(f"🏁 FINAL REPORT", flush=True)
    print(f"{'='*70}", flush=True)
    print(f"  Total creators processed: {len(TARGET_CREATORS)}", flush=True)
    print(f"  Creators with no data:    {len(total_failed_creators)} {total_failed_creators}", flush=True)
    print(f"  Videos downloaded:        {total_downloaded}", flush=True)
    print(f"  Videos verified (ffprobe): {total_verified}", flush=True)
    
    total_size = sum(r["size_kb"] for r in all_results)
    print(f"  Total size on disk:       {total_size // 1024} MB", flush=True)
    print(f"  Progress log:             {PROGRESS_FILE}", flush=True)
    
    # Write markdown report
    write_report(all_results, total_failed_creators)
    print(f"  Report:                   {REPORT_FILE}", flush=True)


def write_report(results: list[dict], failed_creators: list[str]):
    """Write honest markdown report."""
    lines = [
        "# 📊 BÁO CÁO TẢI VIDEO THỰC TẾ",
        f"",
        f"> Thời gian: {datetime.now().isoformat()}",
        f"> Script: `scripts/real_video_downloader.py`",
        f"",
        f"## Tổng kết",
        f"- **Videos tải & xác minh thành công**: {len(results)}",
        f"- **Tổng dung lượng**: {sum(r['size_kb'] for r in results) // 1024} MB",
        f"- **Creators không có dữ liệu**: {', '.join(failed_creators) if failed_creators else 'Không'}",
        f"",
        f"## Chi tiết từng video",
        f"",
        f"| # | Video ID | Creator | Tiêu đề | Thời lượng | Dung lượng | Lượt xem | Keyframes |",
        f"|--:|----------|---------|---------|-----------|-----------|----------|-----------|",
    ]
    
    for i, r in enumerate(results, 1):
        title_short = (r["title"][:30] + "...") if len(r["title"]) > 30 else r["title"]
        lines.append(
            f"| {i} | [{r['video_id']}]({r['tiktok_url']}) "
            f"| @{r['creator']} "
            f"| {title_short} "
            f"| {r['duration_sec']}s "
            f"| {r['size_kb']}KB "
            f"| {r['play_count']:,} "
            f"| {r['keyframes_count']}/6 |"
        )
    
    lines.append("")
    lines.append("## Xác minh")
    lines.append("Mỗi video đã được kiểm tra bằng `ffprobe` trước khi ghi nhận.")
    lines.append("File progress log chi tiết: `data/download_progress.jsonl`")
    
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    main()
