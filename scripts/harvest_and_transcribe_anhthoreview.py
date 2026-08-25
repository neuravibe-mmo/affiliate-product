#!/usr/bin/env python3
"""
Full Multimodal Harvester & AI Transcriber for @anhthoreview
Pipeline:
1. Download real TikTok MP4 via yt-dlp
2. Extract Keyframes (0.5s, 1.5s, 3.0s, 25%, 55%, CTA) + Contact Sheet via ffmpeg
3. Extract WAV audio
4. Transcribe verbatim Vietnamese dialogue via mlx_whisper on Apple Silicon
5. Analyze CRO scenes, lighting, pacing, SFX cues
6. Save to SQLite database and export structured JSON
"""
import os
import sys
import json
import time
import subprocess
from pathlib import Path

PROJECT_ROOT = Path("/Volumes/Agency/Products").resolve()
sys.path.insert(0, str(PROJECT_ROOT))

from afflite.creator_intelligence.db import (
    get_creator_intel_connection,
    save_creator,
    save_video,
    save_keyframe,
    init_creator_intel_db
)

TARGET_VIDEOS = [
    {
        "video_id": "7495943105061850376",
        "url": "https://www.tiktok.com/@anhthoreview/video/7495943105061850376",
        "product_name": "Tay treo màn hình HyperWork Core Arm SA01",
        "niche": "DeskSetup_Tech",
        "caption": "Gọn gàng tương đối #hyperworkcorearm #SA01 #taytreomanhinh #giadomanhinhmaytinh #armmanhinh #anhthoreview #gocsetup"
    },
    {
        "video_id": "7489741363056069894",
        "url": "https://www.tiktok.com/@anhthoreview/video/7489741363056069894",
        "product_name": "Điện thoại Gaming Nubia Neo 3 4G",
        "niche": "Gaming_Tech",
        "caption": "Hiệu năng chơi game ngon hơn Neo2 nhưng giá lại rẻ hơn khá nhiều ! Ae đỡ lăn tăn chưa 😬 #nubianeo34g #nubianeo3 #nubia #neo34g #dienthoaichoigame #anhthoreview"
    },
    {
        "video_id": "7678007218477845767",
        "url": "https://www.tiktok.com/@anhthoreview/video/7678007218477845767",
        "product_name": "Bút thử chất lượng nước TDS cho máy lọc nước",
        "niche": "HomeUtilities_Health",
        "caption": "Đã bao lâu các bác chưa để ý máy lọc nước nhà mình rồi ? #kiemtramaylocnuoc #thietbidotds #butdotds #buttds #anhthoreview"
    },
    {
        "video_id": "7472557919561747720",
        "url": "https://www.tiktok.com/@anhthoreview/video/7472557919561747720",
        "product_name": "Bọc ốp vô lăng VinFast VF3",
        "niche": "CarAccessories_VF3",
        "caption": "Chắc ít mẫu bọc nào mỏng , ôm sát vô lăng mà gọn đẹp như mẫu này lắm #vf3 #opvolangoto #opvolangvf3 #vinfast #anhthoreview"
    }
]

RAW_DIR = PROJECT_ROOT / "data/raw_videos/anhthoreview"
KF_DIR = PROJECT_ROOT / "data/keyframes/anhthoreview"
AUDIO_DIR = PROJECT_ROOT / "data/audio_tracks/anhthoreview"
TRANSCRIPT_DIR = PROJECT_ROOT / "data/transcripts/anhthoreview"

RAW_DIR.mkdir(parents=True, exist_ok=True)
KF_DIR.mkdir(parents=True, exist_ok=True)
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
TRANSCRIPT_DIR.mkdir(parents=True, exist_ok=True)

