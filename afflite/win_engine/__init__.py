"""
afflite.win_engine: Datangon-Inspired Product Opportunity & Lifecycle Engine.
8-Pillar Scoring, 4-State Classification (VÀO NGAY, ĐANG HOT, NÉ RA, ĐANG GIẢM),
3-Tier Fallback, Policy Guard & VideoFactory Bridge Integration.
"""
from .classifier import evaluate_product
from .policy_guard import scan_policy_risk
from .indicators import (
    calculate_velocity_ratio,
    calculate_saturation_index,
    assess_ad_spending,
    calculate_commission_economics
)
from .imputation import impute_missing_product_fields
from .formatter import (
    render_terminal_product_card,
    export_opportunity_json,
    export_opportunity_markdown
)
from .cli import audit_product_cli, scan_opportunities_cli, explain_logic_cli

__all__ = [
    "evaluate_product",
    "scan_policy_risk",
    "calculate_velocity_ratio",
    "calculate_saturation_index",
    "assess_ad_spending",
    "calculate_commission_economics",
    "impute_missing_product_fields",
    "render_terminal_product_card",
    "export_opportunity_json",
    "export_opportunity_markdown",
    "audit_product_cli",
    "scan_opportunities_cli",
    "explain_logic_cli"
]
