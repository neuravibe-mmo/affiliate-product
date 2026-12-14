import React, { useEffect, useState } from 'react';
import {
  Search,
  Sparkles,
  ExternalLink,
  Star,
  ShoppingBag,
  X,
  Video,
  CheckCircle2,
  Flame,
  Play,
  Layers,
  MessageSquareQuote,
  Gauge,
} from 'lucide-react';
import { api, formatVnd } from '../api';
import type { OverviewResponse, ProductDetailResponse, ProductItem } from '../types';

interface Props {
  overview: OverviewResponse | null;
  onSendToVideo: (product: { name: string; price: number; id?: string }) => void;
  globalQuery: string;
}

const statusBadgeClass = (status: string) => {
  if (status === 'VÀO NGAY') return 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30';
  if (status === 'ĐANG HOT') return 'bg-amber-500/15 text-amber-400 border-amber-500/30';
  if (status === 'NÉ RA') return 'bg-rose-500/15 text-rose-400 border-rose-500/30';
  return 'bg-slate-700/40 text-slate-300 border-slate-600/40';
};

export const ProductsView: React.FC<Props> = ({ overview, onSendToVideo, globalQuery }) => {
  const [items, setItems] = useState<ProductItem[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [pipelineRunning, setPipelineRunning] = useState(false);
  const [pipelineMsg, setPipelineMsg] = useState('');

  const [query, setQuery] = useState(globalQuery);
  const [platform, setPlatform] = useState('all');
  const [priceTier, setPriceTier] = useState('all');
  const [minScore, setMinScore] = useState(0);

  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [detail, setDetail] = useState<ProductDetailResponse | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [drawerTab, setDrawerTab] = useState<'sku' | 'reviews' | 'pillars'>('sku');

  const fetchProducts = async (qOverride?: string) => {
    setLoading(true);
    try {
      const res = await api.listProducts({
        q: qOverride !== undefined ? qOverride : query,
        platform,
        price_tier: priceTier,
        min_score: minScore,
        limit: 60,
      });
      setItems(res.items);
      setTotal(res.total);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    setQuery(globalQuery);
    fetchProducts(globalQuery);
  }, [globalQuery]);

  useEffect(() => {
    fetchProducts();
  }, [platform, priceTier, minScore]);

  const handlePipeline = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setPipelineRunning(true);
    setPipelineMsg('');
    try {
      const res = await api.runPipeline(query.trim(), platform);
      const summary = res.steps.map((s) => `${s.platform}: ${s.count} SP`).join(' | ');
      setPipelineMsg(`Pipeline hoàn tất (${summary})`);
      await fetchProducts();
    } catch (err) {
      setPipelineMsg(`Lỗi: ${err instanceof Error ? err.message : String(err)}`);
    } finally {
      setPipelineRunning(false);
    }
  };

  const openDetail = async (item: ProductItem) => {
    setSelectedId(item.item_id || item.id);
    setDetailLoading(true);
    setDrawerTab('sku');
    try {
      const d = await api.getProductDetail(item.item_id || item.id);
      setDetail(d);
    } finally {
      setDetailLoading(false);
    }
  };

  const kpis = overview?.kpis;

  return (
    <div className="space-y-6">
      {/* KPI Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-[#111827] border border-[#1F2937] rounded-xl p-4">
          <div className="text-xs text-slate-400 uppercase tracking-wider">Tổng SP Đã Quét</div>
          <div className="mt-2 text-2xl font-bold text-white">{kpis?.search_results ?? items.length}</div>
          <div className="mt-1 text-xs text-indigo-400">{kpis?.deep_products ?? 0} SP bóc tách sâu SKU</div>
        </div>
        <div className="bg-[#111827] border border-[#1F2937] rounded-xl p-4">
          <div className="text-xs text-slate-400 uppercase tracking-wider">Vùng Giá Vàng (150k–500k)</div>
          <div className="mt-2 text-2xl font-bold text-emerald-400">{kpis?.sweetspot_products ?? 0}</div>
          <div className="mt-1 text-xs text-slate-400">Impulse Buy Sweetspot</div>
        </div>
        <div className="bg-[#111827] border border-[#1F2937] rounded-xl p-4">
          <div className="text-xs text-slate-400 uppercase tracking-wider">Ngành & Hashtag Hot</div>
          <div className="mt-2 text-2xl font-bold text-amber-400">
            {(kpis?.category_trends ?? 0) + (kpis?.hashtag_trends ?? 0)}
          </div>
          <div className="mt-1 text-xs text-slate-400">Từ FastMoss Intelligence</div>
        </div>
        <div className="bg-[#111827] border border-[#1F2937] rounded-xl p-4">
          <div className="text-xs text-slate-400 uppercase tracking-wider">MCN & Top AI Videos</div>
          <div className="mt-2 text-2xl font-bold text-orange-400">
            {(kpis?.mcn_agencies ?? 0)} / {(kpis?.ai_videos ?? 0)}
          </div>
          <div className="mt-1 text-xs text-slate-400">MCN Agencies / Video Patterns</div>
        </div>
      </div>

      {/* Search & Pipeline Bar */}
      <form
        onSubmit={handlePipeline}
        className="bg-[#111827] border border-[#1F2937] rounded-xl p-4 flex flex-col lg:flex-row gap-3 items-stretch lg:items-center"
      >
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Nhập từ khóa ngách (vd: đèn chiếu sáng, chuột công thái học, serum)..."
            className="w-full bg-[#0B0F19] border border-[#1F2937] rounded-lg pl-9 pr-3 py-2 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
          />
        </div>

        <select
          value={platform}
          onChange={(e) => setPlatform(e.target.value)}
          className="bg-[#0B0F19] border border-[#1F2937] rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
        >
          <option value="all">Tất cả sàn</option>
          <option value="shopee">Shopee</option>
          <option value="tiktok">TikTok Shop</option>
        </select>

        <select
          value={priceTier}
          onChange={(e) => setPriceTier(e.target.value)}
          className="bg-[#0B0F19] border border-[#1F2937] rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
        >
          <option value="all">Mọi phân khúc giá</option>
          <option value="sweetspot">Vùng vàng (150k–500k₫)</option>
          <option value="budget">Giá rẻ (&lt; 150k₫)</option>
          <option value="premium">High-Ticket (&gt; 500k₫)</option>
        </select>

        <select
          value={minScore}
          onChange={(e) => setMinScore(Number(e.target.value))}
          className="bg-[#0B0F19] border border-[#1F2937] rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
        >
          <option value={0}>Mọi Win Score</option>
          <option value={8}>Win Score ≥ 8.0</option>
          <option value={9}>Win Score ≥ 9.0</option>
        </select>

        <button
          type="button"
          onClick={() => fetchProducts()}
          className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-sm font-medium text-white transition cursor-pointer"
        >
          Lọc DB
        </button>

        <button
          type="submit"
          disabled={pipelineRunning}
          className="px-4 py-2 rounded-lg bg-orange-500 hover:bg-orange-400 disabled:opacity-50 text-sm font-semibold text-white flex items-center justify-center gap-1.5 transition cursor-pointer"
        >
          <Play className="w-4 h-4" />
          {pipelineRunning ? 'Đang quét...' : 'Chạy Pipeline'}
        </button>
      </form>

      {pipelineMsg && (
        <div className="bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-sm px-4 py-2.5 rounded-lg flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 shrink-0" />
          {pipelineMsg}
        </div>
      )}

      {/* Results Header */}
      <div className="flex items-center justify-between text-sm text-slate-400">
        <span>
          Hiển thị <strong className="text-white">{items.length}</strong> / {total} sản phẩm
        </span>
        {loading && <span className="text-indigo-400">Đang tải dữ liệu...</span>}
      </div>

      {/* Product Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {items.map((item) => (
          <div
            key={`${item.platform}-${item.item_id}-${item.id}`}
            className="bg-[#111827] border border-[#1F2937] hover:border-indigo-500/50 rounded-xl p-4 flex flex-col justify-between transition"
          >
            <div>
              <div className="flex items-center justify-between gap-2 mb-2.5">
                <div className="flex items-center gap-1.5">
                  <span
                    className={`text-[11px] font-semibold px-2 py-0.5 rounded-full border ${
                      item.platform.toLowerCase().includes('tiktok')
                        ? 'bg-pink-500/15 text-pink-300 border-pink-500/30'
                        : 'bg-orange-500/15 text-orange-300 border-orange-500/30'
                    }`}
                  >
                    {item.platform}
                  </span>
                  {item.is_mall && (
                    <span className="text-[11px] font-medium px-2 py-0.5 rounded-full bg-indigo-500/15 text-indigo-300 border border-indigo-500/30">
                      Mall
                    </span>
                  )}
                </div>
                <span className={`text-[11px] font-bold px-2 py-0.5 rounded-full border ${statusBadgeClass(item.win_status)}`}>
                  {item.win_status}
                </span>
              </div>

              <h3 className="text-sm font-semibold text-white line-clamp-2 min-h-[2.5rem]">{item.product_name}</h3>

              <div className="mt-3 flex items-baseline gap-2">
                <span className="text-lg font-bold text-orange-400">{formatVnd(item.price)}</span>
                {item.original_price > item.price && (
                  <span className="text-xs text-slate-500 line-through">{formatVnd(item.original_price)}</span>
                )}
                {item.discount_percentage > 0 && (
                  <span className="text-xs text-rose-400 font-medium">-{item.discount_percentage}%</span>
                )}
              </div>

              <div className="mt-3 grid grid-cols-3 gap-2 text-xs bg-[#0B0F19] border border-[#1F2937] rounded-lg p-2.5">
                <div>
                  <div className="text-slate-500">Đã bán</div>
                  <div className="font-semibold text-white mt-0.5">{item.total_sold.toLocaleString('vi-VN')}</div>
                </div>
                <div>
                  <div className="text-slate-500">Đánh giá</div>
                  <div className="font-semibold text-amber-400 mt-0.5 flex items-center gap-1">
                    <Star className="w-3 h-3 fill-amber-400" /> {item.rating_score}
                  </div>
                </div>
                <div>
                  <div className="text-slate-500">Win Score</div>
                  <div className="font-bold text-emerald-400 mt-0.5">{item.win_score}/10</div>
                </div>
              </div>

              {item.shop_name && (
                <div className="mt-2.5 text-xs text-slate-400 flex items-center gap-1.5 truncate">
                  <ShoppingBag className="w-3.5 h-3.5 text-slate-500 shrink-0" />
                  <span className="truncate">{item.shop_name}</span>
                </div>
              )}
            </div>

            <div className="mt-4 pt-3 border-t border-[#1F2937] flex items-center gap-2">
              <button
                onClick={() => openDetail(item)}
                className="flex-1 py-1.5 px-3 rounded-lg bg-indigo-600/20 hover:bg-indigo-600/30 border border-indigo-500/30 text-indigo-300 text-xs font-medium transition cursor-pointer"
              >
                Bóc tách SKU & Review
              </button>
              <button
                onClick={() => onSendToVideo({ name: item.product_name, price: item.price, id: item.item_id })}
                className="py-1.5 px-3 rounded-lg bg-orange-500/15 hover:bg-orange-500/25 border border-orange-500/30 text-orange-300 text-xs font-medium flex items-center gap-1 transition cursor-pointer"
                title="Tạo kịch bản 6 cảnh CRO"
              >
                <Video className="w-3.5 h-3.5" /> CRO
              </button>
              {item.url && (
                <a
                  href={item.url}
                  target="_blank"
                  rel="noreferrer"
                  className="p-1.5 rounded-lg bg-[#0B0F19] hover:bg-slate-800 border border-[#1F2937] text-slate-400 hover:text-white transition"
                  title="Mở link sản phẩm"
                >
                  <ExternalLink className="w-3.5 h-3.5" />
                </a>
              )}
            </div>
          </div>
        ))}
      </div>

      {/* Slide-over Product Detail Drawer */}
      {selectedId && (
        <div className="fixed inset-0 z-50 flex justify-end bg-black/60 backdrop-blur-xs">
          <div className="w-full max-w-2xl bg-[#111827] border-l border-[#1F2937] h-full overflow-y-auto p-6 space-y-5">
            <div className="flex items-start justify-between gap-4 border-b border-[#1F2937] pb-4">
              <div>
                <div className="text-xs text-indigo-400 font-medium uppercase tracking-wider flex items-center gap-1.5">
                  <Flame className="w-3.5 h-3.5 text-orange-400" /> Chi tiết sản phẩm & Thẩm định
                </div>
                <h2 className="text-lg font-bold text-white mt-1">
                  {detail ? String(detail.product.product_name || '') : 'Đang tải...'}
                </h2>
              </div>
              <button
                onClick={() => {
                  setSelectedId(null);
                  setDetail(null);
                }}
                className="p-1.5 rounded-lg bg-[#0B0F19] border border-[#1F2937] text-slate-400 hover:text-white cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {detailLoading || !detail ? (
              <div className="text-sm text-slate-400 py-12 text-center">Đang bóc tách dữ liệu từ SQLite...</div>
            ) : (
              <>
                <div className="flex gap-2 border-b border-[#1F2937] pb-3">
                  <button
                    onClick={() => setDrawerTab('sku')}
                    className={`px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 cursor-pointer ${
                      drawerTab === 'sku' ? 'bg-indigo-600 text-white' : 'bg-[#0B0F19] text-slate-400'
                    }`}
                  >
                    <Layers className="w-3.5 h-3.5" /> Biến thể SKU ({detail.variants.length})
                  </button>
                  <button
                    onClick={() => setDrawerTab('reviews')}
                    className={`px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 cursor-pointer ${
                      drawerTab === 'reviews' ? 'bg-indigo-600 text-white' : 'bg-[#0B0F19] text-slate-400'
                    }`}
                  >
                    <MessageSquareQuote className="w-3.5 h-3.5" /> Review Hạt Giống ({detail.reviews.length})
                  </button>
                  <button
                    onClick={() => setDrawerTab('pillars')}
                    className={`px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 cursor-pointer ${
                      drawerTab === 'pillars' ? 'bg-indigo-600 text-white' : 'bg-[#0B0F19] text-slate-400'
                    }`}
                  >
                    <Gauge className="w-3.5 h-3.5" /> Thẩm định 6 Trụ Cột
                  </button>
                </div>

                {drawerTab === 'sku' && (
                  <div className="space-y-4">
                    {detail.variants.length === 0 ? (
                      <div className="text-sm text-slate-400 bg-[#0B0F19] border border-[#1F2937] rounded-lg p-4">
                        Sản phẩm này mới có dữ liệu SERP. Hãy chạy deep product extraction để lấy full biến thể SKU.
                      </div>
                    ) : (
                      <div className="space-y-2">
                        {detail.variants.map((v) => (
                          <div
                            key={v.id}
                            className="bg-[#0B0F19] border border-[#1F2937] rounded-lg p-3 flex items-center justify-between text-sm"
                          >
                            <div>
                              <div className="font-medium text-white">{v.sku_name}</div>
                              <div className="text-xs text-slate-400 mt-0.5">
                                {[v.color, v.connectivity, v.power_type].filter(Boolean).join(' • ')}
                              </div>
                            </div>
                            <div className="text-right">
                              <div className="font-bold text-orange-400">{formatVnd(v.price)}</div>
                              <div className="text-[11px] text-emerald-400">{v.stock_status}</div>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}

                    {detail.specifications.length > 0 && (
                      <div className="bg-[#0B0F19] border border-[#1F2937] rounded-lg p-4">
                        <div className="text-xs font-semibold text-slate-300 uppercase mb-2">Thông số kỹ thuật</div>
                        <div className="grid grid-cols-2 gap-2 text-xs">
                          {detail.specifications.map((s, idx) => (
                            <div key={idx} className="flex justify-between gap-2 border-b border-[#1F2937] pb-1">
                              <span className="text-slate-400">{String(s.spec_key || '')}</span>
                              <span className="text-white font-medium text-right">{String(s.spec_value || '')}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                )}

                {drawerTab === 'reviews' && (
                  <div className="space-y-3">
                    {detail.reviews.length === 0 ? (
                      <div className="text-sm text-slate-400 bg-[#0B0F19] border border-[#1F2937] rounded-lg p-4">
                        Chưa có review hạt giống trong DB cho sản phẩm này.
                      </div>
                    ) : (
                      detail.reviews.map((rv) => (
                        <div key={rv.id} className="bg-[#0B0F19] border border-[#1F2937] rounded-lg p-3.5 space-y-2">
                          <div className="flex items-center justify-between text-xs">
                            <span className="font-semibold text-indigo-300">@{rv.username}</span>
                            <span className="text-amber-400">★ {rv.rating}/5 • {rv.media_type || 'text'}</span>
                          </div>
                          <p className="text-sm text-slate-200">{rv.review_text}</p>
                          <div className="flex flex-wrap gap-2 text-[11px]">
                            {rv.pain_point_tag && (
                              <span className="px-2 py-0.5 rounded bg-rose-500/15 text-rose-300 border border-rose-500/30">
                                Pain: {rv.pain_point_tag}
                              </span>
                            )}
                            {rv.variation_bought && (
                              <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300">{rv.variation_bought}</span>
                            )}
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                )}

                {drawerTab === 'pillars' && (
                  <div className="space-y-3">
                    {detail.pillars.map((p) => (
                      <div key={p.name} className="bg-[#0B0F19] border border-[#1F2937] rounded-lg p-3">
                        <div className="flex justify-between text-sm mb-1.5">
                          <span className="text-slate-200">{p.name}</span>
                          <span className="font-bold text-emerald-400">{p.score}/10</span>
                        </div>
                        <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
                          <div
                            className="h-full bg-gradient-to-r from-indigo-500 to-emerald-400 rounded-full"
                            style={{ width: `${Math.min(100, p.score * 10)}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                )}

                <div className="pt-4 border-t border-[#1F2937] flex justify-end">
                  <button
                    onClick={() =>
                      onSendToVideo({
                        name: String(detail.product.product_name || ''),
                        price: Number(detail.product.sale_price_min || detail.product.price || 289000),
                        id: String(detail.product.item_id || detail.product.id || ''),
                      })
                    }
                    className="px-4 py-2 rounded-lg bg-orange-500 hover:bg-orange-400 text-white text-sm font-semibold flex items-center gap-2 cursor-pointer"
                  >
                    <Sparkles className="w-4 h-4" /> Tạo kịch bản 6 cảnh CRO (45s)
                  </button>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
