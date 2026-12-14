const BASE = '/api';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(init?.headers || {}) },
    ...init,
  });
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(errText || `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getOverview: () => request<import('./types').OverviewResponse>('/overview'),
  getHealth: () => request<import('./types').HealthResponse>('/health'),
  triggerRepair: () => request<{ status: string; actions: string[] }>('/repair', { method: 'POST' }),
  listProducts: (params: { q?: string; platform?: string; price_tier?: string; min_score?: number; limit?: number }) => {
    const qs = new URLSearchParams();
    if (params.q) qs.set('q', params.q);
    if (params.platform) qs.set('platform', params.platform);
    if (params.price_tier) qs.set('price_tier', params.price_tier);
    if (params.min_score !== undefined) qs.set('min_score', String(params.min_score));
    if (params.limit !== undefined) qs.set('limit', String(params.limit));
    return request<{ total: number; items: import('./types').ProductItem[] }>(`/products?${qs.toString()}`);
  },
  getProductDetail: (id: string) => request<import('./types').ProductDetailResponse>(`/products/${encodeURIComponent(id)}`),
  runPipeline: (query: string, platform = 'all') =>
    request<{ query: string; platform: string; steps: { platform: string; count: number }[] }>('/pipeline', {
      method: 'POST',
      body: JSON.stringify({ query, platform }),
    }),
  listSellers: () => request<{ shops: Record<string, unknown>[]; vouchers: Record<string, unknown>[] }>('/sellers'),
  getHotlist: () => request<{ items: Record<string, unknown>[] }>('/fastmoss/hotlist'),
  getCategoryTrends: (q = '') =>
    request<{ items: Record<string, unknown>[] }>(`/fastmoss/category-trends?q=${encodeURIComponent(q)}`),
  getHashtagTrends: (q = '') =>
    request<{ items: Record<string, unknown>[] }>(`/fastmoss/hashtag-trends?q=${encodeURIComponent(q)}`),
  getMarketPulse: () => request<{ items: Record<string, unknown>[] }>('/fastmoss/market-pulse'),
  getMarketingStrategy: () =>
    request<{
      methods: Record<string, unknown>[];
      channels: Record<string, unknown>[];
      price_tiers: Record<string, unknown>[];
    }>('/fastmoss/marketing-strategy'),
  getMcn: (q = '') => request<{ items: Record<string, unknown>[] }>(`/fastmoss/mcn?q=${encodeURIComponent(q)}`),
  getAiVideos: () => request<{ items: Record<string, unknown>[] }>('/fastmoss/ai-videos'),
  getCreators: (q = '') =>
    request<{
      creators: Record<string, unknown>[];
      creator_videos: Record<string, unknown>[];
      verified_creators: Record<string, unknown>[];
      verified_videos: Record<string, unknown>[];
    }>(`/creators?q=${encodeURIComponent(q)}`),
  generateStoryboard: (payload: {
    product_id?: string;
    product_name: string;
    price?: number;
    target_audience?: string;
    pain_point?: string;
    usp?: string;
  }) =>
    request<{ product_name: string; duration_sec: number; scenes: import('./types').StoryboardScene[] }>(
      '/video/storyboard',
      { method: 'POST', body: JSON.stringify(payload) }
    ),
  getVideoProjects: () => request<{ projects: Record<string, unknown>[] }>('/video/projects'),
  runSql: (db: string, sql: string) =>
    request<{ columns: string[]; rows: Record<string, unknown>[]; count: number }>('/sql/query', {
      method: 'POST',
      body: JSON.stringify({ db, sql }),
    }),
};

export const formatVnd = (n: unknown) => {
  const num = Number(n || 0);
  return `${num.toLocaleString('vi-VN')}₫`;
};
