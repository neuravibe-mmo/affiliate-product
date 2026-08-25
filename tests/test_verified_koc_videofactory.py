#!/usr/bin/env python3
"""Tests for the evidence-gated KOC research → VideoFactory bridge."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from afflite.creator_intelligence.verified_pipeline import VerifiedRepository, sha256_file
from afflite.creator_intelligence.videofactory_skill import (
    EvidenceGateError,
    NUMERIC_CLAIM_RE,
    _fact_map,
    build_videofactory_bundle,
    list_qualified_patterns,
    summarize_research_queue,
)


VIDEO_ID = "7391234567890123456"


class VerifiedKOCVideoFactoryTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        (self.root / "data/evidence").mkdir(parents=True)
        (self.root / "data/evidence/profile.png").write_bytes(b"observed-profile")
        self.db_path = self.root / "data/verified.db"
        VerifiedRepository(self.db_path).initialize()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def queue(self) -> dict:
        return {
            "schema_version": "creator-fit-research@1",
            "source": "FastMoss authenticated browser session",
            "observed_at": "2026-08-24T18:14:29+07:00",
            "candidates": [
                {
                    "handle": "koc_observed",
                    "target_niche": "TECH_GADGETS",
                    "status": "BLOCKED_MEDIA",
                    "commerce_period": {
                        "label": "28 ngày qua",
                        "start": "2026-07-27",
                        "end": "2026-08-23",
                    },
                    "evidence_paths": ["data/evidence/profile.png"],
                    "videos": [
                        {
                            "video_id": VIDEO_ID,
                            "canonical_url": f"https://www.tiktok.com/@koc_observed/video/{VIDEO_ID}",
                            "orders": 1,
                            "gmv_vnd": 1,
                        }
                    ],
                }
            ],
        }

    def write_json(self, relative: str, payload: dict) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def test_research_queue_summary_never_unlocks_production(self) -> None:
        self.write_json("data/queue.json", self.queue())
        result = summarize_research_queue("data/queue.json", self.root)
        self.assertEqual(result["video_count"], 1)
        self.assertFalse(result["production_unlocked"])
        self.assertFalse(result["niches"][0]["production_unlocked"])

    def test_research_queue_rejects_wrong_source_and_url_mismatch(self) -> None:
        wrong_source = self.queue()
        wrong_source["source"] = "synthetic fixture"
        self.write_json("data/wrong-source.json", wrong_source)
        with self.assertRaisesRegex(EvidenceGateError, "FastMoss"):
            summarize_research_queue("data/wrong-source.json", self.root)

        mismatch = self.queue()
        mismatch["candidates"][0]["videos"][0]["canonical_url"] = (
            f"https://www.tiktok.com/@another_handle/video/{VIDEO_ID}"
        )
        self.write_json("data/mismatch.json", mismatch)
        with self.assertRaisesRegex(EvidenceGateError, "không khớp"):
            summarize_research_queue("data/mismatch.json", self.root)

    def test_product_fact_accepts_structured_value_but_requires_matching_hash(self) -> None:
        source = self.root / "data/evidence/product.json"
        source.write_text('{"material":"aluminium"}', encoding="utf-8")
        fact = {
            "product_facts": [
                {
                    "key": "product_spec",
                    "value": {"material": "aluminium"},
                    "source_path": "data/evidence/product.json",
                    "sha256": sha256_file(source),
                }
            ]
        }
        result = _fact_map(fact, self.root)
        self.assertEqual(result["product_spec"]["value"]["material"], "aluminium")

        fact["product_facts"][0]["sha256"] = "0" * 64
        with self.assertRaisesRegex(EvidenceGateError, "SHA-256"):
            _fact_map(fact, self.root)

        for claim in ("sạc 65W", "pin 5000mAh", "có 3 cổng", "bảo hành 2 năm"):
            self.assertIsNotNone(NUMERIC_CLAIM_RE.search(claim), claim)

    def seed_published_pattern(self) -> list[str]:
        roles = [
            "hook_0.5s",
            "text_1.5s",
            "hook_climax_3.0s",
            "problem_25pct",
            "solution_55pct",
            "cta",
        ]
        source_ids = [str(7391234567890123456 + index) for index in range(5)]
        repository = VerifiedRepository(self.db_path)
        with repository.connect() as conn:
            for index, video_id in enumerate(source_ids):
                creator = f"koc_{index % 3}"
                mp4 = self.root / f"data/raw_videos/{video_id}.mp4"
                mp4.parent.mkdir(parents=True, exist_ok=True)
                mp4.write_bytes(f"observed-media-{video_id}".encode())
                conn.execute(
                    "INSERT OR IGNORE INTO creators VALUES(?,?,?,?,?,?)",
                    (creator, f"https://www.tiktok.com/@{creator}", "AFFILIATE_KOC", "observed", "Tech", "OBSERVED"),
                )
                conn.execute(
                    """INSERT INTO videos(video_id,canonical_url,creator_handle,caption_original,niche,
                                           mp4_path,mp4_sha256,status,cta_observation,cta_timestamp_sec)
                       VALUES(?,?,?,?,?,?,?,'PUBLISHED','observed',29.0)""",
                    (
                        video_id,
                        f"https://www.tiktok.com/@{creator}/video/{video_id}",
                        creator,
                        "observed caption",
                        "Tech",
                        str(mp4.relative_to(self.root)),
                        sha256_file(mp4),
                    ),
                )
                conn.execute(
                    """INSERT INTO commerce_snapshots(video_id,source,captured_at,window_days,
                                                       play_count,like_count,gmv_vnd,orders,
                                                       has_yellow_cart,product_name)
                       VALUES(?,'FASTMOSS','2026-08-24T18:00:00+07:00',28,1,1,1,1,1,'observed product')""",
                    (video_id,),
                )
                artifact_dir = self.root / f"data/artifacts/{video_id}"
                artifact_dir.mkdir(parents=True, exist_ok=True)
                for evidence_type in ("CREATOR_CLASSIFICATION", "COMMERCE_SNAPSHOT"):
                    evidence = artifact_dir / f"{evidence_type.lower()}.txt"
                    evidence.write_text("observed", encoding="utf-8")
                    conn.execute(
                        "INSERT INTO evidence(video_id,evidence_type,local_path,sha256) VALUES(?,?,?,?)",
                        (video_id, evidence_type, str(evidence.relative_to(self.root)), sha256_file(evidence)),
                    )
                for role_index, role in enumerate(roles):
                    frame = artifact_dir / f"{role}.jpg"
                    frame.write_bytes(f"frame-{role}".encode())
                    conn.execute(
                        """INSERT INTO media_artifacts(video_id,artifact_type,role,local_path,sha256,timestamp_sec)
                           VALUES(?,'KEYFRAME',?,?,?,?)""",
                        (video_id, role, str(frame.relative_to(self.root)), sha256_file(frame), float(role_index)),
                    )
                for artifact_type, filename in (("AUDIO_WAV", "audio.wav"), ("CONTACT_SHEET", "sheet.jpg")):
                    artifact = artifact_dir / filename
                    artifact.write_bytes(artifact_type.encode())
                    conn.execute(
                        """INSERT INTO media_artifacts(video_id,artifact_type,role,local_path,sha256,timestamp_sec)
                           VALUES(?,?,NULL,?,?,NULL)""",
                        (video_id, artifact_type, str(artifact.relative_to(self.root)), sha256_file(artifact)),
                    )
                segments = [{"start": 0.0, "end": 30.0, "text": "observed transcript"}]
                conn.execute(
                    """INSERT INTO transcripts(video_id,model_name,language,full_text,segments_json,
                                                word_count,speech_wpm,delivery_wpm,uncertain_segments)
                       VALUES(?,'whisper','vi','observed transcript',?,2,100,4,0)""",
                    (video_id, json.dumps(segments)),
                )
                scenes = [{"start_sec": 0.0, "end_sec": 30.0, "observation": "observed"}]
                conn.execute(
                    """INSERT INTO analyses(video_id,hook_archetype,cro_scenes_json,sfx_events_json,
                                             lighting_estimate_json,mermaid_diagram,analyst_notes)
                       VALUES(?,'mistake_warning',?,'[]','{}','graph TD','observed')""",
                    (video_id, json.dumps(scenes)),
                )
        return source_ids

    def test_builds_bundle_only_after_five_videos_and_three_creators(self) -> None:
        source_ids = self.seed_published_pattern()
        patterns = list_qualified_patterns(self.db_path, "Tech")
        self.assertEqual(patterns[0]["video_count"], 5)
        self.assertEqual(patterns[0]["creator_count"], 3)

        product_source = self.root / "data/evidence/product.json"
        product_source.write_text('{"material":"aluminium"}', encoding="utf-8")
        scenes = []
        for number in range(1, 7):
            scenes.append(
                {
                    "scene_num": number,
                    "name": f"Observed pattern scene {number}",
                    "start_time": (number - 1) * 5.0,
                    "end_time": number * 5.0,
                    "visual_prompt": "Cảnh quay sản phẩm trên bàn làm việc",
                    "voiceover_vi": "Lời dẫn thích nghi có nguồn",
                    "subtitle": "Thông tin sản phẩm có nguồn",
                    "sfx": "Không chỉ định hiệu ứng chưa quan sát",
                    "motion": "Chuyển động máy nhẹ",
                    "text_origin": "AI_ADAPTED_FROM_VERIFIED_PATTERN",
                    "claim_keys": ["product_spec"],
                    "citations": [
                        {"video_id": source_ids[0], "evidence": "transcript", "timestamp_sec": 1.0}
                    ],
                }
            )
        brief = {
            "schema_version": "evidence-videofactory-brief@1",
            "project_id": "verified_project",
            "project_name": "Verified project",
            "niche": "Tech",
            "format": "FACELESS_VOICEOVER",
            "product": {"name": "Observed product", "source_url": "https://example.invalid/product"},
            "voice": {"profile": "Adam", "speaking_rate": 1.0},
            "pattern": {"hook_archetype": "mistake_warning", "source_video_ids": source_ids},
            "product_facts": [
                {
                    "key": "product_spec",
                    "value": {"material": "aluminium"},
                    "source_path": "data/evidence/product.json",
                    "sha256": sha256_file(product_source),
                }
            ],
            "scenes": scenes,
        }
        self.write_json("data/brief.json", brief)
        result = build_videofactory_bundle("data/brief.json", self.root, self.db_path)
        self.assertEqual(result["status"], "brief_ready")
        self.assertEqual(result["verified_video_count"], 5)
        project_dir = self.root / result["project_path"]
        for relative in ("project.json", "scenes_manifest.json", "tts/voiceover.json", "provenance.json"):
            self.assertTrue((project_dir / relative).is_file(), relative)

    def test_no_published_pattern_means_no_videofactory_bundle(self) -> None:
        self.assertEqual(list_qualified_patterns(self.db_path), [])
        source_ids = [str(7391234567890123456 + index) for index in range(5)]
        brief = {
            "schema_version": "evidence-videofactory-brief@1",
            "project_id": "blocked_project",
            "project_name": "Blocked project",
            "niche": "Tech",
            "format": "FACELESS_VOICEOVER",
            "product": {"name": "Observed product", "source_url": "https://example.invalid/product"},
            "voice": {"profile": "Adam", "speaking_rate": 1.0},
            "pattern": {"hook_archetype": "observed_hook", "source_video_ids": source_ids},
            "product_facts": [],
            "scenes": [],
        }
        self.write_json("data/brief.json", brief)
        with self.assertRaisesRegex(EvidenceGateError, "chưa PUBLISHED"):
            build_videofactory_bundle(
                "data/brief.json",
                self.root,
                self.db_path,
                "videofactory_projects/verified_generated",
            )
        self.assertFalse((self.root / "videofactory_projects/verified_generated/blocked_project").exists())


if __name__ == "__main__":
    unittest.main()
