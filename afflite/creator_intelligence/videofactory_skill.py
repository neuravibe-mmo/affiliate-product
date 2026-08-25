#!/usr/bin/env python3
"""Evidence-gated bridge from verified KOC research to VideoFactory briefs.

This module never writes dialogue, claims, prices, discounts, or social proof on
behalf of the caller.  It validates an AI-authored brief against the isolated
verified creator database and material product evidence, then packages that
brief for VideoFactory.  Research queues may be summarized while media is
blocked, but they can never unlock production.
"""

from __future__ import annotations

import json
import re
import sqlite3
from collections import defaultdict
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import urlparse

from .verified_pipeline import (
    NICHES,
    TIKTOK_VIDEO_PATH_RE,
    VIDEO_ID_RE,
    VerifiedRepository,
    sha256_file,
)


BRIEF_SCHEMA_VERSION = "evidence-videofactory-brief@1"
RESEARCH_SCHEMA_VERSION = "creator-fit-research@1"
ALLOWED_FORMATS = {"FACELESS_VOICEOVER", "LOW_FACE_VLOG"}
ALLOWED_CITATION_KINDS = {"analysis", "transcript", "keyframe"}
PROJECT_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{2,63}$")
NUMERIC_CLAIM_RE = re.compile(
    r"\b\d+(?:[.,]\d+)?\s*(?:%|k|tr|triệu|tỷ|đ|vnd|đơn|sao|w|kw|v|a|mah|wh|hz|khz|mhz|ghz|mb|gb|tb|mm|cm|kg|g|ml|l|cổng|chế độ|phút|giây|ngày|tháng|năm|lần)\b",
    re.IGNORECASE,
)


class EvidenceGateError(ValueError):
    """A research or production artifact lacks required observed evidence."""


def _project_path(project_root: Path, value: str, field: str, *, must_exist: bool = True) -> Path:
    if not isinstance(value, str) or not value.strip() or "\x00" in value:
        raise EvidenceGateError(f"{field} phải là đường dẫn tương đối hợp lệ")
    candidate = (project_root / value).resolve()
    try:
        candidate.relative_to(project_root.resolve())
    except ValueError as exc:
        raise EvidenceGateError(f"{field} nằm ngoài workspace") from exc
    if must_exist and not candidate.is_file():
        raise EvidenceGateError(f"Không tìm thấy {field}: {value}")
    return candidate


