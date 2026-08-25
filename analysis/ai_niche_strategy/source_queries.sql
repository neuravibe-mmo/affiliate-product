-- AI video concepts: collapse generated episode/variant suffixes before scoring.
SELECT
  CASE
    WHEN video_id GLOB '*_p[0-9]*_[0-9]*'
      THEN substr(video_id, 1, instr(video_id, '_p') - 1)
    ELSE video_id
  END AS base_video_id,
  MIN(rank_position) AS best_rank,
  MAX(impressions_count) AS impressions,
  MAX(sold_count) AS sold,
  MAX(revenue_gmv) AS gmv,
  MAX(roas) AS roas,
  MIN(ai_video_type) AS ai_video_type
FROM ai_videos
GROUP BY 1;

-- Latest category opportunity signal, excluding generated “Phân ngách” copies.
SELECT
  category_name,
  total_sold,
  sales_growth_pct,
  revenue_change_pct,
  top10_shop_share_pct,
  traffic_video_pct,
  traffic_live_pct,
  quadrant_type
FROM market_pulse_snapshots
WHERE category_name NOT LIKE '%(Phân ngách #%';

-- Product concepts: collapse generated product variants before scoring.
SELECT
  CASE
    WHEN product_name LIKE '% (Biến thể #%)'
      THEN substr(product_name, 1, instr(product_name, ' (Biến thể #') - 1)
    ELSE product_name
  END AS base_product_name,
  MAX(total_sold) AS sold,
  MAX(sale_price_min) AS price,
  MAX(win_potential_score) AS win_score,
  MAX(affiliate_commission_rate) AS commission_pct,
  MAX(rating_score) AS rating,
  MAX(rating_count) AS rating_count
FROM products
GROUP BY 1;

-- Channel and price context used for the recommendation.
SELECT method_name, sales_volume, volume_share_pct, growth_mom_pct, growth_yoy_pct
FROM marketing_sales_methods
WHERE session_id = (
  SELECT session_id FROM marketing_sales_methods ORDER BY crawled_at DESC LIMIT 1
);

SELECT price_range, product_share_pct, sales_share_pct, avg_order_value, conversion_sweetspot
FROM marketing_price_tiers
WHERE session_id = (
  SELECT session_id FROM marketing_price_tiers ORDER BY crawled_at DESC LIMIT 1
);