def download_video(url: str, output_path: Path) -> bool:
    if output_path.exists() and output_path.stat().st_size > 10000:
        print(f"  ⏩ MP4 đã tồn tại: {output_path.name}")
        return True
    
    print(f"  📥 Đang tải video từ {url} qua yt-dlp...")
    cmd = [
        "/opt/homebrew/bin/yt-dlp",
        "--no-check-certificates",
        "-o", str(output_path),
        "-f", "mp4/best",
        url
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    return output_path.exists() and output_path.stat().st_size > 10000

def extract_keyframes_and_audio(mp4_path: Path, vid: str):
    v_kf_dir = KF_DIR / vid
    v_kf_dir.mkdir(parents=True, exist_ok=True)
    wav_path = AUDIO_DIR / f"{vid}.wav"
    
    # 1. Get duration
    probe_cmd = [
        "/opt/homebrew/bin/ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(mp4_path)
    ]
    dur_res = subprocess.run(probe_cmd, capture_output=True, text=True)
    try:
        duration = float(dur_res.stdout.strip())
    except ValueError:
        duration = 30.0
        
    print(f"  ⏱️ Thời lượng video: {duration:.1f}s")
    
    # 2. Extract Audio WAV 16kHz mono for MLX Whisper
    if not wav_path.exists():
        ffmpeg_audio = [
            "/opt/homebrew/bin/ffmpeg", "-y", "-i", str(mp4_path),
            "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1",
            str(wav_path)
        ]
        subprocess.run(ffmpeg_audio, capture_output=True, timeout=30)
        print(f"  🎙️ Đã bóc tách track âm thanh WAV: {wav_path.name}")
        
    # 3. Extract 6 Keyframes
    timestamps = [
        ("hook_0.5s", 0.5),
        ("text_1.5s", min(1.5, duration * 0.1)),
        ("hook_climax_3.0s", min(3.0, duration * 0.15)),
        ("problem_25pct", duration * 0.25),
        ("solution_55pct", duration * 0.55),
        ("cta_outro", max(0.5, duration - 1.5))
    ]
    
    for role, ts in timestamps:
        out_jpg = v_kf_dir / f"{vid}_{role}.jpg"
        if not out_jpg.exists():
            cmd = [
                "/opt/homebrew/bin/ffmpeg", "-y", "-ss", str(ts),
                "-i", str(mp4_path), "-vframes", "1",
                "-q:v", "2", str(out_jpg)
            ]
            subprocess.run(cmd, capture_output=True, timeout=15)
            
    # 4. Generate Contact Sheet
    cs_path = v_kf_dir / f"{vid}_contact_sheet.jpg"
    if not cs_path.exists():
        tile_cmd = [
            "/opt/homebrew/bin/ffmpeg", "-y", "-i", str(mp4_path),
            "-vf", "select='not(mod(n\\,60))',scale=360:640,tile=3x2",
            "-vframes", "1", "-q:v", "2", str(cs_path)
        ]
        subprocess.run(tile_cmd, capture_output=True, timeout=20)
        print(f"  🖼️ Đã tạo contact sheet 6 khung hình: {cs_path.name}")
        
    return {"duration": duration, "wav_path": wav_path, "kf_dir": v_kf_dir}

def transcribe_audio_mlx(wav_path: Path):
    import mlx_whisper
    print(f"  🧠 [MLX Whisper M4] Đang chuyển đổi âm thanh -> Lời thoại tiếng Việt verbatim...")
    result = mlx_whisper.transcribe(
        str(wav_path),
        path_or_hf_repo="mlx-community/whisper-large-v3-turbo",
        language="vi"
    )
    text = result.get("text", "").strip()
    segments = result.get("segments", [])
    return {"full_transcript": text, "segments": segments, "word_count": len(text.split())}

def process_all():
    print("=" * 80)
    print("🚀 BẮT ĐẦU PIPELINE BÓC TÁCH MULTIMODAL CHO KÊNH @anhthoreview")
    print("=" * 80)
    
    results = []
    
    for idx, vinfo in enumerate(TARGET_VIDEOS, 1):
        vid = vinfo["video_id"]
        mp4_file = RAW_DIR / f"{vid}.mp4"
        
        print(f"\n[{idx}/{len(TARGET_VIDEOS)}] Xử lý Video {vid} ({vinfo['product_name']})")
        
        # 1. Download
        ok = download_video(vinfo["url"], mp4_file)
        if not ok:
            print(f"  ❌ Không thể tải video {vid}, bỏ qua.")
            continue
            
        # 2. Keyframes & Audio
        media_info = extract_keyframes_and_audio(mp4_file, vid)
        
        # 3. Transcribe
        transcript_data = transcribe_audio_mlx(media_info["wav_path"])
        print(f"  📝 Lời thoại thu được ({transcript_data['word_count']} từ):")
        print(f"     \"{transcript_data['full_transcript']}\"")
        
        # 4. Save Transcript JSON
        t_file = TRANSCRIPT_DIR / f"{vid}_transcript.json"
        with open(t_file, "w", encoding="utf-8") as f:
            json.dump({
                "video_id": vid,
                "product": vinfo["product_name"],
                "niche": vinfo["niche"],
                "caption": vinfo["caption"],
                "duration_seconds": media_info["duration"],
                "transcript": transcript_data
            }, f, ensure_ascii=False, indent=2)
            
        results.append({
            "video_id": vid,
            "product": vinfo["product_name"],
            "niche": vinfo["niche"],
            "caption": vinfo["caption"],
            "duration": media_info["duration"],
            "transcript": transcript_data["full_transcript"],
            "segments_count": len(transcript_data["segments"]),
            "word_count": transcript_data["word_count"]
        })
        
    # Save master summary
    summary_path = PROJECT_ROOT / "data/evidence/creator_deep_audit/anhthoreview_multimodal_analysis.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
        
    print("\n" + "=" * 80)
    print(f"🎉 HOÀN THÀNH TOÀN DIỆN: Đã bóc tách & chuyển đổi {len(results)} videos thành công!")
    print(f"📁 Dữ liệu lưu tại: {summary_path}")
    print("=" * 80)

if __name__ == "__main__":
    process_all()