def _load_json(path: Path) -> Mapping[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise EvidenceGateError(f"Không đọc được JSON {path}: {exc}") from exc
    if not isinstance(payload, Mapping):
        raise EvidenceGateError(f"JSON {path} phải là object")
    return payload


def _canonical_parts(url: str) -> tuple[str, str]:
    if not isinstance(url, str):
        raise EvidenceGateError("canonical_url phải là chuỗi")
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.netloc.lower() not in {"tiktok.com", "www.tiktok.com"}:
        raise EvidenceGateError(f"URL TikTok không canonical: {url}")
    match = TIKTOK_VIDEO_PATH_RE.fullmatch(parsed.path)
    if not match or parsed.query or parsed.fragment:
        raise EvidenceGateError(f"URL TikTok không canonical: {url}")
    return match.group(1), match.group(2)


def summarize_research_queue(
    queue_path: Path | str,
    project_root: Path | str,
    output_path: Path | str | None = None,
) -> dict[str, Any]:
    """Validate and summarize observed discovery data without promoting it."""

    root = Path(project_root).resolve()
    queue_file = _project_path(root, str(queue_path), "queue_path")
    payload = _load_json(queue_file)
    if payload.get("schema_version") != RESEARCH_SCHEMA_VERSION:
        raise EvidenceGateError(f"queue phải dùng {RESEARCH_SCHEMA_VERSION}")
    if payload.get("source") != "FastMoss authenticated browser session":
        raise EvidenceGateError("Research queue phải đến từ phiên FastMoss đã đăng nhập")

    candidates = payload.get("candidates")
    if not isinstance(candidates, list):
        raise EvidenceGateError("candidates phải là danh sách")
    seen_ids: set[str] = set()
    niches: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "candidate_handles": set(),
            "video_count": 0,
            "orders": 0,
            "gmv_vnd": 0.0,
            "commerce_periods": set(),
        }
    )
    status_counts: dict[str, int] = defaultdict(int)
    for candidate in candidates:
        if not isinstance(candidate, Mapping):
            raise EvidenceGateError("candidate phải là object")
        handle = candidate.get("handle")
        if not isinstance(handle, str) or not handle:
            raise EvidenceGateError("candidate.handle là bắt buộc")
        if candidate.get("status") == "PUBLISHED":
            raise EvidenceGateError("Research queue không được tự gắn trạng thái PUBLISHED")
        status = str(candidate.get("status") or "")
        status_counts[status] += 1
        evidence_paths = candidate.get("evidence_paths")
        if not isinstance(evidence_paths, list) or not evidence_paths:
            raise EvidenceGateError(f"@{handle} thiếu evidence_paths")
        for path in evidence_paths:
            _project_path(root, path, f"@{handle}.evidence_paths")
        target_niche = candidate.get("target_niche")
        if not isinstance(target_niche, str) or not target_niche:
            raise EvidenceGateError(f"@{handle} thiếu target_niche")
        period = candidate.get("commerce_period")
        if not isinstance(period, Mapping):
            raise EvidenceGateError(f"@{handle} thiếu commerce_period")
        period_tuple = tuple(period.get(field) for field in ("label", "start", "end"))
        if any(not isinstance(value, str) or not value for value in period_tuple):
            raise EvidenceGateError(f"@{handle}.commerce_period thiếu label/start/end")
        bucket = niches[target_niche]
        bucket["commerce_periods"].add(period_tuple)
        if len(bucket["commerce_periods"]) > 1:
            raise EvidenceGateError(f"Không được gộp nhiều kỳ đo trong niche {target_niche}")
        videos = candidate.get("videos")
        if not isinstance(videos, list):
            raise EvidenceGateError(f"@{handle}.videos phải là danh sách")
        for video in videos:
            if not isinstance(video, Mapping):
                raise EvidenceGateError(f"@{handle}.videos chứa phần tử không hợp lệ")
            video_id = video.get("video_id")
            if not isinstance(video_id, str) or not VIDEO_ID_RE.fullmatch(video_id):
                raise EvidenceGateError(f"@{handle} có video_id không đủ 19 chữ số")
            url_handle, url_id = _canonical_parts(str(video.get("canonical_url") or ""))
            if url_handle != handle or url_id != video_id:
                raise EvidenceGateError(f"URL/ID/handle không khớp cho video {video_id}")
            if video_id in seen_ids:
                raise EvidenceGateError(f"Video trùng trong research queue: {video_id}")
            seen_ids.add(video_id)
            orders = video.get("orders")
            gmv = video.get("gmv_vnd")
            if not isinstance(orders, int) or orders <= 0:
                raise EvidenceGateError(f"Video {video_id} thiếu orders quan sát được")
            if not isinstance(gmv, (int, float)) or gmv <= 0:
                raise EvidenceGateError(f"Video {video_id} thiếu GMV quan sát được")
            bucket["candidate_handles"].add(handle)
            bucket["video_count"] += 1
            bucket["orders"] += orders
            bucket["gmv_vnd"] += float(gmv)

    rejected = payload.get("rejected", [])
    if not isinstance(rejected, list):
        raise EvidenceGateError("rejected phải là danh sách")
    rejected_summary = []
    for item in rejected:
        if not isinstance(item, Mapping):
            raise EvidenceGateError("rejected chứa phần tử không hợp lệ")
        handle = item.get("handle")
        status = item.get("status")
        reason = item.get("reason")
        if not isinstance(handle, str) or not handle:
            raise EvidenceGateError("rejected.handle là bắt buộc")
        if not isinstance(status, str) or not status.startswith("REJECTED_"):
            raise EvidenceGateError(f"@{handle} có rejected.status không hợp lệ")
        if not isinstance(reason, str) or not reason.strip():
            raise EvidenceGateError(f"@{handle} thiếu lý do loại")
        rejected_summary.append({"handle": handle, "status": status, "reason": reason})

    niche_summary = []
    for niche, values in sorted(niches.items()):
        period_label, period_start, period_end = next(iter(values["commerce_periods"]))
        niche_summary.append(
            {
                "niche": niche,
                "candidate_count": len(values["candidate_handles"]),
                "candidate_handles": sorted(values["candidate_handles"]),
                "video_count": values["video_count"],
                "orders_snapshot_total": values["orders"],
                "gmv_snapshot_total_vnd": values["gmv_vnd"],
                "commerce_period": {
                    "label": period_label,
                    "start": period_start,
                    "end": period_end,
                },
                "production_unlocked": False,
            }
        )
    result = {
        "schema_version": "creator-fit-summary@1",
        "source_queue": str(queue_file.relative_to(root)),
        "observed_at": payload.get("observed_at"),
        "candidate_count": len(candidates),
        "video_count": len(seen_ids),
        "status_counts": dict(sorted(status_counts.items())),
        "rejected_count": len(rejected_summary),
        "rejected": rejected_summary,
        "niches": niche_summary,
        "production_unlocked": False,
        "reason": "Research queue không thay thế PUBLISHED video, MP4, transcript hoặc analysis.",
    }
    if output_path is not None:
        destination = _project_path(root, str(output_path), "output_path", must_exist=False)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return result


