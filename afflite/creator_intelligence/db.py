#!/usr/bin/env python3
"""
Creator Video Intelligence Database Management
Legacy/mock database file: data/quarantine_mock/databases/creator_video_intelligence.db
"""
import os
import json
import sqlite3
from typing import List, Dict, Optional, Any

DEFAULT_INTEL_DB_PATH = "/Volumes/Agency/Products/data/quarantine_mock/databases/creator_video_intelligence.db"


def get_creator_intel_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    target_path = db_path or DEFAULT_INTEL_DB_PATH
    os.makedirs(os.path.dirname(os.path.abspath(target_path)), exist_ok=True)
    conn = sqlite3.connect(target_path, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 30000;")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    return conn


def init_creator_intel_db(db_path: Optional[str] = None) -> None:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()

    # 1. Creators Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS creators (
        creator_id TEXT PRIMARY KEY,
        handle TEXT NOT NULL UNIQUE,
        nickname TEXT,
        gender_persona TEXT DEFAULT 'male',
        niche_category TEXT NOT NULL, -- Tech, Workspace, SmartHome, Cleaning, FoodBeverage
        avatar_url TEXT,
        bio TEXT,
        followers_count INTEGER DEFAULT 0,
        estimated_monthly_gmv REAL DEFAULT 0.0,
        video_style_tags TEXT, -- JSON array: ["minimalist", "asmr", "high_pacing", "technical"]
        source_type TEXT DEFAULT 'BENCHMARK_SYNTHESIZED', -- 'REAL_CRAWLED' vs 'BENCHMARK_SYNTHESIZED'
        profile_url TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 2. Creator Top 10 Videos Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS creator_top_videos (
        video_id TEXT PRIMARY KEY,
        creator_id TEXT NOT NULL,
        video_url TEXT,
        title TEXT,
        duration_seconds REAL DEFAULT 0.0,
        view_count INTEGER DEFAULT 0,
        like_count INTEGER DEFAULT 0,
        comment_count INTEGER DEFAULT 0,
        share_count INTEGER DEFAULT 0,
        save_count INTEGER DEFAULT 0,
        estimated_sales_gmv REAL DEFAULT 0.0,
        conversion_score REAL DEFAULT 0.0,
        linked_product_name TEXT,
        linked_product_price REAL DEFAULT 0.0,
        published_at TEXT,
        source_type TEXT DEFAULT 'BENCHMARK_SYNTHESIZED', -- 'REAL_CRAWLED' vs 'BENCHMARK_SYNTHESIZED'
        proof_evidence TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (creator_id) REFERENCES creators(creator_id) ON DELETE CASCADE
    );
    """)

    # 3. Video Keyframes Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS video_keyframes (
        keyframe_id TEXT PRIMARY KEY,
        video_id TEXT NOT NULL,
        frame_role TEXT NOT NULL, -- 'hook_0.5s', 'hook_1.5s', 'hook_3.0s', 'problem_demo', 'solution_hero', 'cta_outro'
        timestamp_sec REAL NOT NULL,
        local_image_path TEXT NOT NULL,
        width INTEGER DEFAULT 1080,
        height INTEGER DEFAULT 1920,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (video_id) REFERENCES creator_top_videos(video_id) ON DELETE CASCADE
    );
    """)

    # 4. Video Hook Intelligence Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS video_hook_intelligence (
        video_id TEXT PRIMARY KEY,
        hook_archetype TEXT NOT NULL, -- Problem-Agitate, Curiosity-Gap, Shock-Claim, ASMR-Trigger, Mistake-Warning, Before-After
        visual_hook_description TEXT,
        audio_hook_transcript TEXT,
        text_overlay_hook TEXT,
        text_typography TEXT, -- JSON object
        hook_retention_trigger TEXT,
        hook_rating_score REAL DEFAULT 0.0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (video_id) REFERENCES creator_top_videos(video_id) ON DELETE CASCADE
    );
    """)

    # 5. Video Spatial Setup & Framing Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS video_spatial_setups (
        video_id TEXT PRIMARY KEY,
        environment_type TEXT,
        lighting_scheme TEXT,
        key_light_direction TEXT,
        ambient_rgb_colors TEXT, -- JSON array
        camera_framing TEXT,
        camera_movement TEXT,
        product_placement TEXT,
        background_props TEXT, -- JSON array
        depth_of_field TEXT,
        color_grade_palette TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (video_id) REFERENCES creator_top_videos(video_id) ON DELETE CASCADE
    );
    """)

    # 6. Video Editing & Pacing Blueprint Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS video_editing_blueprints (
        video_id TEXT PRIMARY KEY,
        average_shot_length_sec REAL DEFAULT 1.5,
        total_cuts_count INTEGER DEFAULT 0,
        broll_to_aroll_ratio REAL DEFAULT 0.7,
        transition_techniques TEXT, -- JSON array
        sfx_sound_cues TEXT, -- JSON array
        bgm_genre TEXT,
        bgm_tempo_bpm INTEGER DEFAULT 120,
        subtitle_style TEXT,
        cro_cta_technique TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (video_id) REFERENCES creator_top_videos(video_id) ON DELETE CASCADE
    );
    """)

    # 7. Niche Benchmarks Summary Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS niche_benchmarks (
        niche_key TEXT PRIMARY KEY,
        niche_display_name TEXT NOT NULL,
        target_persona TEXT DEFAULT 'male',
        top_hook_archetypes TEXT, -- JSON array
        dominant_lighting TEXT,
        dominant_camera_angle TEXT,
        optimal_asl_sec REAL DEFAULT 1.4,
        top_selling_product_types TEXT, -- JSON array
        avg_video_duration_sec REAL DEFAULT 45.0,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 8. Autoresearch Experiments Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS autoresearch_experiments (
        experiment_id TEXT PRIMARY KEY,
        epoch INTEGER DEFAULT 0,
        niche TEXT NOT NULL,
        target_product TEXT NOT NULL,
        hypothesis_title TEXT NOT NULL,
        hypothesis_details TEXT, -- JSON
        candidate_storyboard TEXT, -- JSON
        win_index_score REAL DEFAULT 0.0,
        hook_score REAL DEFAULT 0.0,
        spatial_score REAL DEFAULT 0.0,
        pacing_score REAL DEFAULT 0.0,
        cro_score REAL DEFAULT 0.0,
        baseline_score REAL DEFAULT 0.0,
        score_delta REAL DEFAULT 0.0,
        decision TEXT DEFAULT 'BASELINE', -- 'COMMITTED_WINNER', 'REVERTED_REGRESSION', 'BASELINE'
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 9. Winning Heuristics Pool (Accumulated Knowledge Vault)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS winning_heuristics_pool (
        heuristic_id TEXT PRIMARY KEY,
        niche TEXT NOT NULL,
        domain_pillar TEXT NOT NULL, -- 'HOOK', 'SPATIAL', 'PACING', 'CRO', 'MULTIMODAL'
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        evidence_experiment_id TEXT,
        score_impact REAL DEFAULT 0.0,
        confidence_score REAL DEFAULT 1.0,
        times_validated INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 10. Failed Anti-Patterns (Mistake Avoidance Vault)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS failed_anti_patterns (
        pattern_id TEXT PRIMARY KEY,
        niche TEXT NOT NULL,
        domain_pillar TEXT NOT NULL,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        penalty_score REAL DEFAULT 0.0,
        avoidance_rule TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 11. Niche Meta-Learnings Summary Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS niche_meta_learnings (
        niche TEXT PRIMARY KEY,
        total_experiments_run INTEGER DEFAULT 0,
        winning_recipes_count INTEGER DEFAULT 0,
        current_best_win_index REAL DEFAULT 0.0,
        optimal_hook_formula TEXT,
        optimal_spatial_setup TEXT,
        optimal_pacing_tempo TEXT,
        optimal_cro_cta TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Create Indexes
    cur.execute("CREATE INDEX IF NOT EXISTS idx_creators_niche ON creators(niche_category);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_videos_creator ON creator_top_videos(creator_id);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_keyframes_video ON video_keyframes(video_id);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_hook_archetype ON video_hook_intelligence(hook_archetype);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_ar_exp_niche ON autoresearch_experiments(niche);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_win_heur_niche ON winning_heuristics_pool(niche);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_anti_pat_niche ON failed_anti_patterns(niche);")

    conn.commit()
    conn.close()


def save_creator(data: Dict[str, Any], db_path: Optional[str] = None) -> None:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    video_style_tags = data.get("video_style_tags")
    if isinstance(video_style_tags, list):
        video_style_tags = json.dumps(video_style_tags, ensure_ascii=False)

    cur.execute("""
    INSERT INTO creators (
        creator_id, handle, nickname, gender_persona, niche_category,
        avatar_url, bio, followers_count, estimated_monthly_gmv, video_style_tags,
        source_type, profile_url
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(handle) DO UPDATE SET
        nickname=excluded.nickname,
        gender_persona=excluded.gender_persona,
        niche_category=excluded.niche_category,
        avatar_url=excluded.avatar_url,
        bio=excluded.bio,
        followers_count=excluded.followers_count,
        estimated_monthly_gmv=excluded.estimated_monthly_gmv,
        video_style_tags=excluded.video_style_tags,
        source_type=excluded.source_type,
        profile_url=excluded.profile_url;
    """, (
        data["creator_id"],
        data["handle"],
        data.get("nickname"),
        data.get("gender_persona", "male"),
        data["niche_category"],
        data.get("avatar_url"),
        data.get("bio"),
        data.get("followers_count", 0),
        data.get("estimated_monthly_gmv", 0.0),
        video_style_tags,
        data.get("source_type", "BENCHMARK_SYNTHESIZED"),
        data.get("profile_url", f"https://www.tiktok.com/@{data['handle']}")
    ))
    conn.commit()
    conn.close()


def save_video(data: Dict[str, Any], db_path: Optional[str] = None) -> None:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO creator_top_videos (
        video_id, creator_id, video_url, title, duration_seconds,
        view_count, like_count, comment_count, share_count, save_count,
        estimated_sales_gmv, conversion_score, linked_product_name,
        linked_product_price, published_at, source_type, proof_evidence
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(video_id) DO UPDATE SET
        creator_id=excluded.creator_id,
        video_url=excluded.video_url,
        title=excluded.title,
        duration_seconds=excluded.duration_seconds,
        view_count=excluded.view_count,
        like_count=excluded.like_count,
        comment_count=excluded.comment_count,
        share_count=excluded.share_count,
        save_count=excluded.save_count,
        estimated_sales_gmv=excluded.estimated_sales_gmv,
        conversion_score=excluded.conversion_score,
        linked_product_name=excluded.linked_product_name,
        linked_product_price=excluded.linked_product_price,
        published_at=excluded.published_at,
        source_type=excluded.source_type,
        proof_evidence=excluded.proof_evidence;
    """, (
        data["video_id"],
        data["creator_id"],
        data.get("video_url"),
        data["title"],
        data.get("duration_seconds", 0.0),
        data.get("view_count", 0),
        data.get("like_count", 0),
        data.get("comment_count", 0),
        data.get("share_count", 0),
        data.get("save_count", 0),
        data.get("estimated_sales_gmv", 0.0),
        data.get("conversion_score", 0.0),
        data.get("linked_product_name"),
        data.get("linked_product_price", 0.0),
        data.get("published_at"),
        data.get("source_type", "BENCHMARK_SYNTHESIZED"),
        data.get("proof_evidence")
    ))
    conn.commit()
    conn.close()


