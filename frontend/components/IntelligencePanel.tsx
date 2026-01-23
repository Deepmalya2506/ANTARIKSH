
import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { BackendResult, NeighborhoodStats } from '../types';

interface Props {
  results: BackendResult[];
  stats: NeighborhoodStats | null;
}

const IntelligencePanel: React.FC<Props> = ({ results, stats }) => {
  if (!stats) return null;

  // Aggregate GZ2 classes from results
  const classFreq = results.reduce((acc, r) => {
    const cls = r.profile.gz2_class;
    acc[cls] = (acc[cls] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  const chartData = Object.entries(classFreq)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 8)
    .map(([name, value]) => ({ name, value }));
  
  const COLORS = ['#3b82f6', '#8b5cf6', '#ec4899', '#f97316', '#10b981', '#06b6d4', '#f43f5e', '#eab308'];

  return (
    <div className="flex flex-col gap-8">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="bg-slate-900/40 border border-white/5 p-8 rounded-[32px] backdrop-blur-md">
          <h3 className="text-xs font-black mb-6 text-blue-400 uppercase tracking-[0.2em] flex items-center gap-3">
            <span className="w-2 h-2 bg-blue-500 rounded-full"></span>
            Morphological Class Distribution
          </h3>
          <div className="h-[300px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} layout="vertical" margin={{ left: 10, right: 30 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" horizontal={false} />
                <XAxis type="number" hide />
                <YAxis dataKey="name" type="category" stroke="#64748b" fontSize={10} width={70} tickLine={false} axisLine={false} />
                <Tooltip 
                  cursor={{ fill: 'rgba(255,255,255,0.05)' }}
                  contentStyle={{ backgroundColor: '#0f172a', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '16px', fontSize: '10px' }}
                />
                <Bar dataKey="value" radius={[0, 4, 4, 0]} barSize={20}>
                  {chartData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-slate-900/40 border border-white/5 p-8 rounded-[32px] backdrop-blur-md flex flex-col">
          <h3 className="text-xs font-black mb-6 text-emerald-400 uppercase tracking-[0.2em] flex items-center gap-3">
            <span className="w-2 h-2 bg-emerald-500 rounded-full"></span>
            Clustering Analysis
          </h3>
          <div className="flex-1 space-y-6">
             <div className="p-6 bg-emerald-500/5 border border-emerald-500/10 rounded-2xl">
                <p className="text-sm text-slate-300 leading-relaxed font-light">
                  The neighborhood shows a <span className="text-emerald-400 font-bold">{(stats.mean_spiral * 100).toFixed(1)}%</span> average spiral probability, 
                  with a bar fraction of <span className="text-emerald-400 font-bold">{(stats.bar_fraction * 100).toFixed(1)}%</span>. 
                  This suggests a cluster predominantly composed of late-type disk galaxies with significant evolutionary coherence.
                </p>
             </div>
             
             <div className="grid grid-cols-2 gap-4">
                <div className="p-5 bg-white/5 rounded-2xl border border-white/5">
                   <span className="block text-[8px] text-slate-500 uppercase font-black tracking-widest mb-1">RA Dispersion</span>
                   <span className="text-xl font-black text-white mono">{stats.sky_dispersion.ra.toFixed(2)}°</span>
                </div>
                <div className="p-5 bg-white/5 rounded-2xl border border-white/5">
                   <span className="block text-[8px] text-slate-500 uppercase font-black tracking-widest mb-1">Dec Dispersion</span>
                   <span className="text-xl font-black text-white mono">{stats.sky_dispersion.dec.toFixed(2)}°</span>
                </div>
             </div>
          </div>
        </div>
      </div>
      
      <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
        {[
          { label: 'Mean Spiral Prob', value: `${(stats.mean_spiral * 100).toFixed(1)}%`, color: 'text-blue-400' },
          { label: 'Mean Bar Prob', value: `${(stats.mean_bar * 100).toFixed(1)}%`, color: 'text-purple-400' },
          { label: 'Mean Smoothness', value: `${(stats.mean_smooth * 100).toFixed(1)}%`, color: 'text-emerald-400' },
          { label: 'Sample Size', value: results.length, color: 'text-amber-400' },
        ].map((metric, i) => (
          <div key={i} className="bg-slate-900/40 border border-white/5 p-6 rounded-3xl text-center backdrop-blur-md">
            <p className="text-[9px] text-slate-500 uppercase font-black tracking-widest mb-2">{metric.label}</p>
            <p className={`text-2xl font-black mono tracking-tighter ${metric.color}`}>{metric.value}</p>
          </div>
        ))}
      </div>
    </div>
  );
};

export default IntelligencePanel;