def _published_rows(db_path: Path) -> tuple[VerifiedRepository, list[dict[str, Any]]]:
    repository = VerifiedRepository(db_path)
    repository.initialize()
    with repository.connect() as conn:
        rows = [
            dict(row)
            for row in conn.execute(
                """SELECT v.video_id, v.canonical_url, v.creator_handle, v.niche,
                          a.hook_archetype, a.cro_scenes_json, t.segments_json
                   FROM videos v
                   JOIN analyses a ON a.video_id=v.video_id
                   JOIN transcripts t ON t.video_id=v.video_id
                   WHERE v.status='PUBLISHED'
                   ORDER BY v.niche, a.hook_archetype, v.video_id"""
            )
        ]
    complete = []
    for row in rows:
        issues = repository.publication_issues(row["video_id"])
        if issues:
            raise EvidenceGateError(
                f"Video {row['video_id']} gắn PUBLISHED nhưng thiếu bằng chứng: {','.join(issues)}"
            )
        row["cro_scenes"] = json.loads(row.pop("cro_scenes_json"))
        row["segments"] = json.loads(row.pop("segments_json"))
        complete.append(row)
    return repository, complete


def list_qualified_patterns(db_path: Path | str, niche: str | None = None) -> list[dict[str, Any]]:
    """Return only patterns observed in >=5 videos from >=3 distinct KOCs."""

    _, rows = _published_rows(Path(db_path).resolve())
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        if niche is None or row["niche"] == niche:
            grouped[(row["niche"], row["hook_archetype"])].append(row)
    qualified = []
    for (pattern_niche, hook), examples in sorted(grouped.items()):
        creators = sorted({item["creator_handle"] for item in examples})
        if len(examples) < 5 or len(creators) < 3:
            continue
        qualified.append(
            {
                "niche": pattern_niche,
                "hook_archetype": hook,
                "video_count": len(examples),
                "creator_count": len(creators),
                "creator_handles": creators,
                "source_video_ids": [item["video_id"] for item in examples],
            }
        )
    return qualified


def _fact_map(brief: Mapping[str, Any], root: Path) -> dict[str, dict[str, Any]]:
    facts = brief.get("product_facts")
    if not isinstance(facts, list) or not facts:
        raise EvidenceGateError("product_facts phải có ít nhất một fact có nguồn")
    result: dict[str, dict[str, Any]] = {}
    for fact in facts:
        if not isinstance(fact, Mapping):
            raise EvidenceGateError("product_facts chứa phần tử không hợp lệ")
        key = fact.get("key")
        if not isinstance(key, str) or not re.fullmatch(r"[a-z][a-z0-9_]{1,63}", key):
            raise EvidenceGateError("product_facts.key không hợp lệ")
        if key in result:
            raise EvidenceGateError(f"product_facts.key bị trùng: {key}")
        value = fact.get("value")
        if value is None or value == "":
            raise EvidenceGateError(f"Fact {key} thiếu value")
        source = _project_path(root, str(fact.get("source_path") or ""), f"fact {key}.source_path")
        expected_hash = fact.get("sha256")
        actual_hash = sha256_file(source)
        if not isinstance(expected_hash, str) or expected_hash != actual_hash:
            raise EvidenceGateError(f"Fact {key} có SHA-256 không khớp")
        result[key] = dict(fact)
    return result


def _citation_is_observed(
    citation: Mapping[str, Any], source_rows: Mapping[str, Mapping[str, Any]], conn: sqlite3.Connection
) -> bool:
    video_id = citation.get("video_id")
    kind = citation.get("evidence")
    timestamp = citation.get("timestamp_sec")
    if video_id not in source_rows or kind not in ALLOWED_CITATION_KINDS:
        return False
    if not isinstance(timestamp, (int, float)) or timestamp < 0:
        return False
    row = source_rows[video_id]
    if kind == "transcript":
        return any(
            isinstance(segment, Mapping)
            and isinstance(segment.get("start"), (int, float))
            and isinstance(segment.get("end"), (int, float))
            and segment["start"] <= timestamp <= segment["end"]
            for segment in row["segments"]
        )
    if kind == "analysis":
        return any(
            isinstance(scene, Mapping)
            and isinstance(scene.get("start_sec"), (int, float))
            and isinstance(scene.get("end_sec"), (int, float))
            and scene["start_sec"] <= timestamp <= scene["end_sec"]
            for scene in row["cro_scenes"]
        )
    artifact = conn.execute(
        """SELECT 1 FROM media_artifacts
           WHERE video_id=? AND artifact_type='KEYFRAME'
             AND timestamp_sec BETWEEN ? AND ? LIMIT 1""",
        (video_id, float(timestamp) - 0.2, float(timestamp) + 0.2),
    ).fetchone()
    return artifact is not None


