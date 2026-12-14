import React, { useEffect, useState } from 'react';
import { Users, ExternalLink, PlayCircle, Sparkles, Search } from 'lucide-react';
import { api, formatVnd } from '../api';

interface Props {
  onSendToVideo: (product: { name: string; price: number }) => void;
}

export const CreatorsView: React.FC<Props> = ({ onSendToVideo }) => {
  const [q, setQ] = useState('');
  const [data, setData] = useState<{
    creators: Record<string, unknown>[];
    creator_videos: Record<string, unknown>[];
    verified_creators: Record<string, unknown>[];
    verified_videos: Record<string, unknown>[];
  }>({ creators: [], creator_videos: [], verified_creators: [], verified_videos: [] });

  useEffect(() => {
    api.getCreators(q).then(setData);
  }, [q]);

  return (
    <div className="space-y-6">
      <div className="relative max-w-md">
        <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Tìm KOC theo handle, ngành hàng, bio..."
          className="w-full bg-[#111827] border border-[#1F2937] rounded-lg pl-9 pr-3 py-2 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
        />
      </div>

      {/* Creators List */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {[...data.creators, ...data.verified_creators].map((c, idx) => (
          <div key={idx} className="bg-[#111827] border border-[#1F2937] rounded-xl p-4 space-y-3">
            <div className="flex items-start justify-between gap-2">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-300">
                  <Users className="w-5 h-5" />
                </div>
                <div>
                  <div className="font-bold text-white">@{String(c.handle || c.nickname || 'koc')}</div>
                  <div className="text-xs text-slate-400">{String(c.niche || c.main_categories || 'Affiliate Creator')}</div>
                </div>
              </div>
              <span className="text-[11px] px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
                {String(c.classification || c.provenance_type || 'Verified')}
              </span>
            </div>

            {Boolean(c.bio || c.classification_reason) && (
              <p className="text-xs text-slate-300">{String(c.bio || c.classification_reason)}</p>
            )}

            <div className="grid grid-cols-3 gap-2 text-xs bg-[#0B0F19] p-2.5 rounded-lg border border-[#1F2937]">
              <div>
                <div className="text-slate-500">Followers</div>
                <div className="font-semibold text-white">{Number(c.followers || 0).toLocaleString('vi-VN')}</div>
              </div>
              <div>
                <div className="text-slate-500">Likes</div>
                <div className="font-semibold text-amber-400">{Number(c.likes_count || 0).toLocaleString('vi-VN')}</div>
              </div>
              <div>
                <div className="text-slate-500">Videos</div>
                <div className="font-semibold text-indigo-300">{Number(c.video_count || 0)}</div>
              </div>
            </div>

            {Boolean(c.profile_url) && (
              <a
                href={String(c.profile_url)}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 text-xs text-indigo-400 hover:text-indigo-300"
              >
                Mở hồ sơ TikTok <ExternalLink className="w-3.5 h-3.5" />
              </a>
            )}
          </div>
        ))}
      </div>

      {/* Creator Shoppable Videos */}
      <div className="space-y-3">
        <h3 className="text-sm font-bold text-white flex items-center gap-2">
          <PlayCircle className="w-4 h-4 text-orange-400" /> Video Gắn Giỏ Hàng & Hook Đã Xác Thực
        </h3>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {[...data.creator_videos, ...data.verified_videos].map((v, idx) => (
            <div key={idx} className="bg-[#111827] border border-[#1F2937] rounded-xl p-4 space-y-2.5">
              <div className="flex items-start justify-between gap-2">
                <div className="text-sm font-semibold text-white line-clamp-2">
                  {String(v.title || v.caption_original || v.product_name || 'Video KOC')}
                </div>
                <span className="text-xs font-bold text-emerald-400 shrink-0">{formatVnd(v.gmv_vnd || v.estimated_sales_vnd)}</span>
              </div>

              {Boolean(v.product_name) && (
                <div className="text-xs text-indigo-300">Sản phẩm: {String(v.product_name)}</div>
              )}

              <div className="grid grid-cols-3 gap-2 text-xs bg-[#0B0F19] p-2.5 rounded-lg">
                <div>
                  <span className="text-slate-500">Views</span>
                  <div className="text-white font-semibold">{Number(v.play_count || 0).toLocaleString('vi-VN')}</div>
                </div>
                <div>
                  <span className="text-slate-500">Đơn hàng</span>
                  <div className="text-orange-400 font-semibold">{Number(v.orders || v.estimated_units_sold || 0)}</div>
                </div>
                <div>
                  <span className="text-slate-500">CTA Sec</span>
                  <div className="text-slate-200 font-semibold">{String(v.cta_timestamp_sec || '-')}s</div>
                </div>
              </div>

              <div className="flex items-center justify-between pt-1">
                {Boolean(v.video_url || v.canonical_url) && (
                  <a
                    href={String(v.video_url || v.canonical_url)}
                    target="_blank"
                    rel="noreferrer"
                    className="text-xs text-indigo-400 hover:underline flex items-center gap-1"
                  >
                    Xem video gốc <ExternalLink className="w-3 h-3" />
                  </a>
                )}
                <button
                  onClick={() => onSendToVideo({ name: String(v.product_name || v.title || 'Sản phẩm KOC'), price: 289000 })}
                  className="text-xs px-3 py-1 rounded-lg bg-orange-500/15 text-orange-300 border border-orange-500/30 hover:bg-orange-500/25 flex items-center gap-1 cursor-pointer"
                >
                  <Sparkles className="w-3 h-3" /> Nhân bản kịch bản
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
