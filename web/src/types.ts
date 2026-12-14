export interface ProductItem {
  id: string;
  item_id: string;
  platform: string;
  product_name: string;
  shop_name?: string;
  shop_id?: string;
  price: number;
  original_price: number;
  discount_percentage: number;
  total_sold: number;
  rating_score: number;
  win_score: number;
  win_status: 'VÀO NGAY' | 'ĐANG HOT' | 'NÉ RA' | 'THEO DÕI' | string;
  price_tier: string;
  is_mall: boolean;
  is_deep_extracted: boolean;
  url?: string;
  keyword?: string;
  category?: string;
}

export interface ProductVariant {
  id: number;
  sku_name: string;
  connectivity?: string;
  power_type?: string;
  color?: string;
  price: number;
  stock_status: string;
}

export interface ProductReview {
  id: number;
  username: string;
  rating: number;
  review_date: string;
  variation_bought: string;
  review_text: string;
  has_media: number;
  media_type?: string;
  pain_point_tag?: string;
  objection_tag?: string;
  ai_usefulness_score?: number;
}

export interface PillarScore {
  name: string;
  score: number;
}

export interface ProductDetailResponse {
  product: Record<string, unknown>;
  variants: ProductVariant[];
  specifications: Record<string, unknown>[];
  reviews: ProductReview[];
  ai_insights: Record<string, unknown> | null;
  shop: Record<string, unknown> | null;
  pillars: PillarScore[];
}

export interface OverviewResponse {
  kpis: {
    deep_products: number;
    search_results: number;
    sweetspot_products: number;
    shops_audited: number;
    category_trends: number;
    hashtag_trends: number;
    market_pulse_categories: number;
    mcn_agencies: number;
    ai_videos: number;
    creators: number;
  };
  top_products: ProductItem[];
}

export interface StoryboardScene {
  scene: number;
  phase: string;
  visual: string;
  tts: string;
}

export interface HealthResponse {
  overall: string;
  databases: {
    name: string;
    path: string;
    status: string;
    size_kb: number;
  }[];
  chrome_bridge: Record<string, unknown>;
  videofactory_dir: string;
  videofactory_ready: boolean;
}