def validate_production_brief(
    brief: Mapping[str, Any], project_root: Path | str, db_path: Path | str
) -> dict[str, Any]:
    root = Path(project_root).resolve()
    if brief.get("schema_version") != BRIEF_SCHEMA_VERSION:
        raise EvidenceGateError(f"brief phải dùng {BRIEF_SCHEMA_VERSION}")
    project_id = brief.get("project_id")
    if not isinstance(project_id, str) or not PROJECT_ID_RE.fullmatch(project_id):
        raise EvidenceGateError("project_id chỉ gồm a-z, 0-9, gạch dưới/gạch nối (3-64 ký tự)")
    project_name = brief.get("project_name")
    if not isinstance(project_name, str) or not project_name.strip():
        raise EvidenceGateError("project_name là bắt buộc")
    product = brief.get("product")
    if not isinstance(product, Mapping):
        raise EvidenceGateError("product là bắt buộc")
    for field in ("name", "source_url"):
        if not isinstance(product.get(field), str) or not product[field].strip():
            raise EvidenceGateError(f"product.{field} là bắt buộc")
    product_source = urlparse(product["source_url"])
    if product_source.scheme != "https" or not product_source.netloc:
        raise EvidenceGateError("product.source_url phải là URL HTTPS")
    niche = brief.get("niche")
    if niche not in NICHES:
        raise EvidenceGateError(f"niche phải thuộc {sorted(NICHES)}")
    if brief.get("format") not in ALLOWED_FORMATS:
        raise EvidenceGateError(f"format phải thuộc {sorted(ALLOWED_FORMATS)}")
    voice = brief.get("voice")
    if not isinstance(voice, Mapping) or not isinstance(voice.get("profile"), str):
        raise EvidenceGateError("voice.profile là bắt buộc")
    if not isinstance(voice.get("speaking_rate"), (int, float)) or not 0.7 <= voice["speaking_rate"] <= 1.5:
        raise EvidenceGateError("voice.speaking_rate phải trong khoảng 0.7-1.5")

    pattern = brief.get("pattern")
    if not isinstance(pattern, Mapping):
        raise EvidenceGateError("pattern là bắt buộc")
    hook = pattern.get("hook_archetype")
    source_ids = pattern.get("source_video_ids")
    if not isinstance(hook, str) or not hook.strip():
        raise EvidenceGateError("pattern.hook_archetype là bắt buộc")
    if not isinstance(source_ids, list) or len(source_ids) != len(set(source_ids)):
        raise EvidenceGateError("pattern.source_video_ids không được trùng")
    if len(source_ids) < 5:
        raise EvidenceGateError("pattern cần ít nhất 5 source_video_ids riêng biệt")
    if any(not isinstance(item, str) or not VIDEO_ID_RE.fullmatch(item) for item in source_ids):
        raise EvidenceGateError("pattern.source_video_ids phải là ID TikTok 19 chữ số")

    repository, published = _published_rows(Path(db_path).resolve())
    source_rows = {row["video_id"]: row for row in published if row["video_id"] in source_ids}
    if set(source_ids) != set(source_rows):
        missing = sorted(set(source_ids) - set(source_rows))
        raise EvidenceGateError(f"Source video chưa PUBLISHED/đủ bằng chứng: {missing}")
    if any(row["niche"] != niche or row["hook_archetype"] != hook for row in source_rows.values()):
        raise EvidenceGateError("Source video không cùng niche và hook_archetype đã khai báo")
    creators = {row["creator_handle"] for row in source_rows.values()}
    if len(creators) < 3:
        raise EvidenceGateError("Pattern cần ít nhất 3 KOC riêng biệt")

    facts = _fact_map(brief, root)
    scenes = brief.get("scenes")
    if not isinstance(scenes, list) or len(scenes) != 6:
        raise EvidenceGateError("scenes phải có đúng 6 cảnh")
    previous_end = 0.0
    normalized_scenes = []
    with repository.connect() as conn:
        for expected_number, scene in enumerate(scenes, 1):
            if not isinstance(scene, Mapping) or scene.get("scene_num") != expected_number:
                raise EvidenceGateError("scene_num phải liên tục từ 1 đến 6")
            start = scene.get("start_time")
            end = scene.get("end_time")
            if not isinstance(start, (int, float)) or not isinstance(end, (int, float)):
                raise EvidenceGateError(f"Scene {expected_number} thiếu start_time/end_time")
            if abs(float(start) - previous_end) > 0.001 or end <= start:
                raise EvidenceGateError(f"Timeline scene {expected_number} không liên tục")
            previous_end = float(end)
            for field in ("name", "visual_prompt", "voiceover_vi", "subtitle", "sfx", "motion"):
                if not isinstance(scene.get(field), str) or not scene[field].strip():
                    raise EvidenceGateError(f"Scene {expected_number} thiếu {field}")
            if scene.get("text_origin") != "AI_ADAPTED_FROM_VERIFIED_PATTERN":
                raise EvidenceGateError(
                    f"Scene {expected_number}.text_origin phải là AI_ADAPTED_FROM_VERIFIED_PATTERN"
                )
            claim_keys = scene.get("claim_keys")
            if not isinstance(claim_keys, list) or any(key not in facts for key in claim_keys):
                raise EvidenceGateError(f"Scene {expected_number} tham chiếu product fact không tồn tại")
            combined_text = f"{scene['voiceover_vi']} {scene['subtitle']}"
            if NUMERIC_CLAIM_RE.search(combined_text) and not claim_keys:
                raise EvidenceGateError(f"Scene {expected_number} có claim số nhưng không dẫn product fact")
            if expected_number == 6 and not claim_keys:
                raise EvidenceGateError("Scene CTA phải dẫn ít nhất một product fact")
            citations = scene.get("citations")
            if not isinstance(citations, list) or not citations:
                raise EvidenceGateError(f"Scene {expected_number} thiếu citation video verified")
            for citation in citations:
                if not isinstance(citation, Mapping) or not _citation_is_observed(citation, source_rows, conn):
                    raise EvidenceGateError(f"Scene {expected_number} có citation không đối chứng được")
            normalized_scenes.append(dict(scene))
    if not 10 <= previous_end <= 90:
        raise EvidenceGateError("Tổng thời lượng phải trong khoảng 10-90 giây")

    normalized = dict(brief)
    normalized["scenes"] = normalized_scenes
    normalized["production_gate"] = {
        "status": "PASSED",
        "verified_video_count": len(source_rows),
        "verified_creator_count": len(creators),
        "product_fact_count": len(facts),
    }
    return normalized


