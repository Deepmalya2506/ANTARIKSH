import React from 'react';
import { BackendResult } from '../types';
import { API_BASE_URL } from '../services/apiService';

interface Props {
  result: BackendResult;
  onClick?: () => void;
}

const GalaxyCard: React.FC<Props> = ({ result, onClick }) => {
  const { profile, similarity } = result;
  
  // Updated to use the specific streaming endpoint requested
  const imageUrl = `${API_BASE_URL}/galaxy/image/${profile.filename}`;

  const Metric = ({ label, value, color }: { label: string, value: number, color: string }) => (
    <div className="flex flex-col gap-1">
      <div className="flex justify-between items-center text-[7px] font-black uppercase tracking-widest text-slate-500">
        <span>{label}</span>
        <span className="mono text-slate-300">{(value * 100).toFixed(0)}%</span>
      </div>
      <div className="h-0.5 w-full bg-white/5 rounded-full overflow-hidden">
        <div 
          className={`h-full ${color} transition-all duration-1000`} 
          style={{ width: `${value * 100}%` }}
        ></div>
      </div>
    </div>
  );

  return (
    <div 
      onClick={onClick}
      className="group bg-slate-900/40 border border-white/5 hover:border-blue-500/50 rounded-[32px] p-5 transition-all cursor-pointer flex flex-col gap-5 relative overflow-hidden backdrop-blur-md"
    >
      {/* Similarity Badge */}
      <div className="absolute top-4 right-4 z-10 bg-blue-600/20 text-blue-400 text-[9px] font-black px-4 py-1.5 rounded-full border border-blue-500/30 backdrop-blur-md">
        {(similarity * 100).toFixed(1)}% SIMILARITY
      </div>
      
      {/* Image Container */}
      <div className="aspect-square w-full rounded-[24px] overflow-hidden bg-black/40 relative border border-white/5 shadow-inner">
        <img 
          src={imageUrl} 
          alt={profile.filename}
          className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-1000 opacity-90 group-hover:opacity-100"
          loading="lazy"
          onError={(e) => {
            (e.target as HTMLImageElement).src = `https://via.placeholder.com/400x400/020617/ffffff?text=${profile.filename}`;
          }}
        />
        <div className="absolute inset-0 bg-gradient-to-t from-slate-950/90 via-transparent to-transparent opacity-60 group-hover:opacity-40 transition-opacity"></div>
        
        {/* Quick Coordinate Overlay */}
        <div className="absolute bottom-3 left-3 flex gap-2">
           <span className="text-[8px] mono text-white/40 bg-black/60 px-2 py-0.5 rounded border border-white/5">RA: {profile.ra.toFixed(2)}</span>
           <span className="text-[8px] mono text-white/40 bg-black/60 px-2 py-0.5 rounded border border-white/5">DEC: {profile.dec.toFixed(2)}</span>
        </div>
      </div>
      
      {/* Metadata Section */}
      <div className="flex flex-col gap-4">
        <div className="flex justify-between items-center">
           <div className="flex flex-col">
              <h3 className="text-xs font-black text-slate-100 tracking-tight">{profile.filename}</h3>
              <span className="text-[9px] text-slate-500 uppercase font-black tracking-widest mt-0.5">Catalog ID</span>
           </div>
           <div className="px-3 py-1 bg-white/5 rounded-lg border border-white/5">
              <span className="text-[10px] mono text-blue-400 font-black">{profile.gz2_class}</span>
           </div>
        </div>
        
        {/* Morphology Metrics Grid */}
        <div className="grid grid-cols-2 gap-x-6 gap-y-3 pt-4 border-t border-white/5">
          <Metric label="Spiral" value={profile.p_spiral} color="bg-blue-500" />
          <Metric label="Barred" value={profile.p_bar} color="bg-purple-500" />
          <Metric label="Features" value={profile.p_features} color="bg-emerald-500" />
          <Metric label="Smooth" value={profile.p_smooth} color="bg-amber-500" />
        </div>
      </div>

      {/* Decorative Scan Line */}
      <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-transparent via-blue-500/20 to-transparent -translate-x-full group-hover:translate-x-full transition-transform duration-1000 ease-in-out"></div>
    </div>
  );
};

export default GalaxyCard;