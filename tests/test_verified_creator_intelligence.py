#!/usr/bin/env python3
"""Contract tests for the fail-closed verified creator intelligence pipeline."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from afflite.creator_intelligence.verified_pipeline import (
    ManifestValidationError,
    MLXWhisperTranscriber,
    PublicationGateError,
    VerifiedManifestValidator,
    VerifiedMediaProcessor,
    VerifiedRepository,
    build_keyframe_schedule,
    collect_active_chrome_snapshot,
    export_verified_knowledge_base,
    load_media_ready_summary,
    normalize_whisper_transcript,
    probe_video,
    validate_analysis_payload,
)


VIDEO_ID = "7391234567890123456"


class VerifiedPipelineTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        (self.root / "data/raw_videos").mkdir(parents=True)
        (self.root / "data/evidence" / VIDEO_ID).mkdir(parents=True)
        (self.root / "data/raw_videos" / f"{VIDEO_ID}.mp4").write_bytes(b"real-media-placeholder")
        (self.root / "data/evidence" / VIDEO_ID / "creator.png").write_bytes(b"creator-proof")
        (self.root / "data/evidence" / VIDEO_ID / "commerce.png").write_bytes(b"commerce-proof")
        self.db_path = self.root / "data/verified_creator_intelligence.db"

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def valid_manifest(self) -> dict:
        return {
            "schema_version": "verified-video-manifest@1",
            "provenance_type": "OBSERVED",
            "video_id": VIDEO_ID,
            "canonical_url": f"https://www.tiktok.com/@koc_verified/video/{VIDEO_ID}",
            "caption_original": "Caption gốc được quan sát trên TikTok",
            "niche": "Tech",
            "mp4_path": f"data/raw_videos/{VIDEO_ID}.mp4",
            "creator": {
                "handle": "koc_verified",
                "profile_url": "https://www.tiktok.com/@koc_verified",
                "classification": "AFFILIATE_KOC",
                "classification_reason": "Kênh cá nhân review nhiều nhãn hàng, không sở hữu shop.",
                "evidence_paths": [f"data/evidence/{VIDEO_ID}/creator.png"],
            },
            "commerce_snapshot": {
                "source": "FASTMOSS",
                "captured_at": "2026-08-24T17:00:00+07:00",
                "window_days": 28,
                "play_count": 100000,
                "like_count": 5000,
                "gmv_vnd": 25000000,
                "orders": 125,
                "has_yellow_cart": True,
                "product_name": "Củ sạc GaN 65W",
                "evidence_paths": [f"data/evidence/{VIDEO_ID}/commerce.png"],
            },
            "cta": {"observation": "not_observed", "timestamp_sec": None},
        }

    def valid_analysis(self) -> dict:
        roles = [
            "hook_0.5s",
            "text_1.5s",
            "hook_climax_3.0s",
            "problem_25pct",
            "solution_55pct",
            "cta",
        ]
        return {
            "schema_version": "verified-video-analysis@1",
            "provenance_type": "OBSERVED_ANALYSIS",
            "video_id": VIDEO_ID,
            "hook_archetype": "mistake_warning",
            "cro_scenes": [
                {
                    "role": role,
                    "start_sec": float(index) * 0.5,
                    "end_sec": float(index) * 0.5 + 0.4,
                    "observation": f"Quan sát cảnh {index + 1}",
                    "evidence": [
                        f"keyframe:{role}",
                        f"transcript:{index * 0.5:.1f}-{index * 0.5 + 0.4:.1f}",
                    ],
                }
                for index, role in enumerate(roles)
            ],
            "sfx_events": [
                {
                    "label": "whoosh",
                    "start_sec": 0.2,
                    "end_sec": 0.5,
                    "confidence": 0.72,
                    "basis": "waveform_and_listening_estimate",
                }
            ],
            "lighting_estimate": {
                "estimate_label": "VISUAL_ESTIMATE",
                "key_light_kelvin": 4500,
                "fill_light_kelvin": 4000,
                "rim_rgb": "#00AACC",
                "confidence": 0.61,
                "evidence_keyframes": ["hook_0.5s", "solution_55pct"],
            },
            "mermaid_diagram": "graph TD\n  K[Key 4500K] --> P[Product]",
            "analyst_notes": "Thông số ánh sáng là ước tính thị giác từ video nén.",
        }

    def test_validator_accepts_observed_manifest_with_real_paths(self) -> None:
        result = VerifiedManifestValidator(self.root).validate(self.valid_manifest())
        self.assertEqual(result["video_id"], VIDEO_ID)
        self.assertEqual(result["creator"]["handle"], "koc_verified")

    def test_validator_rejects_non_19_digit_id(self) -> None:
        manifest = self.valid_manifest()
        manifest["video_id"] = "v_tech_001"
        with self.assertRaisesRegex(ManifestValidationError, "19 chữ số"):
            VerifiedManifestValidator(self.root).validate(manifest)

    def test_validator_rejects_url_id_mismatch(self) -> None:
        manifest = self.valid_manifest()
        manifest["canonical_url"] = "https://www.tiktok.com/@koc_verified/video/7390000000000000000"
        with self.assertRaisesRegex(ManifestValidationError, "không khớp"):
            VerifiedManifestValidator(self.root).validate(manifest)

    def test_validator_rejects_seller_or_synthetic_provenance(self) -> None:
        seller = self.valid_manifest()
        seller["creator"]["classification"] = "BRAND_SELLER"
        with self.assertRaisesRegex(ManifestValidationError, "AFFILIATE_KOC"):
            VerifiedManifestValidator(self.root).validate(seller)

        synthetic = self.valid_manifest()
        synthetic["provenance_type"] = "SYNTHETIC"
        with self.assertRaisesRegex(ManifestValidationError, "OBSERVED"):
            VerifiedManifestValidator(self.root).validate(synthetic)

    def test_validator_rejects_missing_commerce_values_and_proof(self) -> None:
        manifest = self.valid_manifest()
        manifest["commerce_snapshot"]["orders"] = None
        manifest["commerce_snapshot"]["evidence_paths"] = []
        with self.assertRaisesRegex(ManifestValidationError, "orders"):
            VerifiedManifestValidator(self.root).validate(manifest)

    def test_validator_rejects_paths_outside_workspace(self) -> None:
        manifest = self.valid_manifest()
        manifest["mp4_path"] = "../../outside.mp4"
        with self.assertRaisesRegex(ManifestValidationError, "workspace"):
            VerifiedManifestValidator(self.root).validate(manifest)

    def test_state_machine_cannot_skip_analysis_or_publication_gate(self) -> None:
        normalized = VerifiedManifestValidator(self.root).validate(self.valid_manifest())
        repo = VerifiedRepository(self.db_path)
        repo.initialize()
        repo.save_discovered(normalized)

        with self.assertRaisesRegex(PublicationGateError, "chuyển trạng thái"):
            repo.transition(VIDEO_ID, "PUBLISHED")

        repo.transition(VIDEO_ID, "MEDIA_READY")
        repo.transition(VIDEO_ID, "COMMERCE_VERIFIED")
        repo.transition(VIDEO_ID, "ANALYZED")

        with self.assertRaisesRegex(PublicationGateError, "artifact"):
            repo.transition(VIDEO_ID, "PUBLISHED")

    def test_keyframe_schedule_uses_exact_requested_markers(self) -> None:
        schedule = build_keyframe_schedule(40.0, cta_timestamp=37.25)
        self.assertEqual(
            schedule,
            {
                "hook_0.5s": 0.5,
                "text_1.5s": 1.5,
                "hook_climax_3.0s": 3.0,
                "problem_25pct": 10.0,
                "solution_55pct": 22.0,
                "cta": 37.25,
            },
        )

    def test_media_processor_extracts_six_real_frames_contact_sheet_and_wav(self) -> None:
        mp4_path = self.root / "data/raw_videos" / f"{VIDEO_ID}.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-f",
                "lavfi",
                "-i",
                "testsrc2=size=360x640:rate=25:duration=4",
                "-f",
                "lavfi",
                "-i",
                "sine=frequency=440:sample_rate=48000:duration=4",
                "-shortest",
                "-c:v",
                "libx264",
                "-c:a",
                "aac",
                "-y",
                str(mp4_path),
            ],
            check=True,
        )
        normalized = VerifiedManifestValidator(self.root).validate(self.valid_manifest())
        metadata = probe_video(mp4_path)
        self.assertGreaterEqual(metadata["duration_seconds"], 3.9)
        self.assertTrue(metadata["has_audio"])

        repo = VerifiedRepository(self.db_path)
        repo.initialize()
        repo.save_discovered(normalized)
        result = VerifiedMediaProcessor(self.root, repo).process(normalized, transcriber=None)

        self.assertEqual(result["status"], "MEDIA_READY")
        self.assertEqual(len(result["keyframes"]), 6)
        self.assertTrue((self.root / result["contact_sheet_path"]).is_file())
        self.assertTrue((self.root / result["audio_path"]).is_file())
        with repo.connect() as conn:
            artifacts = conn.execute(
                "SELECT artifact_type, COUNT(*) count FROM media_artifacts GROUP BY artifact_type"
            ).fetchall()
        self.assertEqual(
            {row["artifact_type"]: row["count"] for row in artifacts},
            {"AUDIO_WAV": 1, "CONTACT_SHEET": 1, "KEYFRAME": 6},
        )
        resumed = load_media_ready_summary(repo, self.root, VIDEO_ID)
        self.assertEqual(resumed["status"], "MEDIA_READY")
        self.assertEqual(resumed["audio_path"], result["audio_path"])

        (self.root / result["audio_path"]).write_bytes(b"tampered")
        self.assertIn("hash_mismatch:audio_wav", repo.publication_issues(VIDEO_ID))

    def test_probe_rejects_corrupt_or_too_short_media(self) -> None:
        corrupt = self.root / "data/raw_videos/corrupt.mp4"
        corrupt.write_bytes(b"not-a-video")
        with self.assertRaisesRegex(ManifestValidationError, "FFprobe"):
            probe_video(corrupt)

    def test_whisper_normalizer_uses_only_timestamped_model_output(self) -> None:
        result = normalize_whisper_transcript(
            {
                "text": "Đây là lời nói thật trong audio",
                "segments": [
                    {"start": 0.0, "end": 1.0, "text": "Đây là lời nói", "avg_logprob": -0.2},
                    {"start": 1.2, "end": 2.2, "text": "thật trong audio", "avg_logprob": -1.4},
                ],
            },
            duration_seconds=4.0,
            model_name="mlx-community/whisper-large-v3-turbo",
        )
        self.assertEqual(result["full_text"], "Đây là lời nói thật trong audio")
        self.assertEqual(result["uncertain_segments"], 1)
        self.assertGreater(result["speech_wpm"], result["delivery_wpm"])

        with self.assertRaisesRegex(ManifestValidationError, "segments"):
            normalize_whisper_transcript(
                {"text": "Caption không được dùng thay transcript", "segments": []},
                duration_seconds=4.0,
                model_name="test",
            )

    def test_analysis_validator_requires_evidence_and_estimate_labels(self) -> None:
        normalized = validate_analysis_payload(self.valid_analysis(), VIDEO_ID, duration_seconds=10.0)
        self.assertEqual(len(normalized["cro_scenes"]), 6)
        self.assertEqual(normalized["lighting_estimate"]["estimate_label"], "VISUAL_ESTIMATE")

        invalid = self.valid_analysis()
        invalid["lighting_estimate"]["estimate_label"] = "EXACT_CAMERA_METADATA"
        invalid["cro_scenes"][0]["evidence"] = []
        with self.assertRaises(ManifestValidationError):
            validate_analysis_payload(invalid, VIDEO_ID, duration_seconds=10.0)

        unsafe_mermaid = self.valid_analysis()
        unsafe_mermaid["mermaid_diagram"] = "graph TD\n  click K javascript:alert(1)"
        with self.assertRaisesRegex(ManifestValidationError, "Mermaid"):
            validate_analysis_payload(unsafe_mermaid, VIDEO_ID, duration_seconds=10.0)

    def test_partial_export_writes_video_markdown_only_after_all_gates(self) -> None:
        mp4_path = self.root / "data/raw_videos" / f"{VIDEO_ID}.mp4"
        subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "error",
                "-f", "lavfi", "-i", "testsrc2=size=360x640:rate=25:duration=4",
                "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=4",
                "-shortest", "-c:v", "libx264", "-c:a", "aac", "-y", str(mp4_path),
            ],
            check=True,
        )
        manifest = VerifiedManifestValidator(self.root).validate(self.valid_manifest())
        repo = VerifiedRepository(self.db_path)
        repo.initialize()
        repo.save_discovered(manifest)
        media = VerifiedMediaProcessor(self.root, repo).process(manifest)
        transcript = normalize_whisper_transcript(
            {
                "text": "Lời thoại được bóc từ audio",
                "segments": [{"start": 0.0, "end": 2.0, "text": "Lời thoại được bóc từ audio", "avg_logprob": -0.2}],
            },
            duration_seconds=media["metadata"]["duration_seconds"],
            model_name="mlx-community/whisper-large-v3-turbo",
        )
        repo.save_transcript(VIDEO_ID, transcript)
        repo.transition(VIDEO_ID, "COMMERCE_VERIFIED")
        analysis = validate_analysis_payload(
            self.valid_analysis(), VIDEO_ID, media["metadata"]["duration_seconds"]
        )
        repo.save_analysis(VIDEO_ID, analysis)
        repo.transition(VIDEO_ID, "ANALYZED")
        repo.transition(VIDEO_ID, "PUBLISHED")

        result = export_verified_knowledge_base(
            self.db_path,
            self.root / "knowledge_base/verified",
            self.root,
            require_complete_dataset=False,
        )
        report_path = self.root / result["videos"][0]
        report = report_path.read_text(encoding="utf-8")
        self.assertIn(VIDEO_ID, report)
        self.assertIn("25,000,000", report)
        self.assertIn("VISUAL_ESTIMATE", report)
        self.assertIn("```mermaid", report)
        self.assertIn("not_observed", report)
        self.assertLess(report.index("text_1.5s"), report.index("problem_25pct"))

    def test_exporter_refuses_incomplete_dataset(self) -> None:
        repo = VerifiedRepository(self.db_path)
        repo.initialize()
        with self.assertRaisesRegex(PublicationGateError, "75"):
            export_verified_knowledge_base(
                db_path=self.db_path,
                output_dir=self.root / "knowledge_base/verified",
                project_root=self.root,
                require_complete_dataset=True,
            )

    def test_collect_never_falls_back_to_generated_video_id(self) -> None:
        result = collect_active_chrome_snapshot(
            runner=lambda _script: json.dumps(
                {
                    "url": "https://www.tiktok.com/@koc_verified",
                    "caption": "Profile only",
                    "challenge": False,
                    "login_required": False,
                }
            )
        )
        self.assertEqual(result["status"], "BLOCKED_EVIDENCE")
        self.assertNotIn("video_id", result.get("observed", {}))

    def test_collect_returns_partial_observed_public_metadata_without_commerce_claims(self) -> None:
        result = collect_active_chrome_snapshot(
            runner=lambda _script: json.dumps(
                {
                    "url": f"https://www.tiktok.com/@koc_verified/video/{VIDEO_ID}",
                    "caption": "Caption quan sát",
                    "play_count_text": "12.3K",
                    "like_count_text": "456",
                    "challenge": False,
                    "login_required": False,
                }
            )
        )
        self.assertEqual(result["status"], "PARTIAL_EVIDENCE")
        self.assertEqual(result["observed"]["video_id"], VIDEO_ID)
        self.assertIn("commerce_snapshot.gmv_vnd", result["missing"])

    def test_cli_help_exposes_verified_commands(self) -> None:
        result = subprocess.run(
            ["python3", "-m", "afflite.cli", "creator-intel", "--help"],
            cwd=self.root,
            capture_output=True,
            text=True,
            env={**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parents[1])},
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        for command in (
            "collect",
            "ingest-verified",
            "audit-verified",
            "export-verified",
            "research-summary",
            "list-patterns",
            "build-videofactory",
        ):
            self.assertIn(command, result.stdout)

    def test_cli_export_reports_publication_block_instead_of_unexpected_error(self) -> None:
        result = subprocess.run(
            ["python3", "-m", "afflite.cli", "creator-intel", "export-verified"],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("PUBLICATION_BLOCKED", result.stderr)
        self.assertNotIn("Unexpected Error", result.stderr)

    def test_legacy_database_defaults_stay_inside_quarantine_namespace(self) -> None:
        from afflite.creator_intelligence.db import DEFAULT_INTEL_DB_PATH
        from afflite.tiktok_creators_db import DEFAULT_TIKTOK_CREATORS_DB_PATH

        self.assertIn("/data/quarantine_mock/databases/", DEFAULT_INTEL_DB_PATH)
        self.assertIn("/data/quarantine_mock/databases/", DEFAULT_TIKTOK_CREATORS_DB_PATH)

    def test_repository_context_manager_closes_sqlite_connection(self) -> None:
        repo = VerifiedRepository(self.db_path)
        repo.initialize()
        connection = repo.connect()
        with connection:
            connection.execute("SELECT 1").fetchone()
        with self.assertRaisesRegex(Exception, "closed database"):
            connection.execute("SELECT 1").fetchone()

    def test_manual_review_marks_uncertain_without_replacing_model_text(self) -> None:
        normalized = VerifiedManifestValidator(self.root).validate(self.valid_manifest())
        repo = VerifiedRepository(self.db_path)
        repo.initialize()
        repo.save_discovered(normalized)
        repo.transition(VIDEO_ID, "MEDIA_READY")
        raw_text = "Cụm từ model nhận dạng cần nghe lại"
        repo.save_transcript(
            VIDEO_ID,
            {
                "model_name": "whisper-test",
                "language": "vi",
                "full_text": raw_text,
                "segments": [
                    {
                        "start": 0.0,
                        "end": 1.0,
                        "text": raw_text,
                        "confidence": 0.9,
                        "uncertain": False,
                    }
                ],
                "word_count": 8,
                "speech_wpm": 480.0,
                "delivery_wpm": 480.0,
                "uncertain_segments": 0,
            },
        )
        repo.flag_transcript_segments(VIDEO_ID, {0: "Nghi sai từ; không tự sửa."})
        with repo.connect() as conn:
            row = conn.execute(
                "SELECT full_text,segments_json,uncertain_segments FROM transcripts WHERE video_id=?",
                (VIDEO_ID,),
            ).fetchone()
        self.assertEqual(row["full_text"], raw_text)
        segment = json.loads(row["segments_json"])[0]
        self.assertEqual(segment["text"], raw_text)
        self.assertTrue(segment["uncertain"])
        self.assertEqual(row["uncertain_segments"], 1)

    def test_mlx_runtime_failure_is_a_media_ready_capability_error(self) -> None:
        wav = self.root / "data/audio.wav"
        wav.write_bytes(b"observed-audio")

        def fail_transcribe(*_args, **_kwargs):
            raise RuntimeError("No Metal device available")

        fake_module = SimpleNamespace(transcribe=fail_transcribe)
        with patch.dict("sys.modules", {"mlx_whisper": fake_module}):
            with self.assertRaisesRegex(ManifestValidationError, "giữ MEDIA_READY"):
                MLXWhisperTranscriber().transcribe(wav, 3.0)


if __name__ == "__main__":
    unittest.main()