def build_videofactory_bundle(
    brief_path: Path | str,
    project_root: Path | str,
    db_path: Path | str,
    output_dir: Path | str = "videofactory_projects/verified_generated",
) -> dict[str, Any]:
    root = Path(project_root).resolve()
    brief_file = _project_path(root, str(brief_path), "brief_path")
    brief = _load_json(brief_file)
    validated = validate_production_brief(brief, root, db_path)
    output_root = _project_path(root, str(output_dir), "output_dir", must_exist=False)
    project_dir = (output_root / validated["project_id"]).resolve()
    try:
        project_dir.relative_to(root)
    except ValueError as exc:
        raise EvidenceGateError("Project VideoFactory nằm ngoài workspace") from exc
    if project_dir.exists():
        raise EvidenceGateError(f"Project đã tồn tại, không ghi đè: {project_dir.relative_to(root)}")
    project_dir.mkdir(parents=True, exist_ok=True)
    (project_dir / "tts").mkdir(exist_ok=True)

    project = {
        "project_id": validated["project_id"],
        "project_name": validated["project_name"],
        "aspect_ratio": "9:16",
        "resolution": {"width": 1080, "height": 1920},
        "fps": 30,
        "duration_seconds": validated["scenes"][-1]["end_time"],
        "target_platform": "TikTok Shop Vietnam",
        "status": "brief_ready",
        "format": validated["format"],
        "niche": validated["niche"],
        "product": validated["product"],
        "script": {
            "pattern": validated["pattern"],
            "scenes": validated["scenes"],
        },
        "production_gate": validated["production_gate"],
    }
    voiceover = {
        "voice_profile": validated["voice"]["profile"],
        "speaking_rate": validated["voice"]["speaking_rate"],
        "segments": [
            {
                "scene": scene["scene_num"],
                "start": scene["start_time"],
                "end": scene["end_time"],
                "text_vietnamese": scene["voiceover_vi"],
                "subtitle": scene["subtitle"],
                "sfx": scene["sfx"],
                "citations": scene["citations"],
                "claim_keys": scene["claim_keys"],
            }
            for scene in validated["scenes"]
        ],
    }
    provenance = {
        "schema_version": BRIEF_SCHEMA_VERSION,
        "source_brief": str(brief_file.relative_to(root)),
        "pattern": validated["pattern"],
        "product_facts": validated["product_facts"],
        "production_gate": validated["production_gate"],
        "warning": "Lời thoại là bản AI thích nghi, không phải transcript nguyên văn của KOC.",
    }
    outputs = {
        "project.json": project,
        "scenes_manifest.json": validated["scenes"],
        "tts/voiceover.json": voiceover,
        "provenance.json": provenance,
    }
    for relative, content in outputs.items():
        target = project_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(content, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {
        "status": "brief_ready",
        "gate_status": validated["production_gate"]["status"],
        "project_id": validated["project_id"],
        "project_path": str(project_dir.relative_to(root)),
        "files": sorted(outputs),
        "verified_video_count": validated["production_gate"]["verified_video_count"],
        "verified_creator_count": validated["production_gate"]["verified_creator_count"],
        "product_fact_count": validated["production_gate"]["product_fact_count"],
    }


def load_and_build(
    brief_path: Path | str,
    project_root: Path | str,
    db_path: Path | str,
    output_dir: Path | str = "videofactory_projects/verified_generated",
) -> dict[str, Any]:
    return build_videofactory_bundle(brief_path, project_root, db_path, output_dir)


__all__ = [
    "BRIEF_SCHEMA_VERSION",
    "EvidenceGateError",
    "build_videofactory_bundle",
    "list_qualified_patterns",
    "summarize_research_queue",
    "validate_production_brief",
]
