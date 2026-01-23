import React, { useEffect, useRef, useState } from 'react';
import { BackendResult } from '../types';

interface Props {
  results: BackendResult[];
}

declare var A: any; // Aladin Lite global variable

const AladinSkyView: React.FC<Props> = ({ results }) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const aladinRef = useRef<any>(null);
  const [isLoaded, setIsLoaded] = useState(false);

  useEffect(() => {
    const checkAladin = setInterval(() => {
      if (typeof A !== 'undefined') {
        clearInterval(checkAladin);
        setIsLoaded(true);
      }
    }, 100);
    return () => clearInterval(checkAladin);
  }, []);

  useEffect(() => {
    if (!isLoaded || !containerRef.current || results.length === 0) return;

    // Calculate mean center for the initial view
    const avgRa = results.reduce((sum, res) => sum + res.profile.ra, 0) / results.length;
    const avgDec = results.reduce((sum, res) => sum + res.profile.dec, 0) / results.length;

    if (!aladinRef.current) {
      aladinRef.current = A.aladin(containerRef.current, {
        survey: "P/DSS2/color",
        fov: 1.5,
        target: `${avgRa} ${avgDec}`,
        showLayersControl: true,
        showGotoControl: false,
        showZoomControl: true,
        showFullscreenControl: false,
        showReticle: true,
      });
    } else {
      aladinRef.current.gotoRaDec(avgRa, avgDec);
    }

    // Remove previous catalogs to avoid duplicates on prop changes
    aladinRef.current.removeLayers();

    // Setup Catalog for neighbors
    const neighborsCatalog = A.catalog({
      name: 'Retrieved Neighbors',
      sourceSize: 16,
      color: '#3b82f6',
      shape: 'circle',
      onClick: 'showPopup' // Built-in Aladin popup trigger
    });

    // Setup Catalog for the query image (distinguishable)
    const queryCatalog = A.catalog({
      name: 'Search Target',
      sourceSize: 22,
      color: '#eab308',
      shape: 'square',
      onClick: 'showPopup'
    });

    aladinRef.current.addCatalog(neighborsCatalog);
    aladinRef.current.addCatalog(queryCatalog);

    results.forEach(res => {
      // Determine if this is the original query galaxy (similarity usually 1.0 or very close)
      const isQuery = res.similarity >= 0.9999;
      
      // Create source with data that Aladin uses for popups
      const source = A.source(res.profile.ra, res.profile.dec, {
        name: res.profile.filename,
        // Aladin v2 uses popupTitle and popupDesc if provided in the properties object
        popupTitle: res.profile.filename,
        popupDesc: `
          <div style="background: #020617; color: #f8fafc; padding: 12px; border-radius: 8px; font-family: 'Space Grotesk', sans-serif; border: 1px solid rgba(255,255,255,0.1);">
            <div style="font-size: 10px; text-transform: uppercase; letter-spacing: 0.1em; color: #64748b; margin-bottom: 4px;">Morphology</div>
            <div style="font-size: 14px; font-weight: 800; color: #60a5fa; margin-bottom: 8px;">${res.profile.gz2_class}</div>
            <div style="height: 1px; background: rgba(255,255,255,0.05); margin-bottom: 8px;"></div>
            <div style="display: flex; justify-content: space-between; font-size: 10px; font-family: 'JetBrains Mono', monospace;">
              <span style="color: #475569;">RA: ${res.profile.ra.toFixed(4)}</span>
              <span style="color: #475569;">DEC: ${res.profile.dec.toFixed(4)}</span>
            </div>
            <div style="margin-top: 6px; font-size: 10px; font-weight: bold; color: ${isQuery ? '#eab308' : '#3b82f6'};">
              ${isQuery ? 'PRIMARY QUERY TARGET' : `SIMILARITY: ${(res.similarity * 100).toFixed(2)}%`}
            </div>
          </div>
        `
      });

      if (isQuery) {
        queryCatalog.addSources([source]);
      } else {
        neighborsCatalog.addSources([source]);
      }
    });

  }, [isLoaded, results]);

  return (
    <div className="w-full h-full min-h-[500px] bg-slate-950/40 border border-white/5 rounded-[40px] relative overflow-hidden backdrop-blur-xl flex flex-col shadow-2xl">
      {/* HUD Header */}
      <div className="absolute top-6 left-8 bg-slate-900/90 border border-white/10 px-6 py-3 rounded-full text-[10px] font-black text-slate-300 flex items-center gap-6 backdrop-blur-3xl z-20 uppercase tracking-[0.2em] shadow-2xl">
        <div className="flex items-center gap-2">
          <div className="w-2.5 h-2.5 bg-blue-500 rounded-full animate-pulse shadow-[0_0_12px_#3b82f6]"></div>
          <span className="text-white">Aladin Sky Projection</span>
        </div>
        <div className="h-4 w-[1px] bg-white/10"></div>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
             <div className="w-2 h-2 bg-yellow-500/60 border border-yellow-500"></div>
             <span className="text-[9px]">Query</span>
          </div>
          <div className="flex items-center gap-2">
             <div className="w-2 h-2 rounded-full bg-blue-500/60 border border-blue-500"></div>
             <span className="text-[9px]">Neighbors</span>
          </div>
        </div>
      </div>
      
      {!isLoaded && (
        <div className="absolute inset-0 z-10 flex items-center justify-center bg-slate-950/80 backdrop-blur-md">
           <div className="flex flex-col items-center gap-8">
              <div className="relative">
                <div className="w-16 h-16 border-4 border-white/5 rounded-full"></div>
                <div className="w-16 h-16 border-t-4 border-blue-500 rounded-full animate-spin absolute top-0"></div>
              </div>
              <span className="text-[11px] mono text-slate-400 uppercase tracking-[0.4em] animate-pulse">Initializing Aladin-Lite v2</span>
           </div>
        </div>
      )}
      
      <div 
        ref={containerRef} 
        id="aladin-lite-div" 
        className="w-full h-full cursor-crosshair opacity-90 hover:opacity-100 transition-opacity duration-700"
      />
      
      {/* Technical Metadata Footer */}
      <div className="absolute bottom-6 left-8 z-20 flex gap-4">
        <div className="bg-black/60 backdrop-blur-2xl border border-white/5 px-5 py-3 rounded-2xl">
           <p className="text-[8px] mono text-slate-500 uppercase font-black mb-1.5 tracking-widest">Projection System</p>
           <p className="text-[10px] mono text-blue-400 font-bold uppercase">ICRS / SIN • 0.1" RES</p>
        </div>
        <div className="bg-black/60 backdrop-blur-2xl border border-white/5 px-5 py-3 rounded-2xl">
           <p className="text-[8px] mono text-slate-500 uppercase font-black mb-1.5 tracking-widest">Current Dataset</p>
           <p className="text-[10px] mono text-emerald-400 font-bold uppercase">DSS2 / COLOR SURVEY</p>
        </div>
      </div>
    </div>
  );
};

export default AladinSkyView;