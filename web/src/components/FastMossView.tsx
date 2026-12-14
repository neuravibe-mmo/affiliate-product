import React, { useEffect, useState } from 'react';
import { Flame, TrendingUp, Hash, Compass, BarChart3, Award, Search } from 'lucide-react';
import { api, formatVnd } from '../api';

type SubTab = 'hotlist' | 'pulse' | 'categories' | 'hashtags' | 'strategy' | 'mcn';

export const FastMossView: React.FC = () => {
  const [tab, setTab] = useState<SubTab>('hotlist');
  const [q, setQ] = useState('');
  const [hotlist, setHotlist] = useState<Record<string, unknown>[]>([]);
  const [pulse, setPulse] = useState<Record<string, unknown>[]>([]);
  const [categories, setCategories] = useState<Record<string, unknown>[]>([]);
  const [hashtags, setHashtags] = useState<Record<string, unknown>[]>([]);
  const [strategy, setStrategy] = useState<{
    methods: Record<string, unknown>[];
    channels: Record<string, unknown>[];
    price_tiers: Record<string, unknown>[];
  }>({ methods: [], channels: [], price_tiers: [] });
  const [mcn, setMcn] = useState<Record<string, unknown>[]>([]);

  useEffect(() => {
    api.getHotlist().then((r) => setHotlist(r.items));
    api.getMarketPulse().then((r) => setPulse(r.items));
    api.getMarketingStrategy().then(setStrategy);
  }, []);

  useEffect(() => {
    if (tab === 'categories') api.getCategoryTrends(q).then((r) => setCategories(r.items));
    if (tab === 'hashtags') api.getHashtagTrends(q).then((r) => setHashtags(r.items));
    if (tab === 'mcn') api.getMcn(q).then((r) => setMcn(r.items));
  }, [tab, q]);

  const tabs: { id: SubTab; label: string; icon: React.ReactNode }[] = [
    { id: 'hotlist', label: 'Hotlist Sản Phẩm', icon: <Flame className="w-4 h-4" /> },
    { id: 'pulse', label: 'Market Pulse (4 Góc)', icon: <Compass className="w-4 h-4" /> },
    { id: 'categories', label: 'Ngành Hàng (502)', icon: <TrendingUp className="w-4 h-4" /> },
    { id: 'hashtags', label: 'Hashtag & Niche (500)', icon: <Hash className="w-4 h-4" /> },
    { id: 'strategy', label: 'Chiến Lược Kênh & Giá', icon: <BarChart3 className="w-4 h-4" /> },
    { id: 'mcn', label: 'BXH MCN (300)', icon: <Award className="w-4 h-4" /> },
  ];

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap gap-2">
        {tabs.map((t) => (
          <button
            key={t.id}
            onClick={() => setTab(t.id)}
            className={`px-3.5 py-2 rounded-lg text-xs font-semibold flex items-center gap-1.5 border transition cursor-pointer ${
              tab === t.id
                ? 'bg-indigo-600 text-white border-indigo-500'
                : 'bg-[#111827] text-slate-300 border-[#1F2937] hover:border-slate-600'
            }`}
          >
            {t.icon}
            {t.label}
          </button>
        ))}
      </div>

      {(tab === 'categories' || tab === 'hashtags' || tab === 'mcn') && (
        <div className="relative max-w-md">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Tìm kiếm trong FastMoss database..."
            className="w-full bg-[#111827] border border-[#1F2937] rounded-lg pl-9 pr-3 py-2 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
          />
        </div>
      )}

      {tab === 'hotlist' && (
        <div className="bg-[#111827] border border-[#1F2937] rounded-xl overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-[#0B0F19] text-xs text-slate-400 uppercase border-b border-[#1F2937]">
              <tr>
                <th className="px-4 py-3">Sản phẩm</th>
                <th className="px-4 py-3">Shop</th>
                <th className="px-4 py-3">Giá</th>
                <th className="px-4 py-3">Đã bán</th>
                <th className="px-4 py-3">GMV 28 ngày</th>
                <th className="px-4 py-3">Hoa hồng</th>
                <th className="px-4 py-3">Win Score</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1F2937]">
              {hotlist.map((item, idx) => (
                <tr key={idx} className="hover:bg-slate-800/30">
                  <td className="px-4 py-3 font-medium text-white max-w-xs">{String(item.product_name || '')}</td>
                  <td className="px-4 py-3 text-slate-300">{String(item.shop_name || '')}</td>
                  <td className="px-4 py-3 text-orange-400 font-semibold">{formatVnd(item.price_min)}</td>
                  <td className="px-4 py-3 text-slate-200">{Number(item.total_sold || 0).toLocaleString('vi-VN')}</td>
                  <td className="px-4 py-3 text-emerald-400 font-semibold">{formatVnd(item.gmv_28d)}</td>
                  <td className="px-4 py-3 text-indigo-300">{String(item.commission_rate || 0)}%</td>
                  <td className="px-4 py-3 font-bold text-emerald-400">{String(item.win_score || 0)}/10</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === 'pulse' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {pulse.map((p, idx) => (
            <div key={idx} className="bg-[#111827] border border-[#1F2937] rounded-xl p-4 space-y-2">
              <div className="flex items-center justify-between gap-2">
                <span className="font-semibold text-white">{String(p.category_name || '')}</span>
                <span className="text-xs px-2 py-0.5 rounded-full bg-indigo-500/15 text-indigo-300 border border-indigo-500/30">
                  {String(p.quadrant_type || 'N/A')}
                </span>
              </div>
              <div className="grid grid-cols-3 gap-2 text-xs bg-[#0B0F19] p-2.5 rounded-lg">
                <div>
                  <span className="text-slate-500">Đã bán</span>
                  <div className="text-white font-semibold">{Number(p.latest_sold || 0).toLocaleString('vi-VN')}</div>
                </div>
                <div>
                  <span className="text-slate-500">Tăng trưởng</span>
                  <div className="text-emerald-400 font-semibold">+{String(p.sales_growth_pct || 0)}%</div>
                </div>
                <div>
                  <span className="text-slate-500">Kênh đề xuất</span>
                  <div className="text-orange-400 font-semibold">{String(p.recommended_channel || 'Video')}</div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {tab === 'categories' && (
        <div className="bg-[#111827] border border-[#1F2937] rounded-xl overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-[#0B0F19] text-xs text-slate-400 uppercase border-b border-[#1F2937]">
              <tr>
                <th className="px-4 py-3">Rank</th>
                <th className="px-4 py-3">Ngành hàng</th>
                <th className="px-4 py-3">Heat Index</th>
                <th className="px-4 py-3">Impressions</th>
                <th className="px-4 py-3">Xu hướng</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1F2937]">
              {categories.map((c, idx) => (
                <tr key={idx} className="hover:bg-slate-800/30">
                  <td className="px-4 py-2.5 text-slate-400">#{String(c.latest_rank || idx + 1)}</td>
                  <td className="px-4 py-2.5 font-medium text-white">{String(c.category_name || '')}</td>
                  <td className="px-4 py-2.5 text-orange-400 font-semibold">{String(c.latest_heat_index || 0)}</td>
                  <td className="px-4 py-2.5 text-slate-300">{Number(c.latest_impressions || 0).toLocaleString('vi-VN')}</td>
                  <td className="px-4 py-2.5 text-emerald-400">{String(c.growth_trend || 'Stable')}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === 'hashtags' && (
        <div className="bg-[#111827] border border-[#1F2937] rounded-xl overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-[#0B0F19] text-xs text-slate-400 uppercase border-b border-[#1F2937]">
              <tr>
                <th className="px-4 py-3">Rank</th>
                <th className="px-4 py-3">Hashtag</th>
                <th className="px-4 py-3">Ngành</th>
                <th className="px-4 py-3">Số Video</th>
                <th className="px-4 py-3">Tổng Views</th>
                <th className="px-4 py-3">Views / Video</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1F2937]">
              {hashtags.map((h, idx) => (
                <tr key={idx} className="hover:bg-slate-800/30">
                  <td className="px-4 py-2.5 text-slate-400">#{String(h.latest_rank || idx + 1)}</td>
                  <td className="px-4 py-2.5 font-semibold text-indigo-300">{String(h.tag_name || '')}</td>
                  <td className="px-4 py-2.5 text-slate-300">{String(h.category_industry || '')}</td>
                  <td className="px-4 py-2.5 text-slate-200">{Number(h.latest_video_count || 0).toLocaleString('vi-VN')}</td>
                  <td className="px-4 py-2.5 text-slate-200">{Number(h.latest_views || 0).toLocaleString('vi-VN')}</td>
                  <td className="px-4 py-2.5 text-emerald-400 font-semibold">{Number(h.views_per_video || 0).toLocaleString('vi-VN')}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === 'strategy' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          <div className="bg-[#111827] border border-[#1F2937] rounded-xl p-4 space-y-3">
            <h3 className="text-sm font-bold text-white">Phương thức bán hàng</h3>
            {strategy.methods.map((m, i) => (
              <div key={i} className="bg-[#0B0F19] p-3 rounded-lg border border-[#1F2937] text-xs space-y-1">
                <div className="flex justify-between font-semibold text-white">
                  <span>{String(m.method_name || '')}</span>
                  <span className="text-indigo-400">{String(m.volume_share_pct || 0)}%</span>
                </div>
                <div className="text-slate-400">{String(m.strategic_recommendation || '')}</div>
              </div>
            ))}
          </div>
          <div className="bg-[#111827] border border-[#1F2937] rounded-xl p-4 space-y-3">
            <h3 className="text-sm font-bold text-white">Tỷ trọng Kênh bán</h3>
            {strategy.channels.map((c, i) => (
              <div key={i} className="bg-[#0B0F19] p-3 rounded-lg border border-[#1F2937] text-xs space-y-1">
                <div className="flex justify-between font-semibold text-white">
                  <span>{String(c.channel_type || '')}</span>
                  <span className="text-emerald-400">{String(c.market_share_pct || 0)}%</span>
                </div>
                <div className="text-slate-400">{String(c.strategic_impact || '')}</div>
              </div>
            ))}
          </div>
          <div className="bg-[#111827] border border-[#1F2937] rounded-xl p-4 space-y-3">
            <h3 className="text-sm font-bold text-white">Phân khúc Giá chuyển đổi</h3>
            {strategy.price_tiers.map((t, i) => (
              <div key={i} className="bg-[#0B0F19] p-3 rounded-lg border border-[#1F2937] text-xs space-y-1">
                <div className="flex justify-between font-semibold text-white">
                  <span>{String(t.price_range || '')}</span>
                  <span className="text-orange-400">{String(t.sales_share_pct || 0)}% sales</span>
                </div>
                <div className="text-slate-400">{String(t.notes || '')}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'mcn' && (
        <div className="bg-[#111827] border border-[#1F2937] rounded-xl overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-[#0B0F19] text-xs text-slate-400 uppercase border-b border-[#1F2937]">
              <tr>
                <th className="px-4 py-3">Rank</th>
                <th className="px-4 py-3">MCN / Agency</th>
                <th className="px-4 py-3">Quốc gia</th>
                <th className="px-4 py-3">Số Creator</th>
                <th className="px-4 py-3">Followers</th>
                <th className="px-4 py-3">GMV 28 ngày</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1F2937]">
              {mcn.map((m, idx) => (
                <tr key={idx} className="hover:bg-slate-800/30">
                  <td className="px-4 py-2.5 text-slate-400">#{String(m.latest_rank || idx + 1)}</td>
                  <td className="px-4 py-2.5 font-semibold text-white">{String(m.mcn_name || '')}</td>
                  <td className="px-4 py-2.5 text-slate-300">{String(m.country || 'VN')}</td>
                  <td className="px-4 py-2.5 text-indigo-300">{Number(m.latest_creator_count || 0).toLocaleString('vi-VN')}</td>
                  <td className="px-4 py-2.5 text-slate-200">{Number(m.latest_followers || 0).toLocaleString('vi-VN')}</td>
                  <td className="px-4 py-2.5 text-emerald-400 font-semibold">{formatVnd(m.latest_gmv_28d)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
