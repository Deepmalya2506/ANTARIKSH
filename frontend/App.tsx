import React, { useState, useEffect, useRef, useMemo } from 'react';
import { ViewMode, BackendResult, SearchResponse, NeighborhoodStats } from './types';
import GalaxyCard from './components/GalaxyCard';
import IntelligencePanel from './components/IntelligencePanel';
import AladinSkyView from './components/AladinSkyView';
import { apiService } from './services/apiService';

/**
 * High-performance, universal Starfield with Realistic Parallax and Sporadic Twinkling.
 * Uses Lerp for smooth motion and Modulo for infinite seamless coverage.
 */
const Starfield: React.FC = () => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const targetMousePos = useRef({ x: 0, y: 0 });
  const currentMousePos = useRef({ x: 0, y: 0 });

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      targetMousePos.current = {
        x: (e.clientX / window.innerWidth) * 2 - 1,
        y: (e.clientY / window.innerHeight) * 2 - 1
      };
    };
    window.addEventListener('mousemove', handleMouseMove);
    return () => window.removeEventListener('mousemove', handleMouseMove);
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let width = window.innerWidth;
    let height = window.innerHeight;
    canvas.width = width;
    canvas.height = height;

    const starCount = 2800;
    const stars = Array.from({ length: starCount }, () => ({
      x: Math.random() * 4000,
      y: Math.random() * 4000,
      size: Math.random() * 1.1,
      pulseSpeed: 0.001 + Math.random() * 0.002,
      phase: Math.random() * Math.PI * 2,
      parallaxFactor: 5 + Math.random() * 35,
      color: Math.random() > 0.98 ? (Math.random() > 0.5 ? '#bfdbfe' : '#fee2e2') : '#ffffff',
      flare: 0,
      flareThreshold: 0.9997 + Math.random() * 0.0002
    }));

    const render = () => {
      currentMousePos.current.x += (targetMousePos.current.x - currentMousePos.current.x) * 0.05;
      currentMousePos.current.y += (targetMousePos.current.y - currentMousePos.current.y) * 0.05;

      ctx.fillStyle = '#010409';
      ctx.fillRect(0, 0, width, height);
      
      stars.forEach(s => {
        if (Math.random() > s.flareThreshold) {
          s.flare = 1.0;
        }
        if (s.flare > 0) {
          s.flare *= 0.96;
        }

        const pulse = (Math.sin(Date.now() * s.pulseSpeed + s.phase) + 1) * 0.1;
        const opacity = Math.min(0.8, 0.15 + pulse + s.flare * 0.4);
        
        const offsetX = currentMousePos.current.x * (s.size * s.parallaxFactor);
        const offsetY = currentMousePos.current.y * (s.size * s.parallaxFactor);

        let dx = (s.x - offsetX) % width;
        if (dx < 0) dx += width;
        let dy = (s.y - offsetY) % height;
        if (dy < 0) dy += height;

        ctx.fillStyle = s.color;
        ctx.globalAlpha = opacity;
        ctx.beginPath();
        ctx.arc(dx, dy, s.size, 0, Math.PI * 2);
        ctx.fill();
      });
      ctx.globalAlpha = 1.0;

      requestAnimationFrame(render);
    };

    render();
    const handleResize = () => {
      width = window.innerWidth;
      height = window.innerHeight;
      canvas.width = width;
      canvas.height = height;
    };
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  return <canvas ref={canvasRef} className="fixed inset-0 pointer-events-none z-0" />;
};

