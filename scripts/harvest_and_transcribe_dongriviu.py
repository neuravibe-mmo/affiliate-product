#!/usr/bin/env python3
"""
Harvest & Transcribe Top Shoppable Videos for Creator @dongriviu
Extracts verbatim audio transcripts using MLX Whisper Large-v3-Turbo on Apple Silicon.
"""
import os
import json
import time
import subprocess
from pathlib import Path
import mlx_whisper

DATA_DIR = Path("/Volumes/Agency/Products/data")
RAW_DIR = DATA_DIR / "raw_videos" / "dongriviu"
AUDIO_DIR = DATA_DIR / "audio_tracks" / "dongriviu"
TRANSCRIPTS_DIR = DATA_DIR / "transcripts" / "dongriviu"
KEYFRAMES_DIR = DATA_DIR / "keyframes" / "dongriviu"

for d in [RAW_DIR, AUDIO_DIR, TRANSCRIPTS_DIR, KEYFRAMES_DIR]:
    d.mkdir(parents=True, exist_ok=True)

TARGET_VIDEOS = [
    {
        "id": "7676812604999978248",
        "url": "https://www.tiktok.com/@dongriviu/video/7676812604999978248",
        "title": "Theo ae cáp sạc 30-40k thì dùng lõi đồng gì?",
        "niche": "Tech_ChargingCables",
        "product": "Cáp sạc nhanh Acer Type-C / Lightning 30k"
    },
    {
        "id": "7666685574815780103",
        "url": "https://www.tiktok.com/@dongriviu/video/7666685574815780103",
        "title": "Ae cùng thẩm mạch củ sạc nhanh 45W 1 cổng Ugreen nhé!",
        "niche": "Tech_FastChargers",
        "product": "Củ sạc nhanh 45W 1 cổng Ugreen Nexode"
    },
    {
        "id": "7677812057932172551",
        "url": "https://www.tiktok.com/@dongriviu/video/7677812057932172551",
        "title": "Nội soi sạc dự phòng 20000mAh GUTEK",
        "niche": "Tech_PowerBanks",
        "product": "Sạc dự phòng 20000mAh GUTEK"
    }
]

def process_all():
    results = []
    print("🚀 Bắt đầu tải và bóc tách nội dung cho creator @dongriviu...")
    
    for v in TARGET_VIDEOS:
        vid = v["id"]
        mp4_path = RAW_DIR / f"{vid}.mp4"
        wav_path = AUDIO_DIR / f"{vid}.wav"
        json_path = TRANSCRIPTS_DIR / f"{vid}_transcript.json"
        
        print(f"\n--- [VIDEO {vid}] {v['title']} ---")
        
        # 1. Download Video Audio
        if not mp4_path.exists() or mp4_path.stat().st_size < 1000:
            print(f"📥 Đang tải video: {v['url']}")
            cmd_dl = [
                "/opt/homebrew/bin/yt-dlp",
                "--no-check-certificates",
                "-o", str(mp4_path),
                "-f", "mp4/best",
                v["url"]
            ]
            subprocess.run(cmd_dl, capture_output=True)
            
        # 2. Extract 16kHz mono WAV for MLX Whisper
        if mp4_path.exists() and mp4_path.stat().st_size > 1000:
            print(f"🎵 Trích xuất audio 16kHz mono WAV...")
            cmd_audio = [
                "/opt/homebrew/bin/ffmpeg", "-y",
                "-i", str(mp4_path),
                "-vn", "-acodec", "pcm_s16le",
                "-ar", "16000", "-ac", "1",
                str(wav_path)
            ]
            subprocess.run(cmd_audio, capture_output=True)
            
        # 3. Transcribe with MLX Whisper
        if wav_path.exists() and wav_path.stat().st_size > 1000:
            print(f"🧠 Chạy MLX Whisper Large-v3-Turbo trên Apple Silicon...")
            t0 = time.time()
            stt = mlx_whisper.transcribe(
                str(wav_path),
                path_or_hf_repo="mlx-community/whisper-large-v3-turbo",
                language="vi"
            )
            dur = time.time() - t0
            print(f"✅ Hoàn thành transcription trong {dur:.2f}s!")
            
            transcript_text = stt.get("text", "").strip()
            segments = stt.get("segments", [])
            
            record = {
                "video_id": vid,
                "product": v["product"],
                "niche": v["niche"],
                "title": v["title"],
                "url": v["url"],
                "transcript": transcript_text,
                "word_count": len(transcript_text.split()),
                "segments": [
                    {
                        "start": s.get("start"),
                        "end": s.get("end"),
                        "text": s.get("text", "").strip()
                    } for s in segments
                ]
            }
            
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(record, f, ensure_ascii=False, indent=2)
                
            results.append(record)
            print(f"📝 Lời thoại: \"{transcript_text[:150]}...\" ({len(transcript_text.split())} từ)")
        else:
            print(f"⚠️ Không tìm thấy track audio cho video {vid}")
            
    print(f"\n🎉 Đã xử lý thành công {len(results)}/3 video của creator @dongriviu!")
    return results

if __name__ == "__main__":
    process_all()
