"""
Creator Video Intelligence & Reverse-Engineering Package
Phase 1: Knowledge Base, Frame Extraction & Spatial Setup Extraction
Phase 2: Autoresearch Experience Accumulation & Self-Improving Evolutionary Loop
"""

from .db import (
    get_creator_intel_connection,
    init_creator_intel_db,
    save_creator,
    save_video,
    save_keyframe,
    save_hook_intelligence,
    save_spatial_setup,
    save_editing_blueprint,
    save_niche_benchmark,
    get_all_creators,
    get_top_videos_by_creator,
    get_video_full_intelligence,
    save_autoresearch_experiment,
    save_winning_heuristic,
    save_anti_pattern,
    update_niche_meta_learning,
    get_winning_heuristics,
    get_failed_anti_patterns,
    get_niche_meta_learnings,
    get_recent_experiments
)
from .frame_extractor import (
    extract_video_keyframes,
    generate_storyboard_contact_sheet
)
from .stt_transcriber import (
    extract_audio_from_video,
    reverse_engineer_stt_dialogue
)
from .script_styles import (
    SCRIPT_STYLE_REGISTRY,
    generate_cro_script_by_style
)
from .agy_analyzer import (
    analyze_video_frames_with_agy,
    batch_analyze_video_intelligence
)
from .dossier_exporter import (
    export_all_dossiers_and_playbooks,
    export_master_creator_index
)
from .autoresearch_bridge import (
    evaluate_candidate_storyboard,
    run_autoresearch_evolution_cycle
)
from .autoresearch_engine import (
    run_autoresearch_epoch,
    run_continuous_autoresearch_evolution
)
from .dashboard_generator import (
    generate_intelligence_html_dashboard
)
