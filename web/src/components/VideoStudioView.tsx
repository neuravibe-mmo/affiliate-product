import React, { useEffect, useState } from 'react';
import { Clapperboard, Sparkles, Copy, Check, FolderOpen } from 'lucide-react';
import { api, formatVnd } from '../api';
import type { StoryboardScene } from '../types';

interface Props {
  initialProduct: { name: string; price: number; id?: string } | null;
}

export const VideoStudioView: React.FC<Props> = ({ initialProduct }) => {
  const [aiVideos, setAiVideos] = useState<Record<string, unknown>[]>([]);
  const [projects, setProjects] = useState<Record<string, unknown>[]>([]);

  const [productName, setProductName] = useState(initialProduct?.name || 'PHOTOOLEX Đèn RGB Mini Nam Châm 360°');
  const [price, setPrice] = useState(initialProduct?.price || 289000);
  const [painPoint, setPainPoint] = useState('Quay video mặt bị tối, màu da bị bợt và background đơn điệu');
  const [usp, setUsp] = useState('Hít nam châm 360°, 20 hiệu ứng RGB, pin 2000mAh sạc Type-C');
  const [scenes, setScenes] = useState<StoryboardScene[]>([]);
  const [copiedIdx, setCopiedIdx] = useState<number | null>(null);

  useEffect(() => {
    api.getAiVideos().then((r) => setAiVideos(r.items));
    api.getVideoProjects().then((r) => setProjects(r.projects));
  }, []);

  useEffect(() => {
    if (initialProduct) {
      setProductName(initialProduct.name);
      setPrice(initialProduct.price);
    }
  }, [initialProduct]);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await api.generateStoryboard({
      product_name: productName,
      price,
      pain_point: painPoint,
      usp,
    });
    setScenes(res.scenes);
  };

  const copyScene = (idx: number, text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedIdx(idx);
    setTimeout(() => setCopiedIdx(null), 1500);
  };

  return (
    <div className="space-y-6">
      {/* 6-Scene CRO Storyboard Builder */}
      <form onSubmit={handleGenerate} className="bg-[#111827] border border-[#1F2937] rounded-xl p-5 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-base font-bold text-white flex items-center gap-2">
            <Clapperboard className="w-5 h-5 text-orange-400" /> Trình Tạo Kịch Bản 6 Cảnh CRO (45 giây)
          </h3>
          <span className="text-xs text-indigo-400">Chuẩn VideoFactory (AIEV)</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs text-slate-400 mb-1">Tên sản phẩm</label>
            <input
              value={productName}
              onChange={(e) => setProductName(e.target.value)}
              className="w-full bg-[#0B0F19] border border-[#1F2937] rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-indigo-500"
            />
          </div>
          <div>
            <label className="block text-xs text-slate-400 mb-1">Giá bán ưu đãi (VNĐ)</label>
            <input
              type="number"
              value={price}
              onChange={(e) => setPrice(Number(e.target.value))}
              className="w-full bg-[#0B0F19] border border-[#1F2937] rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-indigo-500"
            />
          </div>
          <div>
            <label className="block text-xs text-slate-400 mb-1">Nỗi đau khách hàng (Pain Point)</label>
            <input
              value={painPoint}
              onChange={(e) => setPainPoint(e.target.value)}
              className="w-full bg-[#0B0F19] border border-[#1F2937] rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-indigo-500"
            />
          </div>
          <div>
            <label className="block text-xs text-slate-400 mb-1">Điểm bán hàng nổi bật (USP)</label>
            <input
              value={usp}
              onChange={(e) => setUsp(e.target.value)}
              className="w-full bg-[#0B0F19] border border-[#1F2937] rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-indigo-500"
            />
          </div>
        </div>

        <button
          type="submit"
          className="px-4 py-2 rounded-lg bg-orange-500 hover:bg-orange-400 text-white text-sm font-semibold flex items-center gap-2 cursor-pointer"
        >
          <Sparkles className="w-4 h-4" /> Sinh Storyboard 6 Cảnh CRO
        </button>

        {scenes.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3 pt-2">
            {scenes.map((sc) => (
              <div key={sc.scene} className="bg-[#0B0F19] border border-[#1F2937] rounded-lg p-3.5 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-indigo-400">
                    Cảnh {sc.scene} • {sc.phase}
                  </span>
                  <button
                    type="button"
                    onClick={() => copyScene(sc.scene, `${sc.phase}\nHình ảnh: ${sc.visual}\nLời thoại: ${sc.tts}`)}
                    className="text-slate-400 hover:text-white cursor-pointer"
                  >
                    {copiedIdx === sc.scene ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                  </button>
                </div>
                <div className="text-xs text-slate-300">
                  <strong className="text-slate-400">Hình ảnh:</strong> {sc.visual}
                </div>
                <div className="text-xs text-emerald-300 bg-emerald-500/10 border border-emerald-500/20 rounded p-2">
                  "{sc.tts}"
                </div>
              </div>
            ))}
          </div>
        )}
      </form>

      {/* Top AI Videos from FastMoss */}
      <div className="space-y-3">
        <h3 className="text-sm font-bold text-white">Top AI Videos & Pattern Thực Chiến ({aiVideos.length})</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {aiVideos.map((v, idx) => (
            <div key={idx} className="bg-[#111827] border border-[#1F2937] rounded-xl p-4 space-y-2.5">
              <div className="flex items-start justify-between gap-2">
                <div className="font-semibold text-white text-sm">{String(v.product_name || '')}</div>
                <span className="text-xs font-bold text-emerald-400 shrink-0">ROAS {String(v.roas || 0)}x</span>
              </div>
              <div className="text-xs text-slate-400">
                GMV: <strong className="text-orange-400">{formatVnd(v.revenue_gmv)}</strong> • Đã bán:{' '}
                <strong className="text-white">{Number(v.sold_count || 0).toLocaleString('vi-VN')}</strong>
              </div>
              {Boolean(v.hook_script) && (
                <div className="text-xs bg-[#0B0F19] border border-[#1F2937] rounded-lg p-2.5 text-indigo-200">
                  <span className="text-indigo-400 font-semibold">Hook:</span> {String(v.hook_script)}
                </div>
              )}
              <button
                type="button"
                onClick={() => {
                  setProductName(String(v.product_name || ''));
                  setPrice(Number(v.product_price_min || 249000));
                }}
                className="text-xs text-orange-400 hover:underline cursor-pointer"
              >
                Nạp vào trình tạo kịch bản ↑
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* VideoFactory Projects */}
      <div className="bg-[#111827] border border-[#1F2937] rounded-xl p-4">
        <h3 className="text-sm font-bold text-white flex items-center gap-2 mb-3">
          <FolderOpen className="w-4 h-4 text-indigo-400" /> Dự án VideoFactory ({projects.length})
        </h3>
        {projects.length === 0 ? (
          <div className="text-xs text-slate-400">Chưa có thư mục dự án nào trong videofactory_projects/.</div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            {projects.map((p, i) => (
              <div key={i} className="bg-[#0B0F19] border border-[#1F2937] rounded-lg p-3 text-xs">
                <div className="font-semibold text-white">{String(p.name)}</div>
                <div className="text-slate-400 mt-1">{(p.files as string[]).join(', ')}</div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
