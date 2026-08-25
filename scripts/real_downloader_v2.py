#!/usr/bin/env python3
"""
REAL Video Downloader v2 — Actually works, no fake data.

Pipeline:
1. yt-dlp --flat-playlist  → list real video IDs from TikTok creator profiles
2. TikWM single-video API  → download no-watermark MP4
3. ffprobe                  → verify each file is playable (video+audio streams)
4. FFmpeg                   → extract 6 keyframes at strategic timestamps
5. JSONL progress log       → every action logged honestly

Usage:
    python3 scripts/real_downloader_v2.py [--creators him_zhen9,riviulv1] [--max-per-creator 20]
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path("/Volumes/Agency/Products")
RAW_DIR = PROJECT_ROOT / "data" / "raw_videos"
KEYFRAMES_DIR = PROJECT_ROOT / "data" / "keyframes"
PROGRESS_LOG = PROJECT_ROOT / "data" / "real_download_progress.jsonl"
REPORT_FILE = PROJECT_ROOT / "data" / "real_download_report.md"

RAW_DIR.mkdir(parents=True, exist_ok=True)
KEYFRAMES_DIR.mkdir(parents=True, exist_ok=True)

TIKWM_API = "https://www.tikwm.com/api/"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"

# Default creators to research
DEFAULT_CREATORS = [
    "him_zhen9",
    "riviulv1",
    "onggiaoreview",
    "vananh_28120911",
    "chubereview",
    "kienreview90",
    "bepnamchill",
]


# ─── STEP 1: List real videos via yt-dlp ─────────────────────────
def list_creator_videos(creator: str, max_count: int = 30) -> list[dict]:
    """Use yt-dlp --flat-playlist to get real 19-digit video IDs."""
    print(f"  🔍 yt-dlp: listing videos for @{creator}...", flush=True)
    cmd = [
        "yt-dlp", "--flat-playlist",
        "--print", "%(id)s\t%(title)s\t%(duration)s\t%(view_count)s",
        f"https://www.tiktok.com/@{creator}",
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    except subprocess.TimeoutExpired:
        print(f"  ⚠️ yt-dlp timed out for @{creator}", flush=True)
        return []

    videos = []
    for line in result.stdout.strip().split("\n"):
        parts = line.split("\t")
        if len(parts) >= 2:
            vid = parts[0].strip()
            title = parts[1].strip()
            duration = parts[2].strip() if len(parts) > 2 else "NA"
            views = parts[3].strip() if len(parts) > 3 else "NA"
            if len(vid) == 19 and vid.isdigit():
                videos.append({
                    "id": vid,
                    "title": title,
                    "duration": duration,
                    "views": views,
                })

    print(f"  📋 Found {len(videos)} real videos for @{creator}", flush=True)
    return videos[:max_count]


# ─── STEP 2: Download MP4 via TikWM ──────────────────────────────
def download_video(video_id: str, creator: str) -> dict:
    """Download via TikWM. Returns info dict or None."""
    out_path = RAW_DIR / f"{video_id}.mp4"

    # Skip if already downloaded and valid
    if out_path.exists() and out_path.stat().st_size > 50_000:
        return {"path": str(out_path), "size": out_path.stat().st_size, "cached": True}

    tiktok_url = f"https://www.tiktok.com/@{creator}/video/{video_id}"
    body = f"url={tiktok_url}&hd=1".encode("utf-8")
    req = urllib.request.Request(
        TIKWM_API, data=body,
        headers={"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded"},
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        return {"error": f"API request failed: {e}"}

    if result.get("code") != 0 or not result.get("data"):
        return {"error": f"API error: {result.get('msg', 'unknown')}"}

    data = result["data"]
    dl_url = data.get("hdplay") or data.get("play")
    if not dl_url:
        return {"error": "No download URL in API response"}

    # Download the actual file
    try:
        dl_req = urllib.request.Request(dl_url, headers={"User-Agent": UA})
        with urllib.request.urlopen(dl_req, timeout=120) as dl_resp:
            content = dl_resp.read()
    except Exception as e:
        return {"error": f"Download failed: {e}"}

    if len(content) < 50_000:
        return {"error": f"File too small: {len(content)} bytes"}

    with open(out_path, "wb") as f:
        f.write(content)

    return {
        "path": str(out_path),
        "size": len(content),
        "cached": False,
        "api_title": data.get("title", ""),
        "api_duration": data.get("duration", 0),
        "api_plays": data.get("play_count", 0),
        "api_likes": data.get("digg_count", 0),
    }


# ─── STEP 3: Verify with ffprobe ─────────────────────────────────
def verify_video(mp4_path: str) -> dict | None:
    """ffprobe verification. Returns metadata or None if invalid."""
    try:
        result = subprocess.run(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration,size",
                "-show_entries", "stream=codec_name,codec_type,width,height",
                "-of", "json", mp4_path,
            ],
            capture_output=True, text=True, timeout=10,
        )
        probe = json.loads(result.stdout)
    except Exception as e:
        return None

    streams = probe.get("streams", [])
    fmt = probe.get("format", {})
    duration = float(fmt.get("duration", 0))
    has_video = any(s.get("codec_type") == "video" for s in streams)
    has_audio = any(s.get("codec_type") == "audio" for s in streams)
    video_s = next((s for s in streams if s.get("codec_type") == "video"), {})

    if not has_video or duration < 2.0:
        return None

    return {
        "duration": round(duration, 2),
        "has_video": True,
        "has_audio": has_audio,
        "codec": video_s.get("codec_name", "?"),
        "width": video_s.get("width", 0),
        "height": video_s.get("height", 0),
    }


# ─── STEP 4: Extract keyframes ───────────────────────────────────
def extract_keyframes(video_id: str, mp4_path: str, duration: float) -> int:
    """Extract 6 keyframes. Returns count extracted."""
    kf_dir = KEYFRAMES_DIR / video_id
    kf_dir.mkdir(parents=True, exist_ok=True)

    timestamps = {
        "hook_0.5s": min(0.5, duration - 0.1),
        "text_1.5s": min(1.5, duration - 0.1),
        "climax_3s": min(3.0, duration - 0.1),
        "mid_25pct": duration * 0.25,
        "mid_55pct": duration * 0.55,
        "cta_end": max(duration - 2.0, duration * 0.9),
    }

    count = 0
    for label, ts in timestamps.items():
        out_file = kf_dir / f"{video_id}_{label}.jpg"
        if out_file.exists() and out_file.stat().st_size > 100:
            count += 1
            continue
        try:
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-y",
                    "-ss", f"{ts:.2f}", "-i", mp4_path,
                    "-frames:v", "1", "-q:v", "2", str(out_file),
                ],
                timeout=10, capture_output=True,
            )
            if out_file.exists() and out_file.stat().st_size > 100:
                count += 1
        except Exception:
            pass

    return count


# ─── LOGGING ──────────────────────────────────────────────────────
def log_event(event: dict):
    with open(PROGRESS_LOG, "a", encoding="utf-8") as f:
        event["timestamp"] = datetime.now().isoformat()
        f.write(json.dumps(event, ensure_ascii=False) + "\n")


# ─── MAIN ─────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Real TikTok Video Downloader")
    parser.add_argument("--creators", type=str, default=",".join(DEFAULT_CREATORS),
                        help="Comma-separated creator handles")
    parser.add_argument("--max-per-creator", type=int, default=20,
                        help="Max videos per creator")
    args = parser.parse_args()

    creators = [c.strip() for c in args.creators.split(",") if c.strip()]

    print("=" * 70, flush=True)
    print("🚀 REAL VIDEO DOWNLOADER v2", flush=True)
    print(f"   Creators: {creators}", flush=True)
    print(f"   Max per creator: {args.max_per_creator}", flush=True)
    print(f"   Started: {datetime.now().isoformat()}", flush=True)
    print("=" * 70, flush=True)

    # Clear old progress
    if PROGRESS_LOG.exists():
        PROGRESS_LOG.unlink()

    results = []  # verified videos
    skipped_creators = []
    stats = {"listed": 0, "downloaded": 0, "verified": 0, "failed": 0, "cached": 0}

    for c_idx, creator in enumerate(creators, 1):
        print(f"\n{'='*60}", flush=True)
        print(f"👤 [{c_idx}/{len(creators)}] @{creator}", flush=True)
        print(f"{'='*60}", flush=True)

        # Step 1: List
        videos = list_creator_videos(creator, args.max_per_creator)
        if not videos:
            skipped_creators.append(creator)
            log_event({"event": "creator_skip", "creator": creator, "reason": "no_videos"})
            time.sleep(2)
            continue

        stats["listed"] += len(videos)
        log_event({"event": "creator_listed", "creator": creator, "count": len(videos)})

        for v_idx, video in enumerate(videos, 1):
            vid = video["id"]
            title = video["title"][:50]
            print(f"\n  [{v_idx}/{len(videos)}] {vid}: {title}", flush=True)

            # Step 2: Download
            dl_result = download_video(vid, creator)
            if "error" in dl_result:
                print(f"  ❌ {dl_result['error']}", flush=True)
                stats["failed"] += 1
                log_event({"event": "download_fail", "video_id": vid, "creator": creator, "error": dl_result["error"]})
                time.sleep(1)
                continue

            mp4_path = dl_result["path"]
            size_kb = dl_result["size"] // 1024
            if dl_result.get("cached"):
                stats["cached"] += 1
                print(f"  ⏩ Cached: {size_kb}KB", flush=True)
            else:
                stats["downloaded"] += 1
                print(f"  📥 Downloaded: {size_kb}KB", flush=True)

            # Step 3: Verify
            probe = verify_video(mp4_path)
            if not probe:
                print(f"  ❌ ffprobe FAILED — removing file", flush=True)
                os.unlink(mp4_path)
                stats["failed"] += 1
                log_event({"event": "verify_fail", "video_id": vid, "creator": creator})
                continue

            stats["verified"] += 1
            print(f"  ✅ Verified: {probe['codec']} {probe['width']}x{probe['height']} {probe['duration']}s", flush=True)

            # Step 4: Keyframes
            kf_count = extract_keyframes(vid, mp4_path, probe["duration"])
            print(f"  🖼️  Keyframes: {kf_count}/6", flush=True)

            record = {
                "video_id": vid,
                "creator": creator,
                "title": video["title"],
                "tiktok_url": f"https://www.tiktok.com/@{creator}/video/{vid}",
                "mp4_path": mp4_path,
                "size_kb": size_kb,
                "duration_sec": probe["duration"],
                "resolution": f"{probe['width']}x{probe['height']}",
                "codec": probe["codec"],
                "has_audio": probe["has_audio"],
                "keyframes": kf_count,
                "api_plays": dl_result.get("api_plays", "N/A"),
                "api_likes": dl_result.get("api_likes", "N/A"),
            }
            results.append(record)
            log_event({"event": "verified", **record})

            # Polite delay
            time.sleep(1.0)

        # Delay between creators
        time.sleep(3)

    # ─── Final report ─────────────────────────────────────────────
    total_size = sum(r["size_kb"] for r in results)
    print(f"\n{'='*70}", flush=True)
    print(f"🏁 FINAL REPORT", flush=True)
    print(f"{'='*70}", flush=True)
    print(f"  Creators processed:  {len(creators)}", flush=True)
    print(f"  Creators skipped:    {len(skipped_creators)} {skipped_creators}", flush=True)
    print(f"  Videos listed:       {stats['listed']}", flush=True)
    print(f"  Videos downloaded:   {stats['downloaded']} new + {stats['cached']} cached", flush=True)
    print(f"  Videos VERIFIED:     {stats['verified']}", flush=True)
    print(f"  Videos failed:       {stats['failed']}", flush=True)
    print(f"  Total size:          {total_size // 1024} MB", flush=True)
    print(f"  Progress log:        {PROGRESS_LOG}", flush=True)

    # Write markdown report
    write_report(results, skipped_creators, stats)
    print(f"  Report:              {REPORT_FILE}", flush=True)

    # Summary per creator
    creators_seen = {}
    for r in results:
        c = r["creator"]
        if c not in creators_seen:
            creators_seen[c] = {"count": 0, "size_kb": 0}
        creators_seen[c]["count"] += 1
        creators_seen[c]["size_kb"] += r["size_kb"]

    print(f"\n  Per-creator breakdown:", flush=True)
    for c, s in sorted(creators_seen.items(), key=lambda x: -x[1]["count"]):
        print(f"    @{c}: {s['count']} videos, {s['size_kb']//1024} MB", flush=True)


def write_report(results, skipped, stats):
    lines = [
        "# 📊 Báo Cáo Tải Video Thực Tế (v2)",
        f"",
        f"> Thời gian: {datetime.now().isoformat()}",
        f"> Script: `scripts/real_downloader_v2.py`",
        f"> Phương pháp: yt-dlp (liệt kê) + TikWM API (tải) + ffprobe (xác minh)",
        f"",
        f"## Tổng kết",
        f"- **Videos xác minh thành công (ffprobe OK)**: {stats['verified']}",
        f"- **Videos thất bại**: {stats['failed']}",
        f"- **Tổng dung lượng**: {sum(r['size_kb'] for r in results) // 1024} MB",
        f"- **Creators bỏ qua (không lấy được video)**: {', '.join(skipped) if skipped else 'Không'}",
        f"",
        f"## Chi tiết",
        f"",
        f"| # | Video ID | Creator | Tiêu đề | Thời lượng | Dung lượng | Codec | Keyframes |",
        f"|--:|----------|---------|---------|-----------|-----------|-------|-----------|",
    ]

    for i, r in enumerate(results, 1):
        title = (r["title"][:35] + "...") if len(r["title"]) > 35 else r["title"]
        lines.append(
            f"| {i} | [{r['video_id']}]({r['tiktok_url']}) "
            f"| @{r['creator']} | {title} "
            f"| {r['duration_sec']}s | {r['size_kb']}KB "
            f"| {r['codec']} | {r['keyframes']}/6 |"
        )

    lines += [
        "",
        "## Xác minh",
        "- Mỗi video được kiểm tra bằng `ffprobe` — chỉ ghi nhận nếu có video stream và duration ≥ 2s.",
        "- File thất bại ffprobe bị xóa khỏi ổ cứng.",
        f"- Log chi tiết: `{PROGRESS_LOG}`",
    ]

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    main()
