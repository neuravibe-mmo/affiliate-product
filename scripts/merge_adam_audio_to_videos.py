#!/usr/bin/env python3
"""
Merges Mastered Adam Voiceover Audio with 1080x1920 MP4 Videos
"""
import os
import subprocess
import glob

PROJECTS_DIR = "/Volumes/Agency/Products/videofactory_projects/aiev_okcmeng_cleaning_trio"
VF_DIR = "/Volumes/Agency/VideoFactory/video-projects/aiev_okcmeng_cleaning_trio"

projects = ["video_1_shock_foam_action", "video_2_battle_comparison", "video_3_multi_surface_challenge"]

for p_id in projects:
    p_path = os.path.join(PROJECTS_DIR, p_id)
    renders_dir = os.path.join(p_path, "renders")
    
    video_in = os.path.join(renders_dir, f"{p_id}_1080x1920.mp4")
    audio_in = os.path.join(renders_dir, f"{p_id}_adam_mastered.wav")
    final_out = os.path.join(renders_dir, f"{p_id}_ADAM_VOICE_FINAL.mp4")
    
    print(f"\n🎬 [Multiplexing Audio & Video] Ghép tiếng Adam cho {p_id}...")
    
    # Merge video and audio with FFmpeg (AAC audio, H.264 video, shortest stream duration sync)
    cmd = [
        "/opt/homebrew/bin/ffmpeg", "-y",
        "-i", video_in,
        "-i", audio_in,
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        final_out
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    
    # Mirror to VideoFactory directory as well
    vf_final = os.path.join(VF_DIR, p_id, "renders", f"{p_id}_ADAM_VOICE_FINAL.mp4")
    os.makedirs(os.path.dirname(vf_final), exist_ok=True)
    subprocess.run(["cp", final_out, vf_final], check=True)
    
    print(f"✅ Video hoàn chỉnh: {final_out} ({os.path.getsize(final_out)/1024/1024:.2f} MB)")

print("\n🎉 ĐÃ XUẤT BẢN THÀNH CÔNG 3 VIDEO TIKTOK AFFILIATE 9:16 CÓ GIỌNG ĐỌC ADAM & SFX HOÀN HẢO!")
