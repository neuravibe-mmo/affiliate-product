"""
Exceptions & Anomaly Detection: Handles edge cases such as flash sale spikes,
new product launches (< 7 days), fake rating spam, and numerical boundary clamps.
"""
from typing import Dict, Any, List, Optional

def sanitize_math_bounds(val: Any, min_val: float = 0.0, max_val: float = 100.0, default: float = 0.0) -> float:
    """Safely converts input to float and clamps within [min_val, max_val]."""
    try:
        f_val = float(val)
        if f_val != f_val:  # NaN check
            return default
        return max(min_val, min(max_val, f_val))
    except (ValueError, TypeError):
        return default

def detect_anomaly_spike(
    orders_30d: float,
    total_sold: float,
    recent_7d_orders: Optional[float] = None
) -> Dict[str, Any]:
    """
    Detects if 30-day orders are driven by a temporary flash sale or bot seeding anomaly
    rather than sustainable organic demand.
    """
    is_spike = False
    anomaly_reason = None
    
    # If 7-day orders represent 95%+ of 30-day orders with a sudden collapse
    if recent_7d_orders is not None and orders_30d > 500:
        if recent_7d_orders < (orders_30d * 0.05):
            is_spike = True
            anomaly_reason = "Đơn 30 ngày tập trung ở đợt Flash Sale cũ, 7 ngày gần nhất sụt giảm gần như về 0."

    return {
        "is_anomaly_spike": is_spike,
        "anomaly_reason": anomaly_reason
    }

def detect_early_emerging_product(
    total_sold: float,
    orders_30d: float,
    days_since_launch: Optional[int] = None
) -> Dict[str, Any]:
    """
    Detects newly listed products (< 7 to 14 days old) that have explosive early traction
    before 30-day metrics can fully stabilize.
    """
    is_new = False
    
    if days_since_launch is not None and days_since_launch <= 14:
        is_new = True
    elif total_sold > 0 and total_sold <= 1000 and orders_30d >= (total_sold * 0.8):
        # Almost all lifetime sales occurred in the last few days
        is_new = True

    return {
        "is_early_emerging": is_new,
        "emerging_note": "Sản phẩm mới ra mắt thị trường (< 14 ngày), tốc độ đón nhận sớm rất tốt." if is_new else None
    }