def save_keyframe(data: Dict[str, Any], db_path: Optional[str] = None) -> None:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO video_keyframes (
        keyframe_id, video_id, frame_role, timestamp_sec, local_image_path, width, height
    ) VALUES (?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(keyframe_id) DO UPDATE SET
        video_id=excluded.video_id,
        frame_role=excluded.frame_role,
        timestamp_sec=excluded.timestamp_sec,
        local_image_path=excluded.local_image_path,
        width=excluded.width,
        height=excluded.height;
    """, (
        data["keyframe_id"],
        data["video_id"],
        data["frame_role"],
        data["timestamp_sec"],
        data["local_image_path"],
        data.get("width", 1080),
        data.get("height", 1920)
    ))
    conn.commit()
    conn.close()


def save_hook_intelligence(data: Dict[str, Any], db_path: Optional[str] = None) -> None:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    text_typography = data.get("text_typography")
    if isinstance(text_typography, dict):
        text_typography = json.dumps(text_typography, ensure_ascii=False)

    cur.execute("""
    INSERT INTO video_hook_intelligence (
        video_id, hook_archetype, visual_hook_description,
        audio_hook_transcript, text_overlay_hook, text_typography,
        hook_retention_trigger, hook_rating_score
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(video_id) DO UPDATE SET
        hook_archetype=excluded.hook_archetype,
        visual_hook_description=excluded.visual_hook_description,
        audio_hook_transcript=excluded.audio_hook_transcript,
        text_overlay_hook=excluded.text_overlay_hook,
        text_typography=excluded.text_typography,
        hook_retention_trigger=excluded.hook_retention_trigger,
        hook_rating_score=excluded.hook_rating_score;
    """, (
        data["video_id"],
        data["hook_archetype"],
        data.get("visual_hook_description"),
        data.get("audio_hook_transcript"),
        data.get("text_overlay_hook"),
        text_typography,
        data.get("hook_retention_trigger"),
        data.get("hook_rating_score", 0.0)
    ))
    conn.commit()
    conn.close()


def save_spatial_setup(data: Dict[str, Any], db_path: Optional[str] = None) -> None:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    ambient_rgb_colors = data.get("ambient_rgb_colors")
    if isinstance(ambient_rgb_colors, list):
        ambient_rgb_colors = json.dumps(ambient_rgb_colors, ensure_ascii=False)
    background_props = data.get("background_props")
    if isinstance(background_props, list):
        background_props = json.dumps(background_props, ensure_ascii=False)

    cur.execute("""
    INSERT INTO video_spatial_setups (
        video_id, environment_type, lighting_scheme, key_light_direction,
        ambient_rgb_colors, camera_framing, camera_movement,
        product_placement, background_props, depth_of_field, color_grade_palette
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(video_id) DO UPDATE SET
        environment_type=excluded.environment_type,
        lighting_scheme=excluded.lighting_scheme,
        key_light_direction=excluded.key_light_direction,
        ambient_rgb_colors=excluded.ambient_rgb_colors,
        camera_framing=excluded.camera_framing,
        camera_movement=excluded.camera_movement,
        product_placement=excluded.product_placement,
        background_props=excluded.background_props,
        depth_of_field=excluded.depth_of_field,
        color_grade_palette=excluded.color_grade_palette;
    """, (
        data["video_id"],
        data.get("environment_type"),
        data.get("lighting_scheme"),
        data.get("key_light_direction"),
        ambient_rgb_colors,
        data.get("camera_framing"),
        data.get("camera_movement"),
        data.get("product_placement"),
        background_props,
        data.get("depth_of_field"),
        data.get("color_grade_palette")
    ))
    conn.commit()
    conn.close()


def save_editing_blueprint(data: Dict[str, Any], db_path: Optional[str] = None) -> None:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    transition_techniques = data.get("transition_techniques")
    if isinstance(transition_techniques, list):
        transition_techniques = json.dumps(transition_techniques, ensure_ascii=False)
    sfx_sound_cues = data.get("sfx_sound_cues")
    if isinstance(sfx_sound_cues, list):
        sfx_sound_cues = json.dumps(sfx_sound_cues, ensure_ascii=False)

    cur.execute("""
    INSERT INTO video_editing_blueprints (
        video_id, average_shot_length_sec, total_cuts_count,
        broll_to_aroll_ratio, transition_techniques, sfx_sound_cues,
        bgm_genre, bgm_tempo_bpm, subtitle_style, cro_cta_technique
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(video_id) DO UPDATE SET
        average_shot_length_sec=excluded.average_shot_length_sec,
        total_cuts_count=excluded.total_cuts_count,
        broll_to_aroll_ratio=excluded.broll_to_aroll_ratio,
        transition_techniques=excluded.transition_techniques,
        sfx_sound_cues=excluded.sfx_sound_cues,
        bgm_genre=excluded.bgm_genre,
        bgm_tempo_bpm=excluded.bgm_tempo_bpm,
        subtitle_style=excluded.subtitle_style,
        cro_cta_technique=excluded.cro_cta_technique;
    """, (
        data["video_id"],
        data.get("average_shot_length_sec", 1.5),
        data.get("total_cuts_count", 0),
        data.get("broll_to_aroll_ratio", 0.7),
        transition_techniques,
        sfx_sound_cues,
        data.get("bgm_genre"),
        data.get("bgm_tempo_bpm", 120),
        data.get("subtitle_style"),
        data.get("cro_cta_technique")
    ))
    conn.commit()
    conn.close()


def save_niche_benchmark(data: Dict[str, Any], db_path: Optional[str] = None) -> None:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    top_hook_archetypes = data.get("top_hook_archetypes")
    if isinstance(top_hook_archetypes, list):
        top_hook_archetypes = json.dumps(top_hook_archetypes, ensure_ascii=False)
    top_selling_product_types = data.get("top_selling_product_types")
    if isinstance(top_selling_product_types, list):
        top_selling_product_types = json.dumps(top_selling_product_types, ensure_ascii=False)

    cur.execute("""
    INSERT INTO niche_benchmarks (
        niche_key, niche_display_name, target_persona, top_hook_archetypes,
        dominant_lighting, dominant_camera_angle, optimal_asl_sec,
        top_selling_product_types, avg_video_duration_sec
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(niche_key) DO UPDATE SET
        niche_display_name=excluded.niche_display_name,
        target_persona=excluded.target_persona,
        top_hook_archetypes=excluded.top_hook_archetypes,
        dominant_lighting=excluded.dominant_lighting,
        dominant_camera_angle=excluded.dominant_camera_angle,
        optimal_asl_sec=excluded.optimal_asl_sec,
        top_selling_product_types=excluded.top_selling_product_types,
        avg_video_duration_sec=excluded.avg_video_duration_sec;
    """, (
        data["niche_key"],
        data["niche_display_name"],
        data.get("target_persona", "male"),
        top_hook_archetypes,
        data.get("dominant_lighting"),
        data.get("dominant_camera_angle"),
        data.get("optimal_asl_sec", 1.4),
        top_selling_product_types,
        data.get("avg_video_duration_sec", 45.0)
    ))
    conn.commit()
    conn.close()


def get_all_creators(niche: Optional[str] = None, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    if niche:
        cur.execute("SELECT * FROM creators WHERE niche_category = ? ORDER BY followers_count DESC", (niche,))
    else:
        cur.execute("SELECT * FROM creators ORDER BY estimated_monthly_gmv DESC, followers_count DESC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_top_videos_by_creator(creator_id: str, limit: int = 10, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    cur.execute("""
    SELECT * FROM creator_top_videos
    WHERE creator_id = ?
    ORDER BY (view_count * 0.3 + like_count * 0.2 + estimated_sales_gmv * 0.5) DESC
    LIMIT ?
    """, (creator_id, limit))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_video_full_intelligence(video_id: str, db_path: Optional[str] = None) -> Optional[Dict[str, Any]]:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()

    cur.execute("SELECT * FROM creator_top_videos WHERE video_id = ?", (video_id,))
    v_row = cur.fetchone()
    if not v_row:
        conn.close()
        return None
    video_data = dict(v_row)

    cur.execute("SELECT * FROM creators WHERE creator_id = ?", (video_data["creator_id"],))
    c_row = cur.fetchone()
    video_data["creator"] = dict(c_row) if c_row else None

    cur.execute("SELECT * FROM video_keyframes WHERE video_id = ? ORDER BY timestamp_sec ASC", (video_id,))
    video_data["keyframes"] = [dict(r) for r in cur.fetchall()]

    cur.execute("SELECT * FROM video_hook_intelligence WHERE video_id = ?", (video_id,))
    h_row = cur.fetchone()
    video_data["hook_intel"] = dict(h_row) if h_row else None

    cur.execute("SELECT * FROM video_spatial_setups WHERE video_id = ?", (video_id,))
    s_row = cur.fetchone()
    video_data["spatial_setup"] = dict(s_row) if s_row else None

    cur.execute("SELECT * FROM video_editing_blueprints WHERE video_id = ?", (video_id,))
    e_row = cur.fetchone()
    video_data["editing_blueprint"] = dict(e_row) if e_row else None

    conn.close()
    return video_data


# --- AUTORESEARCH EXPERIENCE VAULT CRUD ---

def save_autoresearch_experiment(data: Dict[str, Any], db_path: Optional[str] = None) -> None:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    hypo_details = data.get("hypothesis_details")
    if isinstance(hypo_details, dict):
        hypo_details = json.dumps(hypo_details, ensure_ascii=False)
    candidate_sb = data.get("candidate_storyboard")
    if isinstance(candidate_sb, dict):
        candidate_sb = json.dumps(candidate_sb, ensure_ascii=False)

    cur.execute("""
    INSERT INTO autoresearch_experiments (
        experiment_id, epoch, niche, target_product, hypothesis_title,
        hypothesis_details, candidate_storyboard, win_index_score,
        hook_score, spatial_score, pacing_score, cro_score,
        baseline_score, score_delta, decision
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(experiment_id) DO UPDATE SET
        win_index_score=excluded.win_index_score,
        decision=excluded.decision;
    """, (
        data["experiment_id"],
        data.get("epoch", 0),
        data["niche"],
        data["target_product"],
        data["hypothesis_title"],
        hypo_details,
        candidate_sb,
        data.get("win_index_score", 0.0),
        data.get("hook_score", 0.0),
        data.get("spatial_score", 0.0),
        data.get("pacing_score", 0.0),
        data.get("cro_score", 0.0),
        data.get("baseline_score", 0.0),
        data.get("score_delta", 0.0),
        data.get("decision", "BASELINE")
    ))
    conn.commit()
    conn.close()


def save_winning_heuristic(data: Dict[str, Any], db_path: Optional[str] = None) -> None:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO winning_heuristics_pool (
        heuristic_id, niche, domain_pillar, title, description,
        evidence_experiment_id, score_impact, confidence_score, times_validated
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(heuristic_id) DO UPDATE SET
        confidence_score=winning_heuristics_pool.confidence_score + 0.1,
        times_validated=winning_heuristics_pool.times_validated + 1;
    """, (
        data["heuristic_id"],
        data["niche"],
        data["domain_pillar"],
        data["title"],
        data["description"],
        data.get("evidence_experiment_id"),
        data.get("score_impact", 0.0),
        data.get("confidence_score", 1.0),
        data.get("times_validated", 1)
    ))
    conn.commit()
    conn.close()


def save_anti_pattern(data: Dict[str, Any], db_path: Optional[str] = None) -> None:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO failed_anti_patterns (
        pattern_id, niche, domain_pillar, title, description, penalty_score, avoidance_rule
    ) VALUES (?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(pattern_id) DO UPDATE SET
        penalty_score=excluded.penalty_score,
        avoidance_rule=excluded.avoidance_rule;
    """, (
        data["pattern_id"],
        data["niche"],
        data["domain_pillar"],
        data["title"],
        data["description"],
        data.get("penalty_score", 0.0),
        data["avoidance_rule"]
    ))
    conn.commit()
    conn.close()


def update_niche_meta_learning(data: Dict[str, Any], db_path: Optional[str] = None) -> None:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO niche_meta_learnings (
        niche, total_experiments_run, winning_recipes_count,
        current_best_win_index, optimal_hook_formula,
        optimal_spatial_setup, optimal_pacing_tempo, optimal_cro_cta
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(niche) DO UPDATE SET
        total_experiments_run=excluded.total_experiments_run,
        winning_recipes_count=excluded.winning_recipes_count,
        current_best_win_index=excluded.current_best_win_index,
        optimal_hook_formula=excluded.optimal_hook_formula,
        optimal_spatial_setup=excluded.optimal_spatial_setup,
        optimal_pacing_tempo=excluded.optimal_pacing_tempo,
        optimal_cro_cta=excluded.optimal_cro_cta,
        updated_at=CURRENT_TIMESTAMP;
    """, (
        data["niche"],
        data.get("total_experiments_run", 0),
        data.get("winning_recipes_count", 0),
        data.get("current_best_win_index", 0.0),
        data.get("optimal_hook_formula"),
        data.get("optimal_spatial_setup"),
        data.get("optimal_pacing_tempo"),
        data.get("optimal_cro_cta")
    ))
    conn.commit()
    conn.close()


def get_winning_heuristics(niche: Optional[str] = None, domain_pillar: Optional[str] = None, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    query = "SELECT * FROM winning_heuristics_pool WHERE 1=1"
    params = []
    if niche and niche != "all":
        query += " AND (niche = ? OR niche = 'all')"
        params.append(niche)
    if domain_pillar:
        query += " AND domain_pillar = ?"
        params.append(domain_pillar)
    query += " ORDER BY confidence_score DESC, score_impact DESC"
    cur.execute(query, params)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_failed_anti_patterns(niche: Optional[str] = None, domain_pillar: Optional[str] = None, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    query = "SELECT * FROM failed_anti_patterns WHERE 1=1"
    params = []
    if niche and niche != "all":
        query += " AND (niche = ? OR niche = 'all')"
        params.append(niche)
    if domain_pillar:
        query += " AND domain_pillar = ?"
        params.append(domain_pillar)
    query += " ORDER BY penalty_score DESC"
    cur.execute(query, params)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_niche_meta_learnings(niche: Optional[str] = None, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    if niche and niche != "all":
        cur.execute("SELECT * FROM niche_meta_learnings WHERE niche = ?", (niche,))
    else:
        cur.execute("SELECT * FROM niche_meta_learnings ORDER BY current_best_win_index DESC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_recent_experiments(niche: Optional[str] = None, limit: int = 50, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_creator_intel_connection(db_path)
    cur = conn.cursor()
    if niche and niche != "all":
        cur.execute("SELECT * FROM autoresearch_experiments WHERE niche = ? ORDER BY created_at DESC LIMIT ?", (niche, limit))
    else:
        cur.execute("SELECT * FROM autoresearch_experiments ORDER BY created_at DESC LIMIT ?", (limit,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows
