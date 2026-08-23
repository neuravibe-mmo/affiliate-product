import os
import pytest
from afflite.tiktok_creators_db import init_tiktok_creators_db
from afflite.tiktok_creator_crawler import populate_seed_data_pool
from afflite.video_prompts import generate_creator_hook_video_storyboard


@pytest.fixture
def test_db(tmp_path):
    db_file = str(tmp_path / "test_tiktok_creators.db")
    init_tiktok_creators_db(db_file)
    populate_seed_data_pool(db_path=db_file, force=True)
    return db_file


def test_generate_creator_hook_storyboard_existing_creator(test_db):
    """Test generating 6-scene CRO storyboard using an existing creator CID."""
    storyboard = generate_creator_hook_video_storyboard(
        creator_cid="cid_vn_cr_001",
        db_path=test_db,
    )
    assert storyboard["status"] == "SUCCESS"
    assert "scenes" in storyboard
    assert len(storyboard["scenes"]) == 6
    assert "creator_hook" in storyboard
    assert len(storyboard["creator_hook"]) > 0
    assert storyboard["creator_handle"] == "beautyqueen.vn"
    assert "Serum Centella B5" in storyboard["product_name"]
    assert "target_roas" in storyboard

    # Verify scene breakdown
    scenes = storyboard["scenes"]
    assert scenes[0]["scene_num"] == 1
    assert scenes[0]["duration"] == "3s"
    assert scenes[1]["scene_num"] == 2
    assert scenes[1]["duration"] == "6s"
    assert scenes[2]["scene_num"] == 3
    assert scenes[2]["duration"] == "10s"
    assert scenes[3]["scene_num"] == 4
    assert scenes[3]["duration"] == "10s"
    assert scenes[4]["scene_num"] == 5
    assert scenes[4]["duration"] == "8s"
    assert scenes[5]["scene_num"] == 6
    assert scenes[5]["duration"] == "8s"


def test_generate_creator_hook_storyboard_custom_product(test_db):
    """Test generating storyboard for a creator with a custom product override."""
    custom_prod = "Đế Tản Nhiệt Nhôm Laptop Mini"
    storyboard = generate_creator_hook_video_storyboard(
        creator_cid="cid_vn_cr_003",
        product_name=custom_prod,
        db_path=test_db,
    )
    assert storyboard["status"] == "SUCCESS"
    assert storyboard["product_name"] == custom_prod
    assert storyboard["creator_handle"] == "techzone_vietnam"
    assert "target_roas" in storyboard
    assert len(storyboard["scenes"]) == 6
    # Ensure custom product is included in scene visual prompts or voiceovers
    scene_texts = " ".join(
        s.get("visual_prompt_veo", "") + " " + s.get("voiceover_vi", "")
        for s in storyboard["scenes"]
    )
    assert custom_prod in scene_texts


def test_generate_creator_hook_storyboard_by_handle(test_db):
    """Test generating storyboard using creator handle instead of CID."""
    storyboard = generate_creator_hook_video_storyboard(
        creator_cid="@anvat_saigon",
        db_path=test_db,
    )
    assert storyboard["status"] == "SUCCESS"
    assert storyboard["creator_handle"] == "anvat_saigon"
    assert len(storyboard["scenes"]) == 6
    assert "Bánh Tráng" in storyboard["product_name"] or "Ăn vặt" in storyboard["product_name"] or len(storyboard["product_name"]) > 0


def test_generate_creator_hook_storyboard_fallback(test_db):
    """Test graceful fallback when unknown CID is provided."""
    storyboard = generate_creator_hook_video_storyboard(
        creator_cid="unknown_cid_99999",
        db_path=test_db,
    )
    assert storyboard["status"] == "SUCCESS"
    assert "scenes" in storyboard
    assert len(storyboard["scenes"]) == 6
    assert "creator_hook" in storyboard
    assert "target_roas" in storyboard
    assert len(storyboard["product_name"]) > 0


def test_storyboard_cro_scene_structure(test_db):
    """Verify all 6 scenes meet VideoFactory and Veo 3.1 CRO specifications."""
    storyboard = generate_creator_hook_video_storyboard(
        creator_cid="cid_vn_cr_005",
        db_path=test_db,
    )
    assert storyboard["status"] == "SUCCESS"
    scenes = storyboard["scenes"]
    assert len(scenes) == 6

    expected_shot_types = [
        "Creator AI Hook",
        "Hero Product Showcase",
        "Core Benefit & Pain Point Elimination",
        "Creator Endorsement & Social Proof",
        "Variant Options & Price Anchor",
        "Urgency CTA & Cart Link Click",
    ]

    for i, scene in enumerate(scenes):
        assert "scene_num" in scene
        assert "duration" in scene
        assert "shot_type" in scene
        assert "visual_prompt_veo" in scene
        assert "voiceover_vi" in scene
        assert "caption" in scene
        assert "sfx" in scene
        assert any(exp in scene["shot_type"] for exp in expected_shot_types[i].split(" & "))
