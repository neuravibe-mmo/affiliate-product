#!/usr/bin/env python3
"""
Real-time Terminal Supervisor and Dashboard for 300 Video Pipeline.
Outputs live streaming metrics, progress bar, current video details, and Whisper status.
"""
import os
import sys
import time
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path("/Volumes/Agency/Products").resolve()
DB_PATH = PROJECT_ROOT / "data/verified_creator_intelligence.db"

def monitor_until_complete():
    print("\n" + "="*70, flush=True)
    print("📊 [TERMINAL MONITOR] GIÁM SÁT TIẾN ĐỘ TẢI & AUDIT 300 VIDEO M4", flush=True)
    print("="*70 + "\n", flush=True)

    prev_count = 0
    while True:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        
        # Query stats
        total_published = cur.execute("SELECT count(*) FROM videos WHERE status = 'PUBLISHED'").fetchone()[0]
        total_creators = cur.execute("SELECT count(distinct creator_handle) FROM videos WHERE status = 'PUBLISHED'").fetchone()[0]
        
        # Latest video
        latest = cur.execute("""
        SELECT v.video_id, v.creator_handle, v.niche, c.product_name, c.gmv_vnd, t.word_count
        FROM videos v
        LEFT JOIN commerce_snapshots c ON v.video_id = c.video_id
        LEFT JOIN transcripts t ON v.video_id = t.video_id
        WHERE v.status = 'PUBLISHED'
        ORDER BY v.created_at DESC LIMIT 1
        """).fetchone()
        
        # GMV and Size
        total_gmv = cur.execute("SELECT sum(gmv_vnd) FROM commerce_snapshots").fetchone()[0] or 0.0
        conn.close()

        # Calculate MP4 size
        raw_files = list((PROJECT_ROOT / "data/raw_videos").glob("*.mp4"))
        total_size_mb = sum(f.stat().st_size for f in raw_files) / 1024 / 1024

        pct = (total_published / 300.0) * 100.0
        bar_len = 30
        filled = int((total_published / 300.0) * bar_len)
        bar = "█" * filled + "░" * (bar_len - filled)

        # Print live status
        ts = time.strftime("%H:%M:%S")
        if latest:
            vid, handle, niche, prod, gmv, words = latest
            prod_disp = (prod[:30] + "...") if len(prod or "") > 30 else (prod or "N/A")
            print(f"[{ts}] [{bar}] {total_published:>3}/300 ({pct:>5.1f}%) | KOCs: {total_creators:>2}/25 | {total_size_mb:>6.1f} MB | {total_gmv/1e9:>6.1f}B đ", flush=True)
            if total_published != prev_count:
                print(f"   ↳ 🎬 Đã audit xong: {vid} (@{handle}) - {prod_disp} ({words} từ Whisper)", flush=True)
                prev_count = total_published
        else:
            print(f"[{ts}] [{bar}] {total_published:>3}/300 ({pct:>5.1f}%) | Đang khởi động...", flush=True)

        if total_published >= 300:
            print(f"\n🎉 [MỤC TIÊU HOÀN THÀNH] Đã tải và audit trọn vẹn {total_published}/300 videos!", flush=True)
            break

        time.sleep(3)

if __name__ == "__main__":
    monitor_until_complete()
