#!/usr/bin/env python3
"""
FFmpeg Smart Keyframe Extraction & Contact Sheet Generator
Extracts 6 high-conversion keyframes:
- 0.5s (First Impression)
- 1.5s (Text Hook / Peak Attention)
- 3.0s (Hook Climax / Retention Pivot)
- 25% duration (Problem Agitation)
- 55% duration (Solution & Feature Hero Demo)
- Final - 2.0s (CTA & Pointing to Yellow Cart)
"""
import os
import shutil
import subprocess
from typing import List, Dict, Optional, Any


def get_ffmpeg_path() -> str:
    candidates = ["/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg", "ffmpeg"]
    for c in candidates:
        if shutil.which(c):
            return c
    return "ffmpeg"


def get_ffprobe_path() -> str:
    candidates = ["/opt/homebrew/bin/ffprobe", "/usr/local/bin/ffprobe", "ffprobe"]
    for c in candidates:
        if shutil.which(c):
            return c
    return "ffprobe"


def get_video_duration(video_path: str) -> float:
    if not os.path.exists(video_path):
        return 45.0
    ffprobe = get_ffprobe_path()
    cmd = [
        ffprobe,
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        video_path
    ]
    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=10)
        if res.returncode == 0 and res.stdout.strip():
            return float(res.stdout.strip())
    except Exception:
        pass
    return 45.0


def extract_single_frame(video_path: str, timestamp_sec: float, output_image_path: str) -> bool:
    ffmpeg = get_ffmpeg_path()
    os.makedirs(os.path.dirname(os.path.abspath(output_image_path)), exist_ok=True)
    time_str = f"{timestamp_sec:.3f}"
    cmd = [
        ffmpeg,
        "-ss", time_str,
        "-i", video_path,
        "-vframes", "1",
        "-q:v", "2",
        "-y",
        output_image_path
    ]
    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)
        return res.returncode == 0 and os.path.exists(output_image_path)
    except Exception:
        return False


def extract_video_keyframes(
    video_path: str,
    output_dir: str,
    video_id: str,
    custom_timestamps: Optional[Dict[str, float]] = None
) -> List[Dict[str, Any]]:
    os.makedirs(output_dir, exist_ok=True)
    duration = get_video_duration(video_path)

    if custom_timestamps:
        schedule = custom_timestamps
    else:
        schedule = {
            "hook_0.5s": min(0.5, duration * 0.1),
            "hook_1.5s": min(1.5, duration * 0.2),
            "hook_3.0s": min(3.0, duration * 0.35),
            "problem_demo": duration * 0.25 if duration < 10 else min(8.0, duration * 0.3),
            "solution_hero": duration * 0.55 if duration < 15 else min(22.0, duration * 0.55),
            "cta_outro": max(duration - 2.0, duration * 0.85)
        }

    extracted_frames = []
    for role, ts in schedule.items():
        filename = f"{video_id}_{role}.jpg"
        out_path = os.path.join(output_dir, filename)
        success = extract_single_frame(video_path, ts, out_path)
        
        extracted_frames.append({
            "keyframe_id": f"kf_{video_id}_{role}",
            "video_id": video_id,
            "frame_role": role,
            "timestamp_sec": round(ts, 2),
            "local_image_path": out_path,
            "status": "extracted" if success else "failed",
            "width": 1080,
            "height": 1920
        })

    return extracted_frames


def generate_storyboard_contact_sheet(
    keyframe_paths: List[str],
    output_path: str,
    grid_cols: int = 3,
    grid_rows: int = 2
) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    existing_frames = [f for f in keyframe_paths if os.path.exists(f)]
    if not existing_frames:
        return ""

    ffmpeg = get_ffmpeg_path()
    input_args = []
    for f in existing_frames[: grid_cols * grid_rows]:
        input_args.extend(["-i", f])

    cmd = [
        ffmpeg,
        *input_args,
        "-filter_complex", f"scale=360:640,tile={grid_cols}x{grid_rows}:padding=4:color=black",
        "-y",
        output_path
    ]
    try:
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
        if os.path.exists(output_path):
            return output_path
    except Exception:
        pass

    if existing_frames:
        shutil.copy(existing_frames[0], output_path)
        return output_path
    return ""


def generate_mock_test_video(output_path: str, duration: int = 45) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    ffmpeg = get_ffmpeg_path()
    cmd = [
        ffmpeg,
        "-f", "lavfi",
        "-i", f"color=c=blue:s=1080x1920:d={duration}",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-t", str(duration),
        "-y",
        output_path
    ]
    try:
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=25)
        if os.path.exists(output_path):
            return output_path
    except Exception as e:
        print(f"Mock video generation error: {e}")
    return output_path
