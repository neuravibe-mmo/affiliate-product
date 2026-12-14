import React, { useEffect, useState } from 'react';
import { Store, ShieldCheck, Ticket, ExternalLink } from 'lucide-react';
import { api, formatVnd } from '../api';

export const SellersView: React.FC = () => {
  const [shops, setShops] = useState<Record<string, unknown>[]>([]);
  const [vouchers, setVouchers] = useState<Record<string, unknown>[]>([]);

  useEffect(() => {
    api.listSellers().then((r) => {
      setShops(r.shops);
      setVouchers(r.vouchers);
    });
  }, []);

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {shops.map((s, idx) => (
          <div key={idx} className="bg-[#111827] border border-[#1F2937] rounded-xl p-5 space-y-3">
            <div className="flex items-start justify-between gap-2">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-300">
                  <Store className="w-5 h-5" />
                </div>
                <div>
                  <div className="font-bold text-white">{String(s.shop_name || '')}</div>
                  <div className="text-xs text-slate-400">{String(s.shop_location || 'Việt Nam')}</div>
                </div>
              </div>
              <span className="text-xs font-bold px-2.5 py-1 rounded-full bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 flex items-center gap-1">
                <ShieldCheck className="w-3.5 h-3.5" /> Health {String(s.seller_health_score || 9.5)}/10
              </span>
            </div>

            <div className="grid grid-cols-4 gap-2 text-xs bg-[#0B0F19] border border-[#1F2937] rounded-lg p-3">
              <div>
                <div className="text-slate-500">Followers</div>
                <div className="font-semibold text-white">{Number(s.follower_count || 0).toLocaleString('vi-VN')}</div>
              </div>
              <div>
                <div className="text-slate-500">Rating</div>
                <div className="font-semibold text-amber-400">{String(s.rating_star || 4.9)}★</div>
              </div>
              <div>
                <div className="text-slate-500">Phản hồi</div>
                <div className="font-semibold text-emerald-400">{String(s.response_rate || 99)}%</div>
              </div>
              <div>
                <div className="text-slate-500">Hủy đơn</div>
                <div className="font-semibold text-slate-200">{String(s.cancellation_rate || 0.5)}%</div>
              </div>
            </div>

            {Boolean(s.url) && (
              <a
                href={String(s.url)}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 text-xs text-indigo-400 hover:underline"
              >
                Mở gian hàng <ExternalLink className="w-3.5 h-3.5" />
              </a>
            )}
          </div>
        ))}
      </div>

      <div className="bg-[#111827] border border-[#1F2937] rounded-xl p-5 space-y-3">
        <h3 className="text-sm font-bold text-white flex items-center gap-2">
          <Ticket className="w-4 h-4 text-orange-400" /> Voucher Gian Hàng Đang Thu Thập ({vouchers.length})
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          {vouchers.map((v, i) => (
            <div key={i} className="bg-[#0B0F19] border border-[#1F2937] rounded-lg p-3 text-xs space-y-1">
              <div className="font-bold text-orange-400">{String(v.voucher_code || 'VOUCHER')}</div>
              <div className="text-white">Giảm {formatVnd(v.discount_value)} (Đơn từ {formatVnd(v.min_spend)})</div>
              <div className="text-slate-400">Hạn: {String(v.expiry_date || 'N/A')}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
