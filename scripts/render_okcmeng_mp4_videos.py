#!/usr/bin/env python3
"""
Automated 1080x1920 MP4 Video Renderer for OKCMENG TikTok Affiliate Videos using FFmpeg
"""
import os
import json
import subprocess
import glob

PROJECTS_DIR = "/Volumes/Agency/Products/videofactory_projects/aiev_okcmeng_cleaning_trio"
VF_DIR = "/Volumes/Agency/VideoFactory/video-projects/aiev_okcmeng_cleaning_trio"

projects = ["video_1_shock_foam_action", "video_2_battle_comparison", "video_3_multi_surface_challenge"]

for p_id in projects:
    p_path = os.path.join(PROJECTS_DIR, p_id)
    renders_dir = os.path.join(p_path, "renders")
    os.makedirs(renders_dir, exist_ok=True)
    
    with open(os.path.join(p_path, "scenes_manifest.json"), "r") as f:
        scenes = json.load(f)
        
    output_mp4 = os.path.join(renders_dir, f"{p_id}_1080x1920.mp4")
    
    # Build concat demuxer file
    concat_txt = os.path.join(renders_dir, "concat.txt")
    with open(concat_txt, "w") as f:
        for sc in scenes:
            rel_asset = os.path.join(p_path, sc["visual_asset"])
            f.write(f"file '{rel_asset}'\n")
            f.write(f"duration {sc['duration']}\n")
        # repeat last file for ffmpeg concat requirement
        last_asset = os.path.join(p_path, scenes[-1]["visual_asset"])
        f.write(f"file '{last_asset}'\n")
        
    print(f"🎬 Đang render video TikTok 9:16: {p_id}...")
    # Render with FFmpeg (scale to 1080x1920, 30 fps, H.264 high quality, yuv420p)
    cmd = [
        "/opt/homebrew/bin/ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", concat_txt,
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-r", "30",
        "-pix_fmt", "yuv420p", output_mp4
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    
    # Copy to VideoFactory target as well
    vf_render = os.path.join(VF_DIR, p_id, "renders", f"{p_id}_1080x1920.mp4")
    os.makedirs(os.path.dirname(vf_render), exist_ok=True)
    subprocess.run(["cp", output_mp4, vf_render], check=True)
    
    print(f"✅ Render hoàn tất: {output_mp4} ({os.path.getsize(output_mp4)/1024/1024:.2f} MB)")

print("\n🎉 TOÀN BỘ 3 VIDEO MP4 TIKTOK AFFILIATE 9:16 ĐÃ ĐƯỢC RENDER HOÀN TẤT!")
