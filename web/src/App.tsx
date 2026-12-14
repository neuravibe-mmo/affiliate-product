import React, { useEffect, useState } from 'react';
import {
  Flame,
  TrendingUp,
  Users,
  Clapperboard,
  Store,
  Database,
  Search,
  Activity,
  Sparkles,
} from 'lucide-react';
import { api } from './api';
import type { HealthResponse, OverviewResponse } from './types';
import { ProductsView } from './components/ProductsView';
import { FastMossView } from './components/FastMossView';
import { CreatorsView } from './components/CreatorsView';
import { VideoStudioView } from './components/VideoStudioView';
import { SellersView } from './components/SellersView';
import { SystemSqlView } from './components/SystemSqlView';

type NavId = 'products' | 'fastmoss' | 'creators' | 'video' | 'sellers' | 'system';

export function App() {
  const [nav, setNav] = useState<NavId>('products');
  const [overview, setOverview] = useState<OverviewResponse | null>(null);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [globalQuery, setGlobalQuery] = useState('');
  const [selectedVideoProduct, setSelectedVideoProduct] = useState<{
    name: string;
    price: number;
    id?: string;
  } | null>(null);

  useEffect(() => {
    api.getOverview().then(setOverview).catch(() => {});
    api.getHealth().then(setHealth).catch(() => {});
  }, []);

  const menu: { id: NavId; label: string; icon: React.ReactNode }[] = [
    { id: 'products', label: 'Săn Sản Phẩm Win', icon: <Flame className="w-4 h-4" /> },
    { id: 'fastmoss', label: 'Tình Báo FastMoss', icon: <TrendingUp className="w-4 h-4" /> },
    { id: 'creators', label: 'KOC & Creator', icon: <Users className="w-4 h-4" /> },
    { id: 'video', label: 'Kịch Bản & Video AI', icon: <Clapperboard className="w-4 h-4" /> },
    { id: 'sellers', label: 'Thẩm Định Shop', icon: <Store className="w-4 h-4" /> },
    { id: 'system', label: 'Dữ Liệu & Hệ Thống', icon: <Database className="w-4 h-4" /> },
  ];

  const handleSendToVideo = (product: { name: string; price: number; id?: string }) => {
    setSelectedVideoProduct(product);
    setNav('video');
  };

  const chromeHealthy = health?.chrome_bridge?.status === 'HEALTHY' || health?.overall === 'HEALTHY';

  return (
    <div className="min-h-screen bg-[#0B0F19] text-slate-100 flex flex-col lg:flex-row">
      {/* Sidebar */}
      <aside className="w-full lg:w-64 bg-[#111827] border-b lg:border-b-0 lg:border-r border-[#1F2937] p-4 flex flex-col justify-between shrink-0">
        <div>
          <div className="flex items-center gap-2.5 px-2 py-2 mb-6">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-indigo-500 to-orange-500 flex items-center justify-center text-white shadow-lg">
              <Sparkles className="w-4 h-4" />
            </div>
            <div>
              <div className="text-sm font-bold text-white leading-tight">AffLite Intel</div>
              <div className="text-[11px] text-slate-400">E-Commerce & AI Studio</div>
            </div>
          </div>

          <nav className="flex lg:flex-col gap-1.5 overflow-x-auto pb-2 lg:pb-0">
            {menu.map((m) => (
              <button
                key={m.id}
                onClick={() => setNav(m.id)}
                className={`flex items-center gap-2.5 px-3 py-2.5 rounded-lg text-sm font-medium whitespace-nowrap transition cursor-pointer ${
                  nav === m.id
                    ? 'bg-indigo-600 text-white shadow-sm'
                    : 'text-slate-400 hover:text-white hover:bg-slate-800/50'
                }`}
              >
                {m.icon}
                {m.label}
              </button>
            ))}
          </nav>
        </div>

        <div className="hidden lg:block pt-4 border-t border-[#1F2937] text-xs text-slate-400 space-y-1.5 px-2">
          <div className="flex items-center justify-between">
            <span>Chrome Bridge</span>
            <span className={`font-semibold ${chromeHealthy ? 'text-emerald-400' : 'text-amber-400'}`}>
              {chromeHealthy ? '● HEALTHY' : '● STANDBY'}
            </span>
          </div>
          <div className="text-[11px] text-slate-500">Shopee • TikTok Shop • FastMoss</div>
        </div>
      </aside>

      {/* Main Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Topbar */}
        <header className="h-16 bg-[#111827]/80 backdrop-blur border-b border-[#1F2937] px-6 flex items-center justify-between gap-4 sticky top-0 z-30">
          <div className="flex items-center gap-3 flex-1 max-w-xl">
            <div className="relative w-full">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                value={globalQuery}
                onChange={(e) => {
                  setGlobalQuery(e.target.value);
                  if (nav !== 'products') setNav('products');
                }}
                placeholder="Tìm nhanh sản phẩm trong kho dữ liệu..."
                className="w-full bg-[#0B0F19] border border-[#1F2937] rounded-lg pl-9 pr-3 py-1.5 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
              />
            </div>
          </div>

          <button
            onClick={() => setNav('system')}
            className={`px-3 py-1.5 rounded-full text-xs font-semibold border flex items-center gap-1.5 cursor-pointer ${
              chromeHealthy
                ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
                : 'bg-amber-500/10 text-amber-400 border-amber-500/30'
            }`}
          >
            <Activity className="w-3.5 h-3.5" />
            {health?.overall || 'CHECKING'}
          </button>
        </header>

        {/* Page Content */}
        <main className="flex-1 p-6 max-w-7xl w-full mx-auto">
          {nav === 'products' && (
            <ProductsView overview={overview} onSendToVideo={handleSendToVideo} globalQuery={globalQuery} />
          )}
          {nav === 'fastmoss' && <FastMossView />}
          {nav === 'creators' && <CreatorsView onSendToVideo={handleSendToVideo} />}
          {nav === 'video' && <VideoStudioView initialProduct={selectedVideoProduct} />}
          {nav === 'sellers' && <SellersView />}
          {nav === 'system' && <SystemSqlView />}
        </main>
      </div>
    </div>
  );
}

export default App;
