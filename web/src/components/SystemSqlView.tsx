import React, { useEffect, useState } from 'react';
import { Database, Wrench, CheckCircle2, AlertTriangle, Terminal } from 'lucide-react';
import { api } from '../api';
import type { HealthResponse } from '../types';

export const SystemSqlView: React.FC = () => {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [repairMsg, setRepairMsg] = useState('');
  const [db, setDb] = useState('products');
  const [sql, setSql] = useState('SELECT product_name, price, total_sold, affiliate_win_score FROM search_results ORDER BY affiliate_win_score DESC LIMIT 10');
  const [sqlResult, setSqlResult] = useState<{ columns: string[]; rows: Record<string, unknown>[]; count: number } | null>(null);
  const [sqlError, setSqlError] = useState('');

  const loadHealth = () => {
    api.getHealth().then(setHealth);
  };

  useEffect(() => {
    loadHealth();
  }, []);

  const handleRepair = async () => {
    const res = await api.triggerRepair();
    setRepairMsg(res.actions.join(' • '));
    loadHealth();
  };

  const runSql = async (e: React.FormEvent) => {
    e.preventDefault();
    setSqlError('');
    try {
      const res = await api.runSql(db, sql);
      setSqlResult(res);
    } catch (err) {
      setSqlError(err instanceof Error ? err.message : String(err));
    }
  };

  return (
    <div className="space-y-6">
      {/* Health Matrix */}
      <div className="bg-[#111827] border border-[#1F2937] rounded-xl p-5 space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-base font-bold text-white">System Health Matrix (Doctor)</h3>
            <p className="text-xs text-slate-400 mt-0.5">Kiểm tra 7 database SQLite và Chrome Profile Bridge</p>
          </div>
          <button
            onClick={handleRepair}
            className="px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-xs font-semibold text-white flex items-center gap-1.5 cursor-pointer"
          >
            <Wrench className="w-3.5 h-3.5" /> Auto Repair
          </button>
        </div>

        {repairMsg && (
          <div className="text-xs bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 px-3 py-2 rounded-lg">
            {repairMsg}
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          {health?.databases.map((d) => (
            <div key={d.name} className="bg-[#0B0F19] border border-[#1F2937] rounded-lg p-3 flex items-center justify-between">
              <div className="flex items-center gap-2.5">
                <Database className="w-4 h-4 text-indigo-400" />
                <div>
                  <div className="text-xs font-semibold text-white">{d.name}</div>
                  <div className="text-[11px] text-slate-500">{d.size_kb} KB</div>
                </div>
              </div>
              {d.status === 'PASS' ? (
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
              ) : (
                <AlertTriangle className="w-4 h-4 text-amber-400" />
              )}
            </div>
          ))}
        </div>
      </div>

      {/* SQL Explorer */}
      <form onSubmit={runSql} className="bg-[#111827] border border-[#1F2937] rounded-xl p-5 space-y-4">
        <div className="flex items-center justify-between gap-4">
          <h3 className="text-base font-bold text-white flex items-center gap-2">
            <Terminal className="w-4 h-4 text-orange-400" /> SQL Explorer (Read-Only)
          </h3>
          <select
            value={db}
            onChange={(e) => setDb(e.target.value)}
            className="bg-[#0B0F19] border border-[#1F2937] rounded-lg px-3 py-1.5 text-xs text-slate-200"
          >
            <option value="products">products.db</option>
            <option value="fastmoss_trends">fastmoss_category_trends.db</option>
            <option value="fastmoss_mcn">fastmoss_mcn_agencies.db</option>
            <option value="fastmoss_ai_videos">fastmoss_ai_videos.db</option>
            <option value="tiktok_creators">tiktok_creators.db</option>
            <option value="verified_creators">verified_creator_intelligence.db</option>
          </select>
        </div>

        <textarea
          value={sql}
          onChange={(e) => setSql(e.target.value)}
          rows={3}
          className="w-full bg-[#0B0F19] border border-[#1F2937] rounded-lg p-3 text-xs font-mono text-emerald-300 focus:outline-none focus:border-indigo-500"
        />

        <button
          type="submit"
          className="px-4 py-2 rounded-lg bg-orange-500 hover:bg-orange-400 text-xs font-semibold text-white cursor-pointer"
        >
          Chạy truy vấn SELECT
        </button>

        {sqlError && <div className="text-xs text-rose-400 bg-rose-500/10 p-3 rounded-lg">{sqlError}</div>}

        {sqlResult && (
          <div className="overflow-x-auto border border-[#1F2937] rounded-lg">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#0B0F19] text-slate-400 border-b border-[#1F2937]">
                <tr>
                  {sqlResult.columns.map((c) => (
                    <th key={c} className="px-3 py-2">{c}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1F2937]">
                {sqlResult.rows.map((row, idx) => (
                  <tr key={idx} className="hover:bg-slate-800/30">
                    {sqlResult.columns.map((c) => (
                      <td key={c} className="px-3 py-2 text-slate-200 max-w-xs truncate">
                        {String(row[c] ?? '')}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </form>
    </div>
  );
};