const App: React.FC = () => {
  const [view, setView] = useState<ViewMode>('LANDING');
  const [activeTab, setActiveTab] = useState<'GALLERY' | 'INTELLIGENCE' | 'SKY'>('GALLERY');
  const [isSearching, setIsSearching] = useState(false);
  const [isAutonomous, setIsAutonomous] = useState(false);
  const [searchResults, setSearchResults] = useState<BackendResult[]>([]);
  const [neighborhoodStats, setNeighborhoodStats] = useState<NeighborhoodStats | null>(null);
  const [queryImage, setQueryImage] = useState<string | null>(null);
  const [searchK, setSearchK] = useState(24);
  const [sortBy, setSortBy] = useState<'SIMILARITY' | 'MORPHOLOGY' | 'RA'>('SIMILARITY');
  const [isMusicPlaying, setIsMusicPlaying] = useState(true); // Default Audio: ON
  const audioRef = useRef<HTMLAudioElement>(null);

  // Softer, Bubble Pop Sound Effect
  const playBubbleSound = () => {
    try {
      const AudioCtx = window.AudioContext || (window as any).webkitAudioContext;
      const ctx = new AudioCtx();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      
      osc.type = 'sine';
      // Softer frequency sweep: 350Hz to 800Hz
      osc.frequency.setValueAtTime(350, ctx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(800, ctx.currentTime + 0.12);
      
      // Extremely soft gain
      gain.gain.setValueAtTime(0.02, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + 0.15);
      
      osc.connect(gain);
      gain.connect(ctx.destination);
      
      osc.start();
      osc.stop(ctx.currentTime + 0.2);
      
      setTimeout(() => ctx.close(), 300);
    } catch (e) {
      console.debug("Celestial SFX inhibited:", e);
    }
  };

  const handleInteraction = (fn?: () => void) => {
    playBubbleSound();
    
    // Ensure audio starts on first click if it was blocked
    if (audioRef.current && !isMusicPlaying) {
      audioRef.current.play().then(() => setIsMusicPlaying(true)).catch(() => {});
    }
    
    if (fn) fn();
  };

  // Music Loop and Volume Management
  useEffect(() => {
    const audio = audioRef.current;
    if (!audio) return;

    audio.volume = 0.2; // 20% Volume

    const handleTimeUpdate = () => {
      // Loop at 15 seconds
      if (audio.currentTime >= 14.8) {
        // Subtle volume ramp down before reset to avoid "sudden death"
        const remaining = 15 - audio.currentTime;
        if (remaining > 0) {
          audio.volume = Math.max(0, 0.2 * (remaining / 0.2));
        }
      } else if (audio.currentTime <= 0.5) {
        // Subtle volume ramp up after reset
        audio.volume = Math.min(0.2, 0.2 * (audio.currentTime / 0.5));
      } else {
        audio.volume = 0.2;
      }

      if (audio.currentTime >= 15) {
        audio.currentTime = 0;
      }
    };

    const startPlayback = () => {
      audio.play()
        .then(() => setIsMusicPlaying(true))
        .catch(() => {
          setIsMusicPlaying(false);
          // Wait for global user gesture
          const handleFirstGesture = () => {
            audio.play().then(() => {
              setIsMusicPlaying(true);
              window.removeEventListener('click', handleFirstGesture);
            });
          };
          window.addEventListener('click', handleFirstGesture);
        });
    };

    audio.addEventListener('timeupdate', handleTimeUpdate);
    startPlayback();

    return () => {
      audio.removeEventListener('timeupdate', handleTimeUpdate);
    };
  }, []);

  const sortedResults = useMemo(() => {
    const results = [...searchResults];
    if (sortBy === 'SIMILARITY') return results.sort((a, b) => b.similarity - a.similarity);
    if (sortBy === 'MORPHOLOGY') return results.sort((a, b) => a.profile.gz2_class.localeCompare(b.profile.gz2_class));
    if (sortBy === 'RA') return results.sort((a, b) => a.profile.ra - b.profile.ra);
    return results;
  }, [searchResults, sortBy]);

  const toggleMusic = () => {
    if (!audioRef.current) return;
    
    if (isMusicPlaying) {
      audioRef.current.pause();
      setIsMusicPlaying(false);
    } else {
      audioRef.current.play()
        .then(() => setIsMusicPlaying(true))
        .catch(() => setIsMusicPlaying(false));
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    handleInteraction();
    const reader = new FileReader();
    reader.onload = (event) => setQueryImage(event.target?.result as string);
    reader.readAsDataURL(file);

    setIsSearching(true);
    setIsAutonomous(false);
    
    try {
      const response: SearchResponse = await apiService.search(file, searchK);
      if (response.query_image?.startsWith('data:')) {
        setIsAutonomous(true);
      }
      setSearchResults(response.results || []);
      setNeighborhoodStats(response.neighborhood);
      setActiveTab('GALLERY');
    } catch (err) {
      console.error("Critical extraction failure:", err);
      alert("System Error: Celestial extraction failed completely.");
    } finally {
      setIsSearching(false);
    }
  };

  return (
    <div className="relative h-screen w-screen overflow-hidden flex flex-col bg-[#010409]">
      <Starfield />
      
      {/* 
        Persistent Ambient Loop 
        SoundHelix Song 17 begins with a beautiful, beat-less atmospheric drone perfect for 15s looping.
      */}
      <audio 
        ref={audioRef} 
        preload="auto"
        src="https://www.soundhelix.com/examples/mp3/SoundHelix-Song-17.mp3" 
      />

      {view === 'LANDING' ? (
        <div className="flex-1 flex flex-col animate-in fade-in duration-1000">
          <nav className="relative z-20 w-full px-16 py-8 flex items-center justify-between glass-navbar">
            <div className="flex items-center group cursor-pointer" onClick={() => handleInteraction(() => setView('LANDING'))}>
              <span className="text-xl font-black tracking-[0.5em] text-white transition-colors hover:text-cyan-400 uppercase">Antariksh</span>
            </div>

            <div className="flex items-center gap-14 absolute left-1/2 -translate-x-1/2">
              {['Observatory', 'Dataset', 'Intelligence'].map(item => (
                <button 
                  key={item} 
                  onClick={() => handleInteraction()}
                  className="text-[9px] font-bold text-white hover:text-cyan-400 uppercase tracking-[0.6em] transition-all hover:scale-105"
                >
                  {item}
                </button>
              ))}
            </div>

            <div className="flex items-center gap-6">
              <button 
                onClick={() => handleInteraction(toggleMusic)}
                className={`flex items-center gap-3 px-5 py-2 rounded-full text-[9px] font-black uppercase tracking-widest border transition-all neon-hover-blue ${isMusicPlaying ? 'border-cyan-400 text-cyan-400 shadow-[0_0_15px_rgba(0,242,255,0.3)]' : 'border-white/20 text-white'}`}
              >
                <div className="flex items-center gap-1">
                   {[1, 2, 3].map(i => (
                     <div key={i} className={`w-[2px] bg-current transition-all duration-300 ${isMusicPlaying ? 'animate-pulse' : 'h-1'}`} style={{ height: isMusicPlaying ? `${Math.random() * 8 + 4}px` : '4px' }}></div>
                   ))}
                </div>
                <span>{isMusicPlaying ? 'Audio: On' : 'Audio: Off'}</span>
              </button>

              <button 
                onClick={() => handleInteraction()}
                className="px-5 py-2 rounded-full text-[9px] font-black uppercase tracking-widest text-white border border-white/20 hover:border-cyan-400 transition-all neon-hover-blue"
              >
                Access
              </button>
            </div>
          </nav>

          <div className="flex-1 relative z-10 flex flex-col items-center justify-center text-center px-12 mb-20">
            <div className="mb-10">
              <span className="text-[9px] font-black text-white tracking-[1.5em] uppercase block opacity-80">
                Deep Neural Manifold Mapping
              </span>
            </div>
            
            <div className="relative py-4">
               <h1 className="text-[10rem] md:text-[16rem] font-black tracking-tighter select-none leading-none animated-cosmic-text">
                  ANTARIKSH
               </h1>
            </div>
            
            <p className="text-white text-sm md:text-lg font-light tracking-[0.4em] leading-relaxed max-w-4xl mx-auto mt-6 mb-16 uppercase opacity-90">
               Mapping galactic structures through high-dimensional search.
            </p>

            <div className="flex gap-8">
              <button 
                onClick={() => handleInteraction(() => setView('OBSERVATORY'))}
                className="px-10 py-4 bg-white text-black rounded-full font-black text-[10px] uppercase tracking-[0.5em] transition-all active:scale-95 border-2 border-transparent neon-hover-blue"
              >
                Start Probe
              </button>
              <button 
                onClick={() => handleInteraction()}
                className="px-10 py-4 bg-transparent border-2 border-white/20 text-white rounded-full font-black text-[10px] uppercase tracking-[0.5em] transition-all hover:bg-white/5 neon-hover-blue"
              >
                Research
              </button>
            </div>
          </div>

          <div className="absolute bottom-12 w-full px-16 flex justify-between items-center z-10">
            <div className="text-[9px] mono font-bold uppercase tracking-[0.5em] text-white opacity-60">LINK: Sloan Digital Sky Survey</div>
            <div className="text-[9px] mono font-bold uppercase tracking-[0.5em] text-white animate-pulse">SYSTEMS_ACTIVE</div>
            <div className="text-[9px] mono font-bold uppercase tracking-[0.5em] text-white opacity-60">COORD_99.1A</div>
          </div>
        </div>
      ) : (
        <div className="flex-1 flex flex-col h-full w-full animate-in slide-in-from-right duration-700 z-10">
          <header className="h-24 border-b border-white/5 bg-slate-950/40 backdrop-blur-3xl px-12 flex items-center justify-between shrink-0">
            <div className="flex items-center gap-8">
              <div className="flex items-center gap-5 cursor-pointer group" onClick={() => handleInteraction(() => setView('LANDING'))}>
                <div className="flex flex-col">
                  <h2 className="font-black tracking-tighter text-3xl text-white">ANTARIKSH</h2>
                  <span className="text-[9px] font-black text-blue-500/80 uppercase tracking-[0.4em]">Observatory Control</span>
                </div>
              </div>
              <div className="h-8 w-[1px] bg-white/5 mx-4"></div>
              
              <div className="flex gap-12 ml-4">
                {[
                  { id: 'GALLERY', label: 'Research Gallery' },
                  { id: 'INTELLIGENCE', label: 'Analysis Suite' },
                  { id: 'SKY', label: 'Mapping' }
                ].map(tab => (
                  <button 
                    key={tab.id}
                    onClick={() => handleInteraction(() => setActiveTab(tab.id as any))}
                    className={`relative py-2 text-[11px] font-black tracking-[0.4em] uppercase transition-all ${activeTab === tab.id ? 'text-blue-500/80' : 'text-white/20 hover:text-white'}`}
                  >
                    {tab.label}
                    {activeTab === tab.id && <div className="absolute -bottom-6 left-0 w-full h-0.5 bg-blue-600/40"></div>}
                  </button>
                ))}
              </div>
            </div>
            
            <div className="flex items-center gap-8">
              <button 
                onClick={() => handleInteraction(toggleMusic)}
                className={`flex items-center gap-3 px-4 py-2 rounded-xl text-[9px] font-bold uppercase tracking-widest border transition-all ${isMusicPlaying ? 'border-blue-500 text-blue-400 bg-blue-500/5 shadow-[0_0_10px_rgba(59,130,246,0.2)]' : 'border-white/5 text-slate-500 hover:text-white'}`}
              >
                <div className="flex items-center gap-1">
                   {[1, 2, 3].map(i => (
                     <div key={i} className={`w-[2px] bg-current transition-all duration-300 ${isMusicPlaying ? 'animate-pulse' : 'h-1'}`} style={{ height: isMusicPlaying ? `${Math.random() * 8 + 4}px` : '4px' }}></div>
                   ))}
                </div>
                <span>{isMusicPlaying ? 'Audio: On' : 'Audio: Off'}</span>
              </button>

              {isAutonomous && (
                <div className="px-4 py-2 bg-blue-500/10 border border-blue-500/20 rounded-full flex items-center gap-3">
                   <div className="w-1.5 h-1.5 bg-blue-500 rounded-full animate-pulse"></div>
                   <span className="text-[10px] mono text-blue-400 font-bold uppercase tracking-widest">Autonomous_Simulation</span>
                </div>
              )}
              <div className="px-4 py-2 bg-emerald-500/5 border border-emerald-500/10 rounded-full flex items-center gap-3">
                 <div className="w-1.5 h-1.5 bg-emerald-900/60 rounded-full animate-pulse"></div>
                 <span className="text-[10px] mono text-emerald-900 font-bold uppercase tracking-widest">Sys_Ready</span>
              </div>
              <button onClick={() => handleInteraction(() => setView('LANDING'))} className="text-[10px] font-black text-slate-500 hover:text-white uppercase tracking-[0.4em] transition-all">Return</button>
            </div>
          </header>

          <main className="flex-1 flex overflow-hidden">
            <aside className="w-[420px] border-r border-white/5 bg-slate-900/5 backdrop-blur-3xl p-12 flex flex-col gap-14 overflow-y-auto custom-scrollbar shrink-0">
              <div>
                <h3 className="text-[11px] font-black text-slate-700 uppercase tracking-[0.5em] mb-10 flex items-center gap-4">
                   <span className="w-8 h-[1px] bg-blue-900/30"></span> Signal Input
                </h3>
                <input type="file" id="upload" className="hidden" onChange={handleFileUpload} />
                <label htmlFor="upload" className="block w-full aspect-square rounded-[56px] border border-white/5 hover:border-blue-900/20 hover:bg-blue-950/10 transition-all duration-700 cursor-pointer flex flex-col items-center justify-center relative overflow-hidden group shadow-inner bg-black/20">
                  {queryImage ? (
                    <img src={queryImage} className="absolute inset-0 w-full h-full object-cover grayscale opacity-30 group-hover:grayscale-0 group-hover:opacity-80 transition-all duration-[2s]" alt="Query" />
                  ) : (
                    <div className="flex flex-col items-center gap-6 text-slate-800 group-hover:text-blue-900 transition-colors">
                      <div className="w-16 h-16 rounded-full bg-white/5 flex items-center justify-center border border-white/5 transition-transform group-hover:scale-105">
                        <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"></path></svg>
                      </div>
                      <span className="text-[10px] font-black uppercase tracking-[0.4em]">Celestial JPG/FITS</span>
                    </div>
                  )}
                </label>
              </div>

              <div className="space-y-12">
                <div className="space-y-6">
                  <div className="flex justify-between text-[11px] font-black text-slate-600 uppercase tracking-[0.4em]">
                    <span>Neighborhood (k)</span>
                    <span className="text-blue-800 mono bg-blue-900/5 px-4 py-1.5 rounded-lg">{searchK}</span>
                  </div>
                  <input type="range" min="5" max="50" value={searchK} onChange={(e) => setSearchK(parseInt(e.target.value))} className="w-full accent-blue-900 h-1 bg-white/5 rounded-full appearance-none cursor-pointer" />
                </div>
              </div>

              <div className="mt-auto border-t border-white/5 pt-10 text-[9px] mono text-slate-800 space-y-2 uppercase tracking-[0.3em] font-bold">
                 <div className="flex justify-between"><span>Database:</span> <span className="text-slate-700/60 uppercase">SDSS_Stable</span></div>
                 <div className="flex justify-between"><span>Latent Dims:</span> <span className="text-slate-700/60">2048-V</span></div>
              </div>
            </aside>

            <div className="flex-1 overflow-y-auto p-16 custom-scrollbar">
              {isSearching ? (
                <div className="h-full flex flex-col items-center justify-center gap-16">
                   <div className="relative">
                      <div className="w-40 h-40 border-[1px] border-blue-900/10 rounded-full animate-[ping_3s_linear_infinite] absolute inset-0"></div>
                      <div className="w-40 h-40 border-b-2 border-blue-900/40 rounded-full animate-spin relative z-10"></div>
                      <div className="absolute inset-0 flex items-center justify-center">
                         <span className="text-[9px] font-black text-blue-900/60 animate-pulse tracking-[0.5em]">EXTRACTING</span>
                      </div>
                   </div>
                </div>
              ) : searchResults.length > 0 ? (
                <div className="max-w-[1700px] mx-auto animate-in fade-in duration-1000">
                   {activeTab === 'GALLERY' && (
                     <div className="space-y-20">
                        <div className="flex items-center justify-between border-b border-white/5 pb-10">
                           <h3 className="text-3xl font-black text-white/90 uppercase tracking-tighter">Celestial Neighborhood</h3>
                        </div>
                        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 2xl:grid-cols-5 gap-10 pb-20">
                           {sortedResults.map((res, i) => (
                             <GalaxyCard key={res.filename + i} result={res} onClick={() => handleInteraction()} />
                           ))}
                        </div>
                     </div>
                   )}
                   {activeTab === 'INTELLIGENCE' && <IntelligencePanel results={searchResults} stats={neighborhoodStats} />}
                   {activeTab === 'SKY' && <div className="h-[75vh]"><AladinSkyView results={searchResults} /></div>}
                </div>
              ) : (
                <div className="h-full flex flex-col items-center justify-center opacity-10 text-center gap-12 animate-in fade-in duration-2000">
                   <div className="relative group">
                      <div className="w-64 h-64 border-2 border-dashed border-white/5 rounded-full flex items-center justify-center animate-[pulse_8s_infinite]">
                         <svg className="w-32 h-32 text-slate-800" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1" d="M3.055 11H5a2 2 0 012 2v1a2 2 0 002 2 2 2 0 012 2v2.945M8 3.935V5.5A2.5 2.5 0 0010.5 8h.5a2 2 0 012 2 2 2 0 002 2h1.5a2.5 2.5 0 012.5 2.5V14a2 2 0 002 2h1.065"></path></svg>
                      </div>
                   </div>
                </div>
              )}
            </div>
          </main>

          <footer className="h-16 border-t border-white/5 bg-slate-950/60 backdrop-blur-3xl px-12 flex items-center justify-between text-[9px] mono text-slate-800 font-bold uppercase shrink-0">
             <div className="flex gap-16 items-center">
                <span className="flex items-center gap-3"><div className="w-1.5 h-1.5 bg-blue-900/40 rounded-full"></div> ENGINE_STABLE</span>
             </div>
             <div className="flex gap-16 items-center">
                <span className="text-blue-950 tracking-[0.5em] font-black">ANTARIKSH_OBS_CORE</span>
                <span className="tracking-[0.5em]">{new Date().toLocaleTimeString()} UTC</span>
             </div>
          </footer>
        </div>
      )}
    </div>
  );
};

export default App;