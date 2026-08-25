#!/usr/bin/env python3
"""Fail-closed pipeline for observed TikTok Shop affiliate video evidence.

This module deliberately lives beside, but never reads from, the legacy creator
intelligence database.  Nothing is considered verified merely because a media
file exists: publication requires observed creator, commerce, media, transcript,
and analysis evidence tied to a canonical 19-digit TikTok video ID.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sqlite3
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Mapping, Optional
from urllib.parse import urlparse

from afflite.chrome_profile_bridge import get_profile_context, _get_window_clause


SCHEMA_VERSION = "verified-video-manifest@1"
VIDEO_ID_RE = re.compile(r"^\d{19}$")
TIKTOK_VIDEO_PATH_RE = re.compile(r"^/@([^/]+)/video/(\d{19})/?$")
NICHES = {"Tech", "Workspace", "SmartHome", "Cleaning", "FoodBeverage"}
COMMERCE_SOURCES = {"FASTMOSS", "TIKTOK_AFFILIATE_CENTER", "TIKTOK_CREATOR_CENTER"}
STATUSES = {
    "DISCOVERED",
    "MEDIA_READY",
    "COMMERCE_VERIFIED",
    "ANALYZED",
    "PUBLISHED",
    "BLOCKED",
    "REJECTED",
}
KEYFRAME_ROLE_ORDER = [
    "hook_0.5s",
    "text_1.5s",
    "hook_climax_3.0s",
    "problem_25pct",
    "solution_55pct",
    "cta",
]
REQUIRED_KEYFRAME_ROLES = set(KEYFRAME_ROLE_ORDER)


class ManifestValidationError(ValueError):
    """The evidence manifest cannot enter the verified database."""


class PublicationGateError(RuntimeError):
    """A state transition or export attempted to bypass a verification gate."""


class _ClosingSQLiteConnection(sqlite3.Connection):
    """Commit/rollback and close when used as a context manager."""

    def __exit__(self, exc_type: Any, exc_value: Any, traceback: Any) -> bool:
        try:
            return bool(super().__exit__(exc_type, exc_value, traceback))
        finally:
            self.close()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _safe_resolve(project_root: Path, value: str, field: str) -> Path:
    if not isinstance(value, str) or not value.strip() or "\x00" in value:
        raise ManifestValidationError(f"{field} phải là đường dẫn tương đối hợp lệ")
    candidate = (project_root / value).resolve()
    root = project_root.resolve()
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise ManifestValidationError(f"{field} nằm ngoài workspace") from exc
    return candidate


def _require_text(mapping: Mapping[str, Any], field: str, context: str = "manifest") -> str:
    value = mapping.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ManifestValidationError(f"{context}.{field} là bắt buộc")
    return value.strip()


def _require_nonnegative_int(mapping: Mapping[str, Any], field: str, context: str) -> int:
    value = mapping.get(field)
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ManifestValidationError(f"{context}.{field} phải là số nguyên không âm")
    return value


def _require_positive_number(mapping: Mapping[str, Any], field: str, context: str) -> float:
    value = mapping.get(field)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        raise ManifestValidationError(f"{context}.{field} phải lớn hơn 0")
    return float(value)


def _validate_timestamp(value: str) -> str:
    try:
        parsed = datetime.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ManifestValidationError("commerce_snapshot.captured_at phải là ISO-8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ManifestValidationError("commerce_snapshot.captured_at phải có múi giờ")
    return value


class VerifiedManifestValidator:
    """Validate provenance and local paths without inventing missing values."""

    def __init__(self, project_root: Path | str):
        self.project_root = Path(project_root).resolve()

    def _validate_evidence_paths(self, values: Any, field: str) -> list[str]:
        if not isinstance(values, list) or not values:
            raise ManifestValidationError(f"{field} phải có ít nhất một tệp bằng chứng")
        normalized: list[str] = []
        for value in values:
            path = _safe_resolve(self.project_root, value, field)
            if not path.is_file() or path.stat().st_size <= 0:
                raise ManifestValidationError(f"{field} không tồn tại hoặc rỗng: {value}")
            normalized.append(str(path.relative_to(self.project_root)))
        return normalized

    def validate(self, payload: Mapping[str, Any]) -> dict[str, Any]:
        if not isinstance(payload, Mapping):
            raise ManifestValidationError("manifest phải là JSON object")
        if payload.get("schema_version") != SCHEMA_VERSION:
            raise ManifestValidationError(f"schema_version phải là {SCHEMA_VERSION}")
        if payload.get("provenance_type") != "OBSERVED":
            raise ManifestValidationError("provenance_type phải là OBSERVED; cấm dữ liệu synthetic")

        video_id = _require_text(payload, "video_id")
        if not VIDEO_ID_RE.fullmatch(video_id):
            raise ManifestValidationError("video_id phải gồm đúng 19 chữ số")

        canonical_url = _require_text(payload, "canonical_url")
        parsed_url = urlparse(canonical_url)
        if parsed_url.scheme != "https" or parsed_url.netloc.lower() not in {
            "www.tiktok.com",
            "tiktok.com",
        }:
            raise ManifestValidationError("canonical_url phải là URL HTTPS của TikTok")
        match = TIKTOK_VIDEO_PATH_RE.fullmatch(parsed_url.path)
        if not match or match.group(2) != video_id:
            raise ManifestValidationError("video_id trong canonical_url không khớp manifest")

        caption = _require_text(payload, "caption_original")
        niche = _require_text(payload, "niche")
        if niche not in NICHES:
            raise ManifestValidationError(f"niche không hợp lệ: {niche}")

        mp4_value = _require_text(payload, "mp4_path")
        mp4_path = _safe_resolve(self.project_root, mp4_value, "mp4_path")
        if mp4_path.suffix.lower() != ".mp4" or not mp4_path.is_file() or mp4_path.stat().st_size <= 0:
            raise ManifestValidationError("mp4_path phải trỏ tới tệp MP4 có dữ liệu")
        expected_name = f"{video_id}.mp4"
        if mp4_path.name != expected_name:
            raise ManifestValidationError(f"MP4 phải được đặt tên {expected_name}")

        creator = payload.get("creator")
        if not isinstance(creator, Mapping):
            raise ManifestValidationError("creator là bắt buộc")
        handle = _require_text(creator, "handle", "creator").lstrip("@")
        if not re.fullmatch(r"[A-Za-z0-9._]{2,24}", handle):
            raise ManifestValidationError("creator.handle không hợp lệ")
        if match.group(1).lower() != handle.lower():
            raise ManifestValidationError("creator.handle không khớp canonical_url")
        if creator.get("classification") != "AFFILIATE_KOC":
            raise ManifestValidationError("creator.classification phải là AFFILIATE_KOC")
        classification_reason = _require_text(creator, "classification_reason", "creator")
        profile_url = _require_text(creator, "profile_url", "creator")
        if profile_url.rstrip("/").lower() != f"https://www.tiktok.com/@{handle}".lower():
            raise ManifestValidationError("creator.profile_url không khớp handle")
        creator_evidence = self._validate_evidence_paths(
            creator.get("evidence_paths"), "creator.evidence_paths"
        )

        commerce = payload.get("commerce_snapshot")
        if not isinstance(commerce, Mapping):
            raise ManifestValidationError("commerce_snapshot là bắt buộc")
        source = _require_text(commerce, "source", "commerce_snapshot")
        if source not in COMMERCE_SOURCES:
            raise ManifestValidationError("commerce_snapshot.source không được chấp nhận")
        captured_at = _validate_timestamp(_require_text(commerce, "captured_at", "commerce_snapshot"))
        window_days = _require_nonnegative_int(commerce, "window_days", "commerce_snapshot")
        if window_days <= 0:
            raise ManifestValidationError("commerce_snapshot.window_days phải lớn hơn 0")
        play_count = _require_nonnegative_int(commerce, "play_count", "commerce_snapshot")
        like_count = _require_nonnegative_int(commerce, "like_count", "commerce_snapshot")
        gmv_vnd = _require_positive_number(commerce, "gmv_vnd", "commerce_snapshot")
        orders = _require_nonnegative_int(commerce, "orders", "commerce_snapshot")
        if orders <= 0:
            raise ManifestValidationError("commerce_snapshot.orders phải lớn hơn 0")
        if commerce.get("has_yellow_cart") is not True:
            raise ManifestValidationError("commerce_snapshot.has_yellow_cart phải được quan sát là true")
        product_name = _require_text(commerce, "product_name", "commerce_snapshot")
        commerce_evidence = self._validate_evidence_paths(
            commerce.get("evidence_paths"), "commerce_snapshot.evidence_paths"
        )

        cta = payload.get("cta")
        if not isinstance(cta, Mapping):
            raise ManifestValidationError("cta là bắt buộc")
        cta_observation = cta.get("observation")
        if cta_observation not in {"observed", "not_observed"}:
            raise ManifestValidationError("cta.observation phải là observed hoặc not_observed")
        cta_timestamp = cta.get("timestamp_sec")
        if cta_observation == "observed":
            if isinstance(cta_timestamp, bool) or not isinstance(cta_timestamp, (int, float)):
                raise ManifestValidationError("cta.timestamp_sec là bắt buộc khi CTA được quan sát")
            if cta_timestamp < 0:
                raise ManifestValidationError("cta.timestamp_sec không thể âm")
        elif cta_timestamp is not None:
            raise ManifestValidationError("CTA not_observed không được có timestamp được khẳng định")

        return {
            "schema_version": SCHEMA_VERSION,
            "provenance_type": "OBSERVED",
            "video_id": video_id,
            "canonical_url": canonical_url,
            "caption_original": caption,
            "niche": niche,
            "mp4_path": str(mp4_path.relative_to(self.project_root)),
            "mp4_sha256": sha256_file(mp4_path),
            "creator": {
                "handle": handle,
                "profile_url": profile_url,
                "classification": "AFFILIATE_KOC",
                "classification_reason": classification_reason,
                "evidence_paths": creator_evidence,
            },
            "commerce_snapshot": {
                "source": source,
                "captured_at": captured_at,
                "window_days": window_days,
                "play_count": play_count,
                "like_count": like_count,
                "gmv_vnd": gmv_vnd,
                "orders": orders,
                "has_yellow_cart": True,
                "product_name": product_name,
                "evidence_paths": commerce_evidence,
            },
            "cta": {"observation": cta_observation, "timestamp_sec": cta_timestamp},
        }

    def load(self, manifest_path: Path | str) -> dict[str, Any]:
        path = _safe_resolve(self.project_root, str(manifest_path), "manifest_path")
        if not path.is_file():
            raise ManifestValidationError(f"Không tìm thấy manifest: {manifest_path}")
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ManifestValidationError(f"Manifest JSON không hợp lệ: {exc}") from exc
        return self.validate(payload)


def build_keyframe_schedule(duration: float, cta_timestamp: Optional[float] = None) -> dict[str, float]:
    if not isinstance(duration, (int, float)) or duration < 3.0:
        raise ManifestValidationError("Video phải dài ít nhất 3 giây")
    if cta_timestamp is None:
        cta_timestamp = max(3.0, float(duration) - 1.0)
    if not 0 <= float(cta_timestamp) < float(duration):
        raise ManifestValidationError("CTA timestamp phải nằm trong thời lượng video")
    return {
        "hook_0.5s": 0.5,
        "text_1.5s": 1.5,
        "hook_climax_3.0s": 3.0,
        "problem_25pct": round(float(duration) * 0.25, 3),
        "solution_55pct": round(float(duration) * 0.55, 3),
        "cta": round(float(cta_timestamp), 3),
    }


def probe_video(video_path: Path | str) -> dict[str, Any]:
    """Return empirical FFprobe metadata or fail without a duration fallback."""
    path = Path(video_path)
    if not path.is_file() or path.stat().st_size <= 0:
        raise ManifestValidationError(f"Không tìm thấy media: {path}")
    command = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration,size:stream=index,codec_type,codec_name,width,height,sample_rate,channels",
        "-of",
        "json",
        str(path),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ManifestValidationError(f"Không chạy được FFprobe: {exc}") from exc
    if result.returncode != 0:
        detail = result.stderr.strip() or "không đọc được media"
        raise ManifestValidationError(f"FFprobe thất bại: {detail}")
    try:
        payload = json.loads(result.stdout)
        duration = float(payload["format"]["duration"])
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise ManifestValidationError("FFprobe không trả về thời lượng hợp lệ") from exc
    if duration < 3.0:
        raise ManifestValidationError("Video phải dài ít nhất 3 giây")
    video_stream = next(
        (stream for stream in payload.get("streams", []) if stream.get("codec_type") == "video"),
        None,
    )
    if not video_stream or not video_stream.get("width") or not video_stream.get("height"):
        raise ManifestValidationError("FFprobe không tìm thấy video stream hợp lệ")
    audio_stream = next(
        (stream for stream in payload.get("streams", []) if stream.get("codec_type") == "audio"),
        None,
    )
    return {
        "duration_seconds": duration,
        "size_bytes": int(payload["format"].get("size", path.stat().st_size)),
        "video_codec": video_stream.get("codec_name"),
        "width": int(video_stream["width"]),
        "height": int(video_stream["height"]),
        "has_audio": audio_stream is not None,
        "audio_codec": audio_stream.get("codec_name") if audio_stream else None,
        "audio_sample_rate": int(audio_stream["sample_rate"])
        if audio_stream and audio_stream.get("sample_rate")
        else None,
        "audio_channels": int(audio_stream["channels"])
        if audio_stream and audio_stream.get("channels")
        else None,
    }


def normalize_whisper_transcript(
    raw: Mapping[str, Any],
    duration_seconds: float,
    model_name: str,
) -> dict[str, Any]:
    """Normalize timestamped Whisper output without caption/template fallback."""
    if not isinstance(raw, Mapping):
        raise ManifestValidationError("Whisper output phải là object")
    if not isinstance(duration_seconds, (int, float)) or duration_seconds <= 0:
        raise ManifestValidationError("duration_seconds không hợp lệ cho transcript")
    if not isinstance(model_name, str) or not model_name.strip():
        raise ManifestValidationError("model_name là bắt buộc")
    raw_segments = raw.get("segments")
    if not isinstance(raw_segments, list) or not raw_segments:
        raise ManifestValidationError("Whisper output phải có segments timestamped; không dùng caption thay thế")

    segments: list[dict[str, Any]] = []
    speech_seconds = 0.0
    uncertain = 0
    for index, segment in enumerate(raw_segments):
        if not isinstance(segment, Mapping):
            raise ManifestValidationError(f"Whisper segment {index} không hợp lệ")
        text = segment.get("text")
        start = segment.get("start")
        end = segment.get("end")
        if not isinstance(text, str) or not text.strip():
            continue
        if (
            isinstance(start, bool)
            or isinstance(end, bool)
            or not isinstance(start, (int, float))
            or not isinstance(end, (int, float))
            or start < 0
            or end <= start
        ):
            continue
        end = min(float(end), float(duration_seconds))
        avg_logprob = segment.get("avg_logprob")
        explicit_confidence = segment.get("confidence")
        if isinstance(explicit_confidence, (int, float)) and not isinstance(explicit_confidence, bool):
            confidence = max(0.0, min(1.0, float(explicit_confidence)))
        elif isinstance(avg_logprob, (int, float)) and not isinstance(avg_logprob, bool):
            confidence = max(0.0, min(1.0, math.exp(float(avg_logprob))))
        else:
            confidence = None
        no_speech_prob = segment.get("no_speech_prob")
        is_uncertain = (
            confidence is None
            or confidence < 0.5
            or (isinstance(no_speech_prob, (int, float)) and no_speech_prob > 0.6)
        )
        uncertain += int(is_uncertain)
        speech_seconds += float(end) - float(start)
        segments.append(
            {
                "start": round(float(start), 3),
                "end": round(float(end), 3),
                "text": text.strip(),
                "confidence": round(confidence, 4) if confidence is not None else None,
                "uncertain": is_uncertain,
            }
        )

    full_text_raw = raw.get("text")
    if isinstance(full_text_raw, str) and full_text_raw.strip():
        full_text = full_text_raw.strip()
    else:
        full_text = " ".join(segment["text"] for segment in segments)
    word_count = len(re.findall(r"\S+", full_text))
    if word_count <= 0:
        raise ManifestValidationError("Whisper transcript không có từ nào")
    return {
        "model_name": model_name.strip(),
        "language": "vi",
        "full_text": full_text,
        "segments": segments,
        "word_count": word_count,
        "speech_wpm": round(word_count / (speech_seconds / 60.0), 2) if speech_seconds > 0 else None,
        "delivery_wpm": round(word_count / (float(duration_seconds) / 60.0), 2),
        "uncertain_segments": uncertain,
    }


class MLXWhisperTranscriber:
    """Lazy local MLX Whisper adapter; absence is a hard capability error."""

    def __init__(self, model_name: str = "mlx-community/whisper-large-v3-turbo"):
        self.model_name = model_name

    def transcribe(self, audio_path: Path | str, duration_seconds: Optional[float] = None) -> dict[str, Any]:
        try:
            import mlx_whisper  # type: ignore[import-not-found]
        except ImportError as exc:
            raise ManifestValidationError(
                "mlx-whisper chưa được cài; dừng ở MEDIA_READY, không sinh transcript thay thế"
            ) from exc
        path = Path(audio_path)
        if not path.is_file() or path.stat().st_size <= 0:
            raise ManifestValidationError("Không tìm thấy WAV cho MLX Whisper")
        try:
            raw = mlx_whisper.transcribe(
                str(path),
                path_or_hf_repo=self.model_name,
                language="vi",
                word_timestamps=True,
            )
        except Exception as exc:
            raise ManifestValidationError(
                "Không tải/chạy được model MLX Whisper; giữ MEDIA_READY và không sinh transcript thay thế: "
                f"{exc}"
            ) from exc
        if duration_seconds is None:
            duration_seconds = max(
                (float(segment.get("end", 0.0)) for segment in raw.get("segments", [])),
                default=0.0,
            )
        return normalize_whisper_transcript(raw, float(duration_seconds), self.model_name)


def validate_analysis_payload(
    payload: Mapping[str, Any],
    video_id: str,
    duration_seconds: float,
) -> dict[str, Any]:
    """Validate evidence-bound human/multimodal observations; never infer defaults."""
    if not isinstance(payload, Mapping):
        raise ManifestValidationError("analysis phải là JSON object")
    if payload.get("schema_version") != "verified-video-analysis@1":
        raise ManifestValidationError("analysis.schema_version phải là verified-video-analysis@1")
    if payload.get("provenance_type") != "OBSERVED_ANALYSIS":
        raise ManifestValidationError("analysis.provenance_type phải là OBSERVED_ANALYSIS")
    if payload.get("video_id") != video_id:
        raise ManifestValidationError("analysis.video_id không khớp video")
    hook_archetype = _require_text(payload, "hook_archetype", "analysis")

    raw_scenes = payload.get("cro_scenes")
    if not isinstance(raw_scenes, list) or len(raw_scenes) != 6:
        raise ManifestValidationError("analysis.cro_scenes phải có đúng 6 cảnh")
    scenes: list[dict[str, Any]] = []
    seen_roles: set[str] = set()
    for index, scene in enumerate(raw_scenes):
        if not isinstance(scene, Mapping):
            raise ManifestValidationError(f"cro_scenes[{index}] không hợp lệ")
        role = _require_text(scene, "role", f"cro_scenes[{index}]")
        if role not in REQUIRED_KEYFRAME_ROLES or role in seen_roles:
            raise ManifestValidationError(f"cro_scenes[{index}].role thiếu hoặc trùng: {role}")
        seen_roles.add(role)
        start = scene.get("start_sec")
        end = scene.get("end_sec")
        if (
            isinstance(start, bool)
            or isinstance(end, bool)
            or not isinstance(start, (int, float))
            or not isinstance(end, (int, float))
            or start < 0
            or end <= start
            or end > duration_seconds + 0.1
        ):
            raise ManifestValidationError(f"cro_scenes[{index}] có timestamp ngoài video")
        observation = _require_text(scene, "observation", f"cro_scenes[{index}]")
        evidence = scene.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            raise ManifestValidationError(f"cro_scenes[{index}].evidence là bắt buộc")
        for reference in evidence:
            if not isinstance(reference, str) or not (
                reference.startswith("keyframe:") or reference.startswith("transcript:")
            ):
                raise ManifestValidationError(f"cro_scenes[{index}].evidence không hợp lệ")
        scenes.append(
            {
                "role": role,
                "start_sec": round(float(start), 3),
                "end_sec": round(float(end), 3),
                "observation": observation,
                "evidence": list(evidence),
            }
        )
    if seen_roles != REQUIRED_KEYFRAME_ROLES:
        raise ManifestValidationError("analysis.cro_scenes thiếu vai trò bắt buộc")

    raw_sfx = payload.get("sfx_events")
    if not isinstance(raw_sfx, list):
        raise ManifestValidationError("analysis.sfx_events phải là array, có thể rỗng")
    sfx_events: list[dict[str, Any]] = []
    for index, event in enumerate(raw_sfx):
        if not isinstance(event, Mapping):
            raise ManifestValidationError(f"sfx_events[{index}] không hợp lệ")
        label = _require_text(event, "label", f"sfx_events[{index}]")
        start = event.get("start_sec")
        end = event.get("end_sec")
        confidence = event.get("confidence")
        if (
            isinstance(start, bool)
            or isinstance(end, bool)
            or not isinstance(start, (int, float))
            or not isinstance(end, (int, float))
            or start < 0
            or end <= start
            or end > duration_seconds + 0.1
        ):
            raise ManifestValidationError(f"sfx_events[{index}] có timestamp không hợp lệ")
        if (
            isinstance(confidence, bool)
            or not isinstance(confidence, (int, float))
            or not 0 <= confidence <= 1
        ):
            raise ManifestValidationError(f"sfx_events[{index}].confidence phải trong [0,1]")
        basis = _require_text(event, "basis", f"sfx_events[{index}]")
        if basis != "waveform_and_listening_estimate":
            raise ManifestValidationError(f"sfx_events[{index}].basis phải ghi rõ là ước tính")
        sfx_events.append(
            {
                "label": label,
                "start_sec": round(float(start), 3),
                "end_sec": round(float(end), 3),
                "confidence": round(float(confidence), 3),
                "basis": basis,
            }
        )

    lighting = payload.get("lighting_estimate")
    if not isinstance(lighting, Mapping) or lighting.get("estimate_label") != "VISUAL_ESTIMATE":
        raise ManifestValidationError("lighting_estimate phải gắn nhãn VISUAL_ESTIMATE")
    key_kelvin = _require_positive_number(lighting, "key_light_kelvin", "lighting_estimate")
    fill_kelvin = _require_positive_number(lighting, "fill_light_kelvin", "lighting_estimate")
    if not 1000 <= key_kelvin <= 20000 or not 1000 <= fill_kelvin <= 20000:
        raise ManifestValidationError("Kelvin ước tính nằm ngoài phạm vi hợp lý")
    rim_rgb = _require_text(lighting, "rim_rgb", "lighting_estimate").upper()
    if not re.fullmatch(r"#[0-9A-F]{6}", rim_rgb):
        raise ManifestValidationError("lighting_estimate.rim_rgb phải là mã #RRGGBB")
    lighting_confidence = lighting.get("confidence")
    if (
        isinstance(lighting_confidence, bool)
        or not isinstance(lighting_confidence, (int, float))
        or not 0 <= lighting_confidence <= 1
    ):
        raise ManifestValidationError("lighting_estimate.confidence phải trong [0,1]")
    evidence_keyframes = lighting.get("evidence_keyframes")
    if not isinstance(evidence_keyframes, list) or not evidence_keyframes:
        raise ManifestValidationError("lighting_estimate.evidence_keyframes là bắt buộc")
    if any(role not in REQUIRED_KEYFRAME_ROLES for role in evidence_keyframes):
        raise ManifestValidationError("lighting_estimate.evidence_keyframes có role không hợp lệ")

    mermaid = _require_text(payload, "mermaid_diagram", "analysis")
    if "```" in mermaid or not re.match(r"^(graph|flowchart)\s", mermaid):
        raise ManifestValidationError("analysis.mermaid_diagram phải là Mermaid graph không có code fence")
    unsafe_mermaid = mermaid.lower()
    if any(
        token in unsafe_mermaid
        for token in ("click ", "javascript:", "%%{", "<script", "<iframe", "<img", "onerror=", "href=")
    ):
        raise ManifestValidationError("Mermaid chứa directive/link/HTML không an toàn")
    notes = _require_text(payload, "analyst_notes", "analysis")
    return {
        "schema_version": "verified-video-analysis@1",
        "provenance_type": "OBSERVED_ANALYSIS",
        "video_id": video_id,
        "hook_archetype": hook_archetype,
        "cro_scenes": scenes,
        "sfx_events": sfx_events,
        "lighting_estimate": {
            "estimate_label": "VISUAL_ESTIMATE",
            "key_light_kelvin": round(key_kelvin),
            "fill_light_kelvin": round(fill_kelvin),
            "rim_rgb": rim_rgb,
            "confidence": round(float(lighting_confidence), 3),
            "evidence_keyframes": list(evidence_keyframes),
        },
        "mermaid_diagram": mermaid,
        "analyst_notes": notes,
    }


def _run_applescript_readonly(script: str) -> str:
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ManifestValidationError(f"Không kết nối được Chrome: {exc}") from exc
    if result.returncode != 0:
        detail = result.stderr.strip() or "Chrome/AppleScript không khả dụng"
        raise ManifestValidationError(detail)
    return result.stdout.strip()


def collect_active_chrome_snapshot(runner: Optional[Any] = None, profile_name: str = None) -> dict[str, Any]:
    """Legacy read-only adapter retained for compatibility; CLI uses Browser MCP queues."""
    ctx = get_profile_context(profile_name=profile_name)
    wc = _get_window_clause(ctx.window_id)
    script = f'''\
    tell application "Google Chrome"
        if (count of windows) = 0 then error "NO_CHROME_WINDOW"
        set activeTab to active tab of {wc}
        set jsCode to "(() => {{
          const text = (document.body && document.body.innerText || '').toLowerCase();
          const url = window.location.href;
          const desc = document.querySelector('[data-e2e=\\"browse-video-desc\\"], [data-e2e=\\"user-post-item-desc\\"]');
          const play = document.querySelector('[data-e2e=\\"video-views\\"], strong[data-e2e=\\"video-views\\"]');
          const like = document.querySelector('[data-e2e=\\"like-count\\"], [data-e2e=\\"browse-like-count\\"]');
          return JSON.stringify({{
            url,
            caption: desc ? desc.innerText.trim() : '',
            play_count_text: play ? play.innerText.trim() : '',
            like_count_text: like ? like.innerText.trim() : '',
            challenge: /captcha|verify to continue|security check|xác minh/.test(text),
            login_required: /log in|sign in|đăng nhập/.test(text) && !url.includes('/@')
          }});
        }})()"
        return execute activeTab javascript jsCode
    end tell
    '''
    execute = runner or _run_applescript_readonly
    try:
        raw = execute(script)
    except Exception as exc:
        return {
            "status": "BLOCKED_AUTH",
            "error": str(exc),
            "action_required": "Mở Chrome, đăng nhập bình thường và mở tab TikTok cần kiểm chứng.",
        }
    try:
        observed_raw = json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return {
            "status": "BLOCKED_EVIDENCE",
            "error": "Chrome không trả về snapshot JSON hợp lệ",
        }
    if observed_raw.get("challenge"):
        return {
            "status": "BLOCKED_WAF",
            "error": "TikTok đang hiển thị CAPTCHA/security challenge",
            "action_required": "Hoàn tất challenge thủ công trong Chrome rồi chạy lại; không bypass.",
        }
    if observed_raw.get("login_required"):
        return {
            "status": "BLOCKED_AUTH",
            "error": "Phiên TikTok yêu cầu đăng nhập",
            "action_required": "Đăng nhập thủ công trong Chrome rồi chạy lại.",
        }
    url = observed_raw.get("url")
    if not isinstance(url, str):
        return {"status": "BLOCKED_EVIDENCE", "error": "Tab Chrome không có URL hợp lệ"}
    parsed = urlparse(url)
    match = TIKTOK_VIDEO_PATH_RE.fullmatch(parsed.path)
    if (
        parsed.scheme != "https"
        or parsed.netloc.lower() not in {"www.tiktok.com", "tiktok.com"}
        or not match
    ):
        return {
            "status": "BLOCKED_EVIDENCE",
            "error": "Tab đang mở không phải URL video TikTok có ID 19 chữ số",
            "observed": {key: value for key, value in observed_raw.items() if key != "url"},
        }
    observed = {
        "video_id": match.group(2),
        "creator_handle": match.group(1),
        "canonical_url": f"https://www.tiktok.com/@{match.group(1)}/video/{match.group(2)}",
        "caption_original": observed_raw.get("caption") or None,
        "play_count_text": observed_raw.get("play_count_text") or None,
        "like_count_text": observed_raw.get("like_count_text") or None,
    }
    missing = [
        key
        for key, value in (
            ("caption_original", observed["caption_original"]),
            ("play_count", observed["play_count_text"]),
            ("like_count", observed["like_count_text"]),
        )
        if not value
    ]
    missing.extend(
        [
            "creator.classification_evidence",
            "commerce_snapshot.gmv_vnd",
            "commerce_snapshot.orders",
            "commerce_snapshot.yellow_cart_evidence",
            "mp4_path",
        ]
    )
    return {
        "status": "PARTIAL_EVIDENCE",
        "observed": observed,
        "missing": missing,
        "message": "Snapshot công khai đã quan sát; chưa đủ điều kiện tạo manifest verified.",
    }


class VerifiedRepository:
    """SQLite persistence isolated from all legacy synthetic databases."""

    def __init__(self, db_path: Path | str):
        self.db_path = Path(db_path).resolve()
        self.project_root = self.db_path.parent.parent

    def connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path, factory=_ClosingSQLiteConnection)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def initialize(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS creators (
                    handle TEXT PRIMARY KEY,
                    profile_url TEXT NOT NULL,
                    classification TEXT NOT NULL CHECK(classification='AFFILIATE_KOC'),
                    classification_reason TEXT NOT NULL,
                    niche TEXT NOT NULL,
                    provenance_type TEXT NOT NULL CHECK(provenance_type='OBSERVED')
                );
                CREATE TABLE IF NOT EXISTS videos (
                    video_id TEXT PRIMARY KEY CHECK(length(video_id)=19 AND video_id NOT GLOB '*[^0-9]*'),
                    canonical_url TEXT NOT NULL UNIQUE,
                    creator_handle TEXT NOT NULL REFERENCES creators(handle),
                    caption_original TEXT NOT NULL,
                    niche TEXT NOT NULL,
                    mp4_path TEXT NOT NULL,
                    mp4_sha256 TEXT NOT NULL CHECK(length(mp4_sha256)=64),
                    status TEXT NOT NULL CHECK(status IN ('DISCOVERED','MEDIA_READY','COMMERCE_VERIFIED','ANALYZED','PUBLISHED','BLOCKED','REJECTED')),
                    cta_observation TEXT NOT NULL CHECK(cta_observation IN ('observed','not_observed')),
                    cta_timestamp_sec REAL,
                    blocked_reason TEXT,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS commerce_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    video_id TEXT NOT NULL REFERENCES videos(video_id) ON DELETE CASCADE,
                    source TEXT NOT NULL,
                    captured_at TEXT NOT NULL,
                    window_days INTEGER NOT NULL CHECK(window_days>0),
                    play_count INTEGER NOT NULL CHECK(play_count>=0),
                    like_count INTEGER NOT NULL CHECK(like_count>=0),
                    gmv_vnd REAL NOT NULL CHECK(gmv_vnd>0),
                    orders INTEGER NOT NULL CHECK(orders>0),
                    has_yellow_cart INTEGER NOT NULL CHECK(has_yellow_cart=1),
                    product_name TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS evidence (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    video_id TEXT NOT NULL REFERENCES videos(video_id) ON DELETE CASCADE,
                    evidence_type TEXT NOT NULL,
                    local_path TEXT NOT NULL,
                    sha256 TEXT NOT NULL CHECK(length(sha256)=64),
                    UNIQUE(video_id, evidence_type, local_path)
                );
                CREATE TABLE IF NOT EXISTS media_artifacts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    video_id TEXT NOT NULL REFERENCES videos(video_id) ON DELETE CASCADE,
                    artifact_type TEXT NOT NULL,
                    role TEXT,
                    local_path TEXT NOT NULL,
                    sha256 TEXT NOT NULL CHECK(length(sha256)=64),
                    timestamp_sec REAL,
                    metadata_json TEXT NOT NULL DEFAULT '{}',
                    UNIQUE(video_id, artifact_type, role)
                );
                CREATE TABLE IF NOT EXISTS transcripts (
                    video_id TEXT PRIMARY KEY REFERENCES videos(video_id) ON DELETE CASCADE,
                    model_name TEXT NOT NULL,
                    language TEXT NOT NULL CHECK(language='vi'),
                    full_text TEXT NOT NULL,
                    segments_json TEXT NOT NULL,
                    word_count INTEGER NOT NULL CHECK(word_count>=0),
                    speech_wpm REAL,
                    delivery_wpm REAL,
                    uncertain_segments INTEGER NOT NULL DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS analyses (
                    video_id TEXT PRIMARY KEY REFERENCES videos(video_id) ON DELETE CASCADE,
                    hook_archetype TEXT NOT NULL,
                    cro_scenes_json TEXT NOT NULL,
                    sfx_events_json TEXT NOT NULL,
                    lighting_estimate_json TEXT NOT NULL,
                    mermaid_diagram TEXT NOT NULL,
                    analyst_notes TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_verified_videos_status ON videos(status);
                CREATE INDEX IF NOT EXISTS idx_verified_videos_niche ON videos(niche);
                """
            )

    def save_discovered(self, manifest: Mapping[str, Any]) -> None:
        creator = manifest["creator"]
        commerce = manifest["commerce_snapshot"]
        video_id = manifest["video_id"]
        with self.connect() as conn:
            conn.execute(
                """INSERT INTO creators(handle, profile_url, classification, classification_reason, niche, provenance_type)
                   VALUES(?,?,?,?,?,'OBSERVED')
                   ON CONFLICT(handle) DO UPDATE SET
                     profile_url=excluded.profile_url,
                     classification=excluded.classification,
                     classification_reason=excluded.classification_reason""",
                (
                    creator["handle"],
                    creator["profile_url"],
                    creator["classification"],
                    creator["classification_reason"],
                    manifest["niche"],
                ),
            )
            conn.execute(
                """INSERT INTO videos(video_id, canonical_url, creator_handle, caption_original, niche,
                                      mp4_path, mp4_sha256, status, cta_observation, cta_timestamp_sec)
                   VALUES(?,?,?,?,?,?,?,'DISCOVERED',?,?)
                   ON CONFLICT(video_id) DO UPDATE SET
                     canonical_url=excluded.canonical_url,
                     caption_original=excluded.caption_original,
                     mp4_path=excluded.mp4_path,
                     mp4_sha256=excluded.mp4_sha256,
                     cta_observation=excluded.cta_observation,
                     cta_timestamp_sec=excluded.cta_timestamp_sec,
                     updated_at=CURRENT_TIMESTAMP""",
                (
                    video_id,
                    manifest["canonical_url"],
                    creator["handle"],
                    manifest["caption_original"],
                    manifest["niche"],
                    manifest["mp4_path"],
                    manifest["mp4_sha256"],
                    manifest["cta"]["observation"],
                    manifest["cta"]["timestamp_sec"],
                ),
            )
            conn.execute("DELETE FROM commerce_snapshots WHERE video_id=?", (video_id,))
            conn.execute(
                """INSERT INTO commerce_snapshots(video_id, source, captured_at, window_days,
                                                  play_count, like_count, gmv_vnd, orders,
                                                  has_yellow_cart, product_name)
                   VALUES(?,?,?,?,?,?,?,?,1,?)""",
                (
                    video_id,
                    commerce["source"],
                    commerce["captured_at"],
                    commerce["window_days"],
                    commerce["play_count"],
                    commerce["like_count"],
                    commerce["gmv_vnd"],
                    commerce["orders"],
                    commerce["product_name"],
                ),
            )
            conn.execute("DELETE FROM evidence WHERE video_id=?", (video_id,))
            for evidence_type, paths in (
                ("CREATOR_CLASSIFICATION", creator["evidence_paths"]),
                ("COMMERCE_SNAPSHOT", commerce["evidence_paths"]),
            ):
                for value in paths:
                    path = self.db_path.parent.parent / value
                    conn.execute(
                        "INSERT INTO evidence(video_id,evidence_type,local_path,sha256) VALUES(?,?,?,?)",
                        (video_id, evidence_type, value, sha256_file(path)),
                    )

    def get_video(self, video_id: str) -> Optional[dict[str, Any]]:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM videos WHERE video_id=?", (video_id,)).fetchone()
        return dict(row) if row else None

    def register_artifact(
        self,
        video_id: str,
        artifact_type: str,
        local_path: str,
        sha256: str,
        role: Optional[str] = None,
        timestamp_sec: Optional[float] = None,
        metadata: Optional[Mapping[str, Any]] = None,
    ) -> None:
        with self.connect() as conn:
            conn.execute(
                """INSERT INTO media_artifacts(video_id, artifact_type, role, local_path,
                                                sha256, timestamp_sec, metadata_json)
                   VALUES(?,?,?,?,?,?,?)
                   ON CONFLICT(video_id, artifact_type, role) DO UPDATE SET
                     local_path=excluded.local_path,
                     sha256=excluded.sha256,
                     timestamp_sec=excluded.timestamp_sec,
                     metadata_json=excluded.metadata_json""",
                (
                    video_id,
                    artifact_type,
                    role,
                    local_path,
                    sha256,
                    timestamp_sec,
                    json.dumps(dict(metadata or {}), ensure_ascii=False, sort_keys=True),
                ),
            )

    def save_transcript(self, video_id: str, transcript: Mapping[str, Any]) -> None:
        record = self.get_video(video_id)
        if not record or record["status"] != "MEDIA_READY":
            status = record["status"] if record else "MISSING"
            raise PublicationGateError(f"Transcript chỉ được lưu ở MEDIA_READY; hiện tại {status}")
        required = {
            "model_name",
            "language",
            "full_text",
            "segments",
            "word_count",
            "speech_wpm",
            "delivery_wpm",
            "uncertain_segments",
        }
        if not required.issubset(transcript):
            raise ManifestValidationError("Transcript thiếu trường chuẩn hóa bắt buộc")
        with self.connect() as conn:
            conn.execute(
                """INSERT INTO transcripts(video_id, model_name, language, full_text, segments_json,
                                           word_count, speech_wpm, delivery_wpm, uncertain_segments)
                   VALUES(?,?,?,?,?,?,?,?,?)
                   ON CONFLICT(video_id) DO UPDATE SET
                     model_name=excluded.model_name,
                     language=excluded.language,
                     full_text=excluded.full_text,
                     segments_json=excluded.segments_json,
                     word_count=excluded.word_count,
                     speech_wpm=excluded.speech_wpm,
                     delivery_wpm=excluded.delivery_wpm,
                     uncertain_segments=excluded.uncertain_segments""",
                (
                    video_id,
                    transcript["model_name"],
                    transcript["language"],
                    transcript["full_text"],
                    json.dumps(transcript["segments"], ensure_ascii=False),
                    transcript["word_count"],
                    transcript["speech_wpm"],
                    transcript["delivery_wpm"],
                    transcript["uncertain_segments"],
                ),
            )

    def flag_transcript_segments(
        self, video_id: str, flags: Mapping[int, str], basis: str = "MANUAL_SEMANTIC_REVIEW"
    ) -> None:
        """Mark model text as uncertain without replacing any recognized words."""
        if not flags:
            raise PublicationGateError("Phải có ít nhất một segment cần đánh dấu uncertain")
        if basis not in {"MANUAL_SEMANTIC_REVIEW", "MANUAL_AUDIO_REVIEW"}:
            raise PublicationGateError("basis đánh dấu transcript không hợp lệ")
        with self.connect() as conn:
            row = conn.execute(
                "SELECT segments_json FROM transcripts WHERE video_id=?", (video_id,)
            ).fetchone()
            if row is None:
                raise PublicationGateError(f"Video {video_id} chưa có transcript")
            segments = json.loads(row["segments_json"])
            for index, reason in flags.items():
                if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < len(segments):
                    raise PublicationGateError(f"Transcript segment index không hợp lệ: {index}")
                if not isinstance(reason, str) or not reason.strip():
                    raise PublicationGateError(f"Transcript segment {index} thiếu lý do uncertain")
                segments[index]["uncertain"] = True
                segments[index]["review_note"] = reason.strip()
                segments[index]["uncertainty_basis"] = basis
            uncertain_count = sum(bool(segment.get("uncertain")) for segment in segments)
            conn.execute(
                "UPDATE transcripts SET segments_json=?, uncertain_segments=? WHERE video_id=?",
                (json.dumps(segments, ensure_ascii=False), uncertain_count, video_id),
            )

    def save_analysis(self, video_id: str, analysis: Mapping[str, Any]) -> None:
        record = self.get_video(video_id)
        if not record or record["status"] != "COMMERCE_VERIFIED":
            status = record["status"] if record else "MISSING"
            raise PublicationGateError(f"Analysis chỉ được lưu ở COMMERCE_VERIFIED; hiện tại {status}")
        if analysis.get("video_id") != video_id or analysis.get("provenance_type") != "OBSERVED_ANALYSIS":
            raise ManifestValidationError("Analysis chưa qua cổng OBSERVED_ANALYSIS")
        with self.connect() as conn:
            transcript_count = conn.execute(
                "SELECT COUNT(*) FROM transcripts WHERE video_id=?", (video_id,)
            ).fetchone()[0]
            if transcript_count != 1:
                raise PublicationGateError("Không thể lưu analysis khi thiếu transcript")
            conn.execute(
                """INSERT INTO analyses(video_id, hook_archetype, cro_scenes_json, sfx_events_json,
                                        lighting_estimate_json, mermaid_diagram, analyst_notes)
                   VALUES(?,?,?,?,?,?,?)
                   ON CONFLICT(video_id) DO UPDATE SET
                     hook_archetype=excluded.hook_archetype,
                     cro_scenes_json=excluded.cro_scenes_json,
                     sfx_events_json=excluded.sfx_events_json,
                     lighting_estimate_json=excluded.lighting_estimate_json,
                     mermaid_diagram=excluded.mermaid_diagram,
                     analyst_notes=excluded.analyst_notes""",
                (
                    video_id,
                    analysis["hook_archetype"],
                    json.dumps(analysis["cro_scenes"], ensure_ascii=False),
                    json.dumps(analysis["sfx_events"], ensure_ascii=False),
                    json.dumps(analysis["lighting_estimate"], ensure_ascii=False),
                    analysis["mermaid_diagram"],
                    analysis["analyst_notes"],
                ),
            )

    def transition(self, video_id: str, target_status: str, reason: Optional[str] = None) -> None:
        if target_status not in STATUSES:
            raise PublicationGateError(f"Trạng thái không hợp lệ: {target_status}")
        record = self.get_video(video_id)
        if not record:
            raise PublicationGateError(f"Không tìm thấy video {video_id}")
        current = record["status"]
        allowed = {
            "DISCOVERED": {"MEDIA_READY", "BLOCKED", "REJECTED"},
            "MEDIA_READY": {"COMMERCE_VERIFIED", "BLOCKED", "REJECTED"},
            "COMMERCE_VERIFIED": {"ANALYZED", "BLOCKED", "REJECTED"},
            "ANALYZED": {"PUBLISHED", "BLOCKED", "REJECTED"},
            "BLOCKED": {"DISCOVERED", "REJECTED"},
            "REJECTED": set(),
            "PUBLISHED": set(),
        }
        if target_status not in allowed[current]:
            raise PublicationGateError(f"Không thể chuyển trạng thái {current} → {target_status}")
        if target_status == "PUBLISHED":
            missing = self.publication_issues(video_id)
            if missing:
                raise PublicationGateError("Thiếu artifact/bằng chứng xuất bản: " + "; ".join(missing))
        with self.connect() as conn:
            conn.execute(
                "UPDATE videos SET status=?, blocked_reason=?, updated_at=CURRENT_TIMESTAMP WHERE video_id=?",
                (target_status, reason, video_id),
            )

    def publication_issues(self, video_id: str) -> list[str]:
        issues: list[str] = []
        with self.connect() as conn:
            roles = {
                row["role"]
                for row in conn.execute(
                    "SELECT role FROM media_artifacts WHERE video_id=? AND artifact_type='KEYFRAME'",
                    (video_id,),
                )
            }
            missing_roles = sorted(REQUIRED_KEYFRAME_ROLES - roles)
            if missing_roles:
                issues.append("keyframes=" + ",".join(missing_roles))
            for artifact_type in ("AUDIO_WAV", "CONTACT_SHEET"):
                count = conn.execute(
                    "SELECT COUNT(*) FROM media_artifacts WHERE video_id=? AND artifact_type=?",
                    (video_id, artifact_type),
                ).fetchone()[0]
                if count != 1:
                    issues.append(artifact_type.lower())
            if conn.execute("SELECT COUNT(*) FROM transcripts WHERE video_id=?", (video_id,)).fetchone()[0] != 1:
                issues.append("transcript")
            if conn.execute("SELECT COUNT(*) FROM analyses WHERE video_id=?", (video_id,)).fetchone()[0] != 1:
                issues.append("analysis")
            evidence_types = {
                row["evidence_type"]
                for row in conn.execute("SELECT evidence_type FROM evidence WHERE video_id=?", (video_id,))
            }
            for required in ("CREATOR_CLASSIFICATION", "COMMERCE_SNAPSHOT"):
                if required not in evidence_types:
                    issues.append(required.lower())
            checked_files = [
                (row["artifact_type"].lower(), row["local_path"], row["sha256"])
                for row in conn.execute(
                    "SELECT artifact_type,local_path,sha256 FROM media_artifacts WHERE video_id=?",
                    (video_id,),
                )
            ]
            video_media = conn.execute(
                "SELECT mp4_path,mp4_sha256 FROM videos WHERE video_id=?",
                (video_id,),
            ).fetchone()
            if video_media is None:
                issues.append("video_record")
            else:
                checked_files.append(("mp4", video_media["mp4_path"], video_media["mp4_sha256"]))
            checked_files.extend(
                (row["evidence_type"].lower(), row["local_path"], row["sha256"])
                for row in conn.execute(
                    "SELECT evidence_type,local_path,sha256 FROM evidence WHERE video_id=?",
                    (video_id,),
                )
            )
            for label, local_path, expected_hash in checked_files:
                try:
                    path = _safe_resolve(self.project_root, local_path, "artifact.local_path")
                except ManifestValidationError:
                    issues.append(f"unsafe_path:{label}")
                    continue
                if not path.is_file() or path.stat().st_size <= 0:
                    issues.append(f"missing_file:{label}")
                elif sha256_file(path) != expected_hash:
                    issues.append(f"hash_mismatch:{label}")
        return issues

    def audit(self) -> dict[str, Any]:
        with self.connect() as conn:
            status_counts = {
                row["status"]: row["count"]
                for row in conn.execute("SELECT status, COUNT(*) count FROM videos GROUP BY status")
            }
            records = [dict(row) for row in conn.execute("SELECT video_id,status,niche FROM videos")]
        issues = {r["video_id"]: self.publication_issues(r["video_id"]) for r in records}
        return {
            "total_videos": len(records),
            "status_counts": status_counts,
            "issues": {key: value for key, value in issues.items() if value},
        }


class VerifiedMediaProcessor:
    """Create only empirically derived media artifacts using FFmpeg."""

    def __init__(self, project_root: Path | str, repository: VerifiedRepository):
        self.project_root = Path(project_root).resolve()
        self.repository = repository

    @staticmethod
    def _run_ffmpeg(command: list[str], operation: str) -> None:
        try:
            result = subprocess.run(command, capture_output=True, timeout=120, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise ManifestValidationError(f"{operation} không chạy được: {exc}") from exc
        if result.returncode != 0:
            detail = result.stderr.decode("utf-8", errors="replace").strip()
            raise ManifestValidationError(f"{operation} thất bại: {detail[-1200:]}")

    def _extract_frame(self, video_path: Path, timestamp: float, output_path: Path) -> None:
        self._run_ffmpeg(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-ss",
                f"{timestamp:.3f}",
                "-i",
                str(video_path),
                "-frames:v",
                "1",
                "-q:v",
                "2",
                "-y",
                str(output_path),
            ],
            f"FFmpeg keyframe {timestamp:.3f}s",
        )
        if not output_path.is_file() or output_path.stat().st_size <= 0:
            raise ManifestValidationError(f"FFmpeg không tạo được keyframe: {output_path}")

    def _make_contact_sheet(
        self,
        frames: list[tuple[str, float, Path]],
        output_path: Path,
    ) -> None:
        command: list[str] = ["ffmpeg", "-hide_banner", "-loglevel", "error"]
        for _, _, frame_path in frames:
            command.extend(["-i", str(frame_path)])
        filters: list[str] = []
        for index, (_, _, _) in enumerate(frames):
            filters.append(
                f"[{index}:v]scale=360:640:force_original_aspect_ratio=decrease,"
                "pad=360:640:(ow-iw)/2:(oh-ih)/2:black,setsar=1[v"
                f"{index}]"
            )
        filters.extend(
            [
                "[v0][v1][v2]hstack=inputs=3[top]",
                "[v3][v4][v5]hstack=inputs=3[bottom]",
                "[top][bottom]vstack=inputs=2[out]",
            ]
        )
        ppm_path = output_path.with_suffix(".ppm")
        command.extend(
            [
                "-filter_complex",
                ";".join(filters),
                "-map",
                "[out]",
                "-frames:v",
                "1",
                "-c:v",
                "ppm",
                "-y",
                str(ppm_path),
            ]
        )
        self._run_ffmpeg(command, "FFmpeg contact sheet grid")
        try:
            self._stamp_ppm_labels(
                ppm_path,
                [f"{index + 1} {timestamp:.3f}" for index, (_, timestamp, _) in enumerate(frames)],
            )
            self._run_ffmpeg(
                [
                    "ffmpeg",
                    "-hide_banner",
                    "-loglevel",
                    "error",
                    "-i",
                    str(ppm_path),
                    "-frames:v",
                    "1",
                    "-q:v",
                    "2",
                    "-y",
                    str(output_path),
                ],
                "FFmpeg contact sheet JPEG",
            )
        finally:
            ppm_path.unlink(missing_ok=True)

    @staticmethod
    def _stamp_ppm_labels(ppm_path: Path, labels: list[str]) -> None:
        """Draw numeric scene/time labels without Pillow or FFmpeg drawtext."""
        glyphs = {
            "0": ("111", "101", "101", "101", "111"),
            "1": ("010", "110", "010", "010", "111"),
            "2": ("111", "001", "111", "100", "111"),
            "3": ("111", "001", "111", "001", "111"),
            "4": ("101", "101", "111", "001", "001"),
            "5": ("111", "100", "111", "001", "111"),
            "6": ("111", "100", "111", "101", "111"),
            "7": ("111", "001", "010", "010", "010"),
            "8": ("111", "101", "111", "101", "111"),
            "9": ("111", "101", "111", "001", "111"),
            ".": ("0", "0", "0", "0", "1"),
            " ": ("0", "0", "0", "0", "0"),
        }
        raw = ppm_path.read_bytes()
        parts = raw.split(b"\n", 3)
        if len(parts) != 4 or parts[0] != b"P6" or parts[2] != b"255":
            raise ManifestValidationError("Contact sheet PPM không đúng định dạng P6")
        try:
            width, height = (int(value) for value in parts[1].split())
        except (TypeError, ValueError) as exc:
            raise ManifestValidationError("Contact sheet PPM thiếu kích thước") from exc
        pixels = bytearray(parts[3])
        if len(pixels) != width * height * 3:
            raise ManifestValidationError("Contact sheet PPM có payload ảnh không hợp lệ")

        scale = 4
        cell_width = width // 3
        cell_height = height // 2

        def paint_rect(x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int]) -> None:
            x0, y0 = max(0, x0), max(0, y0)
            x1, y1 = min(width, x1), min(height, y1)
            row = bytes(color) * max(0, x1 - x0)
            for y in range(y0, y1):
                start = (y * width + x0) * 3
                pixels[start : start + len(row)] = row

        for index, label in enumerate(labels[:6]):
            col, row_index = index % 3, index // 3
            origin_x = col * cell_width + 8
            origin_y = row_index * cell_height + 8
            paint_rect(origin_x - 4, origin_y - 4, origin_x + 184, origin_y + 32, (0, 0, 0))
            cursor_x = origin_x
            for character in label:
                glyph = glyphs.get(character, glyphs[" "])
                glyph_width = max(len(line) for line in glyph)
                for gy, line in enumerate(glyph):
                    for gx, bit in enumerate(line):
                        if bit == "1":
                            paint_rect(
                                cursor_x + gx * scale,
                                origin_y + gy * scale,
                                cursor_x + (gx + 1) * scale,
                                origin_y + (gy + 1) * scale,
                                (255, 255, 255),
                            )
                cursor_x += (glyph_width + 1) * scale
        ppm_path.write_bytes(b"P6\n" + f"{width} {height}\n255\n".encode("ascii") + pixels)

    def _extract_audio(self, video_path: Path, output_path: Path) -> None:
        self._run_ffmpeg(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                str(video_path),
                "-vn",
                "-acodec",
                "pcm_s16le",
                "-ar",
                "16000",
                "-ac",
                "1",
                "-y",
                str(output_path),
            ],
            "FFmpeg audio 16kHz mono",
        )

    def process(
        self,
        manifest: Mapping[str, Any],
        transcriber: Optional[Any] = None,
    ) -> dict[str, Any]:
        video_id = manifest["video_id"]
        record = self.repository.get_video(video_id)
        if not record or record["status"] != "DISCOVERED":
            status = record["status"] if record else "MISSING"
            raise PublicationGateError(f"Media chỉ xử lý từ DISCOVERED; hiện tại {status}")
        video_path = _safe_resolve(self.project_root, manifest["mp4_path"], "mp4_path")
        if sha256_file(video_path) != manifest["mp4_sha256"]:
            raise ManifestValidationError("Hash MP4 thay đổi sau khi manifest được kiểm chứng")
        metadata = probe_video(video_path)
        if not metadata["has_audio"]:
            raise ManifestValidationError("Video không có audio stream để bóc tách STT")

        cta_timestamp = manifest["cta"]["timestamp_sec"]
        schedule = build_keyframe_schedule(metadata["duration_seconds"], cta_timestamp)
        keyframe_dir = self.project_root / "data/keyframes" / video_id
        audio_dir = self.project_root / "data/audio_tracks"
        keyframe_dir.mkdir(parents=True, exist_ok=True)
        audio_dir.mkdir(parents=True, exist_ok=True)

        extracted: list[tuple[str, float, Path]] = []
        result_frames: list[dict[str, Any]] = []
        for role, timestamp in schedule.items():
            output_path = keyframe_dir / f"{video_id}_{role}.jpg"
            self._extract_frame(video_path, timestamp, output_path)
            relative = str(output_path.relative_to(self.project_root))
            digest = sha256_file(output_path)
            self.repository.register_artifact(
                video_id,
                "KEYFRAME",
                relative,
                digest,
                role=role,
                timestamp_sec=timestamp,
                metadata={"source": "FFMPEG_OBSERVED_FRAME"},
            )
            extracted.append((role, timestamp, output_path))
            result_frames.append({"role": role, "timestamp_sec": timestamp, "path": relative, "sha256": digest})

        contact_sheet = keyframe_dir / f"{video_id}_contact_sheet.jpg"
        self._make_contact_sheet(extracted, contact_sheet)
        contact_relative = str(contact_sheet.relative_to(self.project_root))
        self.repository.register_artifact(
            video_id,
            "CONTACT_SHEET",
            contact_relative,
            sha256_file(contact_sheet),
            metadata={"grid": "2x3", "labels": True},
        )

        audio_path = audio_dir / f"{video_id}_16k.wav"
        self._extract_audio(video_path, audio_path)
        audio_relative = str(audio_path.relative_to(self.project_root))
        self.repository.register_artifact(
            video_id,
            "AUDIO_WAV",
            audio_relative,
            sha256_file(audio_path),
            metadata={"sample_rate": 16000, "channels": 1, "codec": "pcm_s16le"},
        )
        self.repository.transition(video_id, "MEDIA_READY")

        result = {
            "video_id": video_id,
            "status": "MEDIA_READY",
            "metadata": metadata,
            "keyframes": result_frames,
            "contact_sheet_path": contact_relative,
            "audio_path": audio_relative,
            "transcription": "NOT_RUN",
        }
        if transcriber is not None:
            result["transcription"] = transcriber.transcribe(audio_path)
        return result


def load_media_ready_summary(
    repository: VerifiedRepository,
    project_root: Path | str,
    video_id: str,
) -> dict[str, Any]:
    """Resume after MLX installation without regenerating already hashed media."""
    record = repository.get_video(video_id)
    if not record or record["status"] != "MEDIA_READY":
        status = record["status"] if record else "MISSING"
        raise PublicationGateError(f"Resume yêu cầu MEDIA_READY; hiện tại {status}")
    root = Path(project_root).resolve()
    mp4_path = _safe_resolve(root, record["mp4_path"], "mp4_path")
    if not mp4_path.is_file() or sha256_file(mp4_path) != record["mp4_sha256"]:
        raise PublicationGateError("MP4 bị thiếu hoặc hash thay đổi trước khi resume")
    with repository.connect() as conn:
        rows = [
            dict(row)
            for row in conn.execute(
                "SELECT * FROM media_artifacts WHERE video_id=?", (video_id,)
            )
        ]
    keyframes = [row for row in rows if row["artifact_type"] == "KEYFRAME"]
    audio = [row for row in rows if row["artifact_type"] == "AUDIO_WAV"]
    contacts = [row for row in rows if row["artifact_type"] == "CONTACT_SHEET"]
    if len(keyframes) != 6 or len(audio) != 1 or len(contacts) != 1:
        raise PublicationGateError("MEDIA_READY thiếu artifact đã băm hash")
    for artifact in rows:
        path = _safe_resolve(root, artifact["local_path"], "artifact.local_path")
        if not path.is_file() or sha256_file(path) != artifact["sha256"]:
            raise PublicationGateError(
                f"Artifact {artifact['artifact_type']} bị thiếu hoặc hash thay đổi"
            )
    return {
        "video_id": video_id,
        "status": "MEDIA_READY",
        "metadata": probe_video(mp4_path),
        "audio_path": audio[0]["local_path"],
        "contact_sheet_path": contacts[0]["local_path"],
        "keyframes": keyframes,
    }


def export_verified_knowledge_base(
    db_path: Path | str,
    output_dir: Path | str,
    project_root: Path | str,
    require_complete_dataset: bool = True,
) -> dict[str, Any]:
    """Export only published observed records; never fill an incomplete cohort."""
    root = Path(project_root).resolve()
    output = Path(output_dir)
    if not output.is_absolute():
        output = (root / output).resolve()
    else:
        output = output.resolve()
    try:
        output.relative_to(root)
    except ValueError as exc:
        raise PublicationGateError("output_dir phải nằm trong workspace") from exc
    repo = VerifiedRepository(db_path)
    repo.initialize()
    with repo.connect() as conn:
        published = [
            dict(row)
            for row in conn.execute(
                """SELECT v.*, c.profile_url, c.classification_reason,
                          cs.source, cs.captured_at, cs.window_days, cs.play_count,
                          cs.like_count, cs.gmv_vnd, cs.orders, cs.product_name
                   FROM videos v
                   JOIN creators c ON c.handle=v.creator_handle
                   JOIN commerce_snapshots cs ON cs.video_id=v.video_id
                   WHERE v.status='PUBLISHED'
                   ORDER BY v.niche, v.creator_handle, v.video_id"""
            )
        ]
    if require_complete_dataset:
        cohort_issues = _cohort_issues(published)
        if cohort_issues:
            raise PublicationGateError("Kho verified chưa đạt cohort 75 video: " + "; ".join(cohort_issues))
    if not published:
        raise PublicationGateError("Không có video PUBLISHED để xuất bản")

    publication_issues = {
        record["video_id"]: repo.publication_issues(record["video_id"])
        for record in published
    }
    publication_issues = {key: value for key, value in publication_issues.items() if value}
    if publication_issues:
        detail = "; ".join(f"{key}: {','.join(value)}" for key, value in publication_issues.items())
        raise PublicationGateError("Có bản ghi PUBLISHED thiếu bằng chứng: " + detail)

    output.mkdir(parents=True, exist_ok=True)
    video_dir = output / "videos"
    creator_dir = output / "creators"
    niche_dir = output / "niches"
    playbook_dir = output / "playbooks"
    for directory in (video_dir, creator_dir, niche_dir, playbook_dir):
        directory.mkdir(parents=True, exist_ok=True)

    video_paths: list[str] = []
    detailed: list[dict[str, Any]] = []
    with repo.connect() as conn:
        for record in published:
            video_id = record["video_id"]
            artifacts = [
                dict(row)
                for row in conn.execute(
                    "SELECT * FROM media_artifacts WHERE video_id=? ORDER BY artifact_type, timestamp_sec",
                    (video_id,),
                )
            ]
            evidence = [
                dict(row)
                for row in conn.execute(
                    "SELECT * FROM evidence WHERE video_id=? ORDER BY evidence_type, local_path",
                    (video_id,),
                )
            ]
            transcript_row = conn.execute(
                "SELECT * FROM transcripts WHERE video_id=?", (video_id,)
            ).fetchone()
            analysis_row = conn.execute(
                "SELECT * FROM analyses WHERE video_id=?", (video_id,)
            ).fetchone()
            if not transcript_row or not analysis_row:
                raise PublicationGateError(f"Video {video_id} thiếu transcript hoặc analysis")
            transcript = dict(transcript_row)
            transcript["segments"] = json.loads(transcript.pop("segments_json"))
            analysis = dict(analysis_row)
            analysis["cro_scenes"] = json.loads(analysis.pop("cro_scenes_json"))
            analysis["sfx_events"] = json.loads(analysis.pop("sfx_events_json"))
            analysis["lighting_estimate"] = json.loads(analysis.pop("lighting_estimate_json"))
            item = {
                "record": record,
                "artifacts": artifacts,
                "evidence": evidence,
                "transcript": transcript,
                "analysis": analysis,
            }
            detailed.append(item)
            report_path = video_dir / f"{video_id}.md"
            report_path.write_text(
                _render_video_markdown(item, report_path, root), encoding="utf-8"
            )
            video_paths.append(str(report_path.relative_to(root)))

    by_creator: dict[str, list[dict[str, Any]]] = {}
    by_niche: dict[str, list[dict[str, Any]]] = {}
    for item in detailed:
        record = item["record"]
        by_creator.setdefault(record["creator_handle"], []).append(item)
        by_niche.setdefault(record["niche"], []).append(item)

    creator_paths: list[str] = []
    for handle, items in sorted(by_creator.items()):
        path = creator_dir / f"{handle}.md"
        path.write_text(_render_creator_markdown(handle, items, path), encoding="utf-8")
        creator_paths.append(str(path.relative_to(root)))
    niche_paths: list[str] = []
    for niche, items in sorted(by_niche.items()):
        path = niche_dir / f"{niche}.md"
        path.write_text(_render_niche_markdown(niche, items, path), encoding="utf-8")
        niche_paths.append(str(path.relative_to(root)))

    master_index = output / "master-index.md"
    master_index.write_text(_render_master_index(detailed, master_index), encoding="utf-8")
    provenance_report = output / "provenance.md"
    provenance_report.write_text(
        _render_provenance_report(detailed, provenance_report), encoding="utf-8"
    )
    playbook_paths = _export_qualified_playbooks(detailed, playbook_dir, root)
    return {
        "published": len(published),
        "output_dir": str(output),
        "videos": video_paths,
        "creators": creator_paths,
        "niches": niche_paths,
        "master_index": str(master_index.relative_to(root)),
        "provenance_report": str(provenance_report.relative_to(root)),
        "playbooks": playbook_paths,
    }


def _cohort_issues(records: Iterable[Mapping[str, Any]]) -> list[str]:
    items = list(records)
    issues: list[str] = []
    if len(items) != 75:
        issues.append(f"cần 75 video, hiện có {len(items)}")
    handles = {item["creator_handle"] for item in items}
    if len(handles) != 25:
        issues.append(f"cần 25 KOC riêng biệt, hiện có {len(handles)}")
    for niche in sorted(NICHES):
        niche_items = [item for item in items if item["niche"] == niche]
        niche_handles = {item["creator_handle"] for item in niche_items}
        if len(niche_items) != 15:
            issues.append(f"{niche}: cần 15 video, hiện có {len(niche_items)}")
        if len(niche_handles) != 5:
            issues.append(f"{niche}: cần 5 KOC, hiện có {len(niche_handles)}")
        for handle in sorted(niche_handles):
            count = sum(1 for item in niche_items if item["creator_handle"] == handle)
            if count != 3:
                issues.append(f"{niche}/@{handle}: cần 3 video, hiện có {count}")
    return issues


def _md(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def _local_link(report_path: Path, project_root: Path, local_path: str) -> str:
    target = project_root / local_path
    return Path(os.path.relpath(target, report_path.parent)).as_posix()


def _render_video_markdown(item: Mapping[str, Any], report_path: Path, root: Path) -> str:
    record = item["record"]
    artifacts = item["artifacts"]
    evidence = item["evidence"]
    transcript = item["transcript"]
    analysis = item["analysis"]
    role_order = {role: index for index, role in enumerate(KEYFRAME_ROLE_ORDER)}
    keyframes = sorted(
        (artifact for artifact in artifacts if artifact["artifact_type"] == "KEYFRAME"),
        key=lambda artifact: role_order.get(artifact["role"], 999),
    )
    contact = next(a for a in artifacts if a["artifact_type"] == "CONTACT_SHEET")
    audio = next(a for a in artifacts if a["artifact_type"] == "AUDIO_WAV")
    lighting = analysis["lighting_estimate"]
    lines = [
        f"# Video {record['video_id']} — @{record['creator_handle']}",
        "",
        "> Dữ liệu quan sát thực tế. Các chỉ số là snapshot tại thời điểm thu thập; Kelvin/RGB/SFX là ước tính có confidence.",
        "",
        "## Nguồn và thương mại",
        "",
        f"- TikTok: [{_md(record['caption_original'])}]({record['canonical_url']})",
        f"- Creator: [{record['profile_url']}]({record['profile_url']}) — {_md(record['classification_reason'])}",
        f"- Ngành: `{record['niche']}`",
        f"- Sản phẩm: {_md(record['product_name'])}",
        f"- Snapshot: {record['play_count']:,} play · {record['like_count']:,} like · {record['gmv_vnd']:,.0f} VND GMV · {record['orders']:,} đơn",
        f"- Nguồn commerce: `{record['source']}` · cửa sổ {record['window_days']} ngày · {record['captured_at']}",
        f"- CTA pointing observation: `{record['cta_observation']}`"
        + (f" tại {record['cta_timestamp_sec']:.3f}s" if record['cta_timestamp_sec'] is not None else ""),
        "",
        "## Storyboard 2×3",
        "",
        f"[Mở contact sheet]({_local_link(report_path, root, contact['local_path'])})",
        "",
        "| # | Cảnh | Timestamp | Keyframe | SHA-256 |",
        "|---:|---|---:|---|---|",
    ]
    for index, frame in enumerate(keyframes, 1):
        ts_val = frame.get('timestamp_sec')
        ts_str = f"{ts_val:.3f}s" if isinstance(ts_val, (int, float)) else "0.000s"
        lines.append(
            f"| {index} | `{frame['role']}` | {ts_str} | "
            f"[ảnh]({_local_link(report_path, root, frame['local_path'])}) | `{frame['sha256']}` |"
        )
    lines.extend(
        [
            "",
            "## Transcript tiếng Việt",
            "",
            f"- Model: `{transcript['model_name']}`",
            f"- {transcript['word_count']} từ · speech WPM {transcript['speech_wpm']} · delivery WPM {transcript['delivery_wpm']}",
            f"- Đoạn không chắc chắn: {transcript['uncertain_segments']}",
            f"- [WAV 16 kHz mono]({_local_link(report_path, root, audio['local_path'])})",
            "",
            "| Thời gian | Confidence | Lời thoại |",
            "|---|---:|---|",
        ]
    )
    for segment in transcript["segments"]:
        confidence = "UNKNOWN" if segment["confidence"] is None else f"{segment['confidence']:.3f}"
        marker = " ⚠" if segment["uncertain"] else ""
        lines.append(
            f"| {segment['start']:.3f}–{segment['end']:.3f}s | {confidence}{marker} | {_md(segment['text'])} |"
        )
    lines.extend(["", "## Sáu cảnh CRO", "", f"Hook archetype: `{analysis['hook_archetype']}`", "", "| Cảnh | Thời gian | Quan sát | Đối chứng |", "|---|---|---|---|"])
    for scene in analysis["cro_scenes"]:
        lines.append(
            f"| `{scene['role']}` | {scene['start_sec']:.3f}–{scene['end_sec']:.3f}s | "
            f"{_md(scene['observation'])} | {_md(', '.join(scene['evidence']))} |"
        )
    lines.extend(["", "## SFX ước tính", ""])
    if analysis["sfx_events"]:
        lines.extend(["| SFX | Thời gian | Confidence | Cơ sở |", "|---|---|---:|---|"])
        for event in analysis["sfx_events"]:
            lines.append(
                f"| {_md(event['label'])} | {event['start_sec']:.3f}–{event['end_sec']:.3f}s | "
                f"{event['confidence']:.3f} | `{event['basis']}` |"
            )
    else:
        lines.append("Không quan sát được SFX đủ căn cứ để gắn nhãn.")
    lines.extend(
        [
            "",
            "## Ánh sáng ba điểm — ước tính thị giác",
            "",
            f"- Nhãn: `{lighting['estimate_label']}` · confidence {lighting['confidence']:.3f}",
            f"- Key: khoảng {lighting['key_light_kelvin']}K",
            f"- Fill: khoảng {lighting['fill_light_kelvin']}K",
            f"- Rim RGB: `{lighting['rim_rgb']}`",
            f"- Keyframe đối chứng: {', '.join(lighting['evidence_keyframes'])}",
            "",
            "```mermaid",
            analysis["mermaid_diagram"],
            "```",
            "",
            f"Ghi chú: {_md(analysis['analyst_notes'])}",
            "",
            "## Provenance",
            "",
            f"- MP4 SHA-256: `{record['mp4_sha256']}`",
        ]
    )
    for proof in evidence:
        lines.append(
            f"- `{proof['evidence_type']}`: [tệp]({_local_link(report_path, root, proof['local_path'])}) · `{proof['sha256']}`"
        )
    return "\n".join(lines) + "\n"


def _render_creator_markdown(handle: str, items: list[dict[str, Any]], path: Path) -> str:
    first = items[0]["record"]
    lines = [
        f"# @{handle}",
        "",
        f"- Profile: [{first['profile_url']}]({first['profile_url']})",
        f"- Phân loại: `AFFILIATE_KOC` — {_md(first['classification_reason'])}",
        "",
        "## Video verified",
        "",
    ]
    for item in items:
        record = item["record"]
        target = Path(os.path.relpath(path.parent.parent / "videos" / f"{record['video_id']}.md", path.parent)).as_posix()
        lines.append(f"- [{record['video_id']}]({target}) — {_md(record['caption_original'])}")
    return "\n".join(lines) + "\n"


def _render_niche_markdown(niche: str, items: list[dict[str, Any]], path: Path) -> str:
    lines = [f"# {niche}", "", f"{len(items)} video verified.", ""]
    for item in items:
        record = item["record"]
        target = Path(os.path.relpath(path.parent.parent / "videos" / f"{record['video_id']}.md", path.parent)).as_posix()
        lines.append(
            f"- [@{record['creator_handle']} · {record['video_id']}]({target}) — "
            f"{record['gmv_vnd']:,.0f} VND · {record['orders']:,} đơn"
        )
    return "\n".join(lines) + "\n"


def _render_master_index(items: list[dict[str, Any]], path: Path) -> str:
    lines = [
        "# Verified TikTok Shop Affiliate KOC Video Knowledge Base",
        "",
        f"Tổng số video `PUBLISHED`: **{len(items)}**. Không bao gồm dữ liệu mock/quarantine.",
        "",
        "| Ngành | KOC | Video | GMV snapshot | Đơn |",
        "|---|---|---|---:|---:|",
    ]
    for item in items:
        record = item["record"]
        target = Path(os.path.relpath(path.parent / "videos" / f"{record['video_id']}.md", path.parent)).as_posix()
        lines.append(
            f"| {record['niche']} | @{record['creator_handle']} | [{record['video_id']}]({target}) | "
            f"{record['gmv_vnd']:,.0f} | {record['orders']:,} |"
        )
    return "\n".join(lines) + "\n"


def _render_provenance_report(items: list[dict[str, Any]], path: Path) -> str:
    lines = [
        "# Data Provenance — Verified Only",
        "",
        "> Không có dữ liệu synthetic trong báo cáo này. Hash dùng để phát hiện tệp bị thay đổi sau khi kiểm chứng.",
        "",
        "| Video ID | URL | MP4 SHA-256 | Commerce source | Captured at |",
        "|---|---|---|---|---|",
    ]
    for item in items:
        record = item["record"]
        lines.append(
            f"| {record['video_id']} | [TikTok]({record['canonical_url']}) | `{record['mp4_sha256']}` | "
            f"`{record['source']}` | {record['captured_at']} |"
        )
    return "\n".join(lines) + "\n"


def _export_qualified_playbooks(
    items: list[dict[str, Any]], playbook_dir: Path, root: Path
) -> list[str]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for item in items:
        grouped.setdefault(item["analysis"]["hook_archetype"], []).append(item)
    paths: list[str] = []
    for pattern, examples in sorted(grouped.items()):
        creators = {item["record"]["creator_handle"] for item in examples}
        if len(examples) < 5 or len(creators) < 3:
            continue
        slug = re.sub(r"[^a-z0-9]+", "-", pattern.lower()).strip("-") or "pattern"
        path = playbook_dir / f"{slug}.md"
        lines = [
            f"# Pattern: {pattern}",
            "",
            f"Được quan sát ở {len(examples)} video thuộc {len(creators)} KOC.",
            "",
            "## Video đối chứng",
            "",
        ]
        for item in examples:
            record = item["record"]
            lines.append(f"- [{record['video_id']}]({record['canonical_url']}) — @{record['creator_handle']}")
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        paths.append(str(path.relative_to(root)))
    return paths


def load_manifest_file(manifest_path: Path | str, project_root: Path | str) -> dict[str, Any]:
    root = Path(project_root)
    path = Path(manifest_path)
    if path.is_absolute():
        try:
            relative = path.resolve().relative_to(root.resolve())
        except ValueError as exc:
            raise ManifestValidationError("manifest_path nằm ngoài workspace") from exc
    else:
        relative = path
    return VerifiedManifestValidator(root).load(relative)


def load_analysis_file(
    analysis_path: Path | str,
    project_root: Path | str,
    video_id: str,
    duration_seconds: float,
) -> dict[str, Any]:
    root = Path(project_root).resolve()
    path = Path(analysis_path)
    if path.is_absolute():
        try:
            relative = path.resolve().relative_to(root)
        except ValueError as exc:
            raise ManifestValidationError("analysis_path nằm ngoài workspace") from exc
    else:
        relative = path
    resolved = _safe_resolve(root, str(relative), "analysis_path")
    if not resolved.is_file():
        raise ManifestValidationError(f"Không tìm thấy analysis JSON: {analysis_path}")
    try:
        payload = json.loads(resolved.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ManifestValidationError(f"Analysis JSON không hợp lệ: {exc}") from exc
    return validate_analysis_payload(payload, video_id, duration_seconds)
