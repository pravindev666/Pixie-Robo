/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React, { useEffect, useRef, useState, useCallback } from 'react';
import { PixieRoboEngine } from './pixie-robo/PixieRoboEngine';
import { Expression, ThemeName, ParticleType, TimeOfDay } from './pixie-robo/types';
import {
  Sparkles,
  Zap,
  Volume2,
  Activity,
  Sun,
  Moon,
  CloudSun,
  Sunset,
  Monitor,
  RefreshCw,
  Cpu,
  MessageSquare,
  Play,
  RotateCcw,
  Sliders,
  HelpCircle
} from 'lucide-react';

export default function App() {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const engineRef = useRef<PixieRoboEngine | null>(null);

  // Local React state mirroring engine state for controls UI
  const [currentTheme, setCurrentTheme] = useState<ThemeName>('classic');
  const [currentExpression, setCurrentExpression] = useState<Expression>('neutral');
  const [currentWeather, setCurrentWeather] = useState<ParticleType>('dust');
  const [currentTimeOfDay, setCurrentTimeOfDay] = useState<TimeOfDay>('night');
  const [speakText, setSpeakText] = useState('Hello explorer! Let us build something together.');
  
  // Simulation panel options
  const [isStudioMode, setIsStudioMode] = useState(false); // Defaults to pristine Companion Mode
  const [isDevOverlayActive, setIsDevOverlayActive] = useState(false);
  const [socketPayload, setSocketPayload] = useState('{\n  "speech": "Systems online and fully optimized.",\n  "emotion": "proud"\n}');
  const [socketStatus, setSocketStatus] = useState<'connected' | 'disconnected' | 'connecting'>('connected');
  const [recentPacketsCount, setRecentPacketsCount] = useState(0);

  // Toggle studio mode with unified state syncing
  const toggleStudioMode = useCallback(() => {
    setIsStudioMode((prev) => {
      const next = !prev;
      if (engineRef.current) {
        engineRef.current.developerMode.setActive(next);
      }
      return next;
    });
  }, []);

  useEffect(() => {
    if (!canvasRef.current) return;

    // Instantiate Pixie-Robo Engine
    const engine = new PixieRoboEngine(canvasRef.current);
    engineRef.current = engine;

    // Set initial react mirrors
    setCurrentTheme(engine.themeManager.getTheme());
    setCurrentExpression(engine.characterEngine.state.currentExpression);
    setCurrentWeather(engine.particleEngine['currentType']);
    setCurrentTimeOfDay(engine.themeManager.getTimeOfDay());
    setSocketStatus(engine.socketClient.getStatus());

    // Register status change update loops to keep UI synced
    engine.socketClient.onStatusChange((status) => {
      setSocketStatus(status);
    });

    // Update payload packet counter dynamically
    const syncInterval = setInterval(() => {
      setRecentPacketsCount(engine.socketClient.getMessageCount());
      setIsDevOverlayActive(engine.developerMode.isActive());
      // Sync React studio mode state back if the engine toggles developer mode via keypress
      setIsStudioMode(engine.developerMode.isActive());
    }, 200);

    // Initial greeting from Pixie-Robo!
    setTimeout(() => {
      engine.speak("Welcome back. I am Pixie-Robo, your responsive desktop companion.");
      engine.setExpression('happy');
      setTimeout(() => engine.setExpression('neutral'), 3000);
    }, 1200);

    // Teardown
    return () => {
      clearInterval(syncInterval);
      engine.destroy();
    };
  }, []);

  // Global window event listener to catch Studio Mode shortcuts safely
  useEffect(() => {
    const handleGlobalKeyDown = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement;
      const isTyping = target && (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA' || target.isContentEditable);

      // F12 or Ctrl+Shift+D or command-modifiers
      const isCtrlShiftD = (e.ctrlKey || e.metaKey) && e.shiftKey && (e.key === 'd' || e.key === 'D');
      const isF12 = e.key === 'F12';
      const isNormalD = (e.key === 'd' || e.key === 'D') && !isTyping;

      if (isCtrlShiftD || isF12 || isNormalD) {
        if (isF12 || isCtrlShiftD) {
          e.preventDefault();
        }
        toggleStudioMode();
      }
    };

    window.addEventListener('keydown', handleGlobalKeyDown);
    return () => {
      window.removeEventListener('keydown', handleGlobalKeyDown);
    };
  }, [toggleStudioMode]);

  // --- UI Click Handlers ---

  const handleThemeChange = (theme: ThemeName) => {
    if (engineRef.current) {
      engineRef.current.setTheme(theme);
      setCurrentTheme(theme);
    }
  };

  const handleExpressionChange = (exp: Expression) => {
    if (engineRef.current) {
      engineRef.current.setExpression(exp);
      setCurrentExpression(exp);
    }
  };

  const handleWeatherChange = (weather: ParticleType) => {
    if (engineRef.current) {
      engineRef.current.setWeather(weather);
      setCurrentWeather(weather);
    }
  };

  const handleTimeOfDayChange = (time: TimeOfDay) => {
    if (engineRef.current) {
      engineRef.current.setTimeOfDay(time);
      setCurrentTimeOfDay(time);
    }
  };

  const handleSpeakSubmit = (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!speakText.trim()) return;

    if (engineRef.current) {
      engineRef.current.speak(speakText);
    }
  };

  const handleDirectAction = (action: 'nod' | 'shake' | 'blink' | 'twitch_left' | 'twitch_right' | 'twitch_both') => {
    if (!engineRef.current) return;
    const engine = engineRef.current;

    switch (action) {
      case 'nod':
        engine['triggerHeadNod']();
        break;
      case 'shake':
        engine['triggerHeadShake']();
        break;
      case 'blink':
        engine.characterEngine.triggerDirectBlink();
        break;
      case 'twitch_left':
        engine.characterEngine.triggerEarTwitch('left');
        break;
      case 'twitch_right':
        engine.characterEngine.triggerEarTwitch('right');
        break;
      case 'twitch_both':
        engine.characterEngine.triggerEarTwitch('both');
        break;
    }
  };

  const handleSendCustomPayload = () => {
    try {
      const parsed = JSON.parse(socketPayload);
      if (engineRef.current) {
        engineRef.current.socketClient.sendMockMessage(parsed);
      }
    } catch (err) {
      alert('Invalid JSON structure. Please verify keys and strings.');
    }
  };

  const toggleDevOverlay = () => {
    toggleStudioMode();
  };

  // Prebaked payload injector templates
  const injectPayloadTemplate = (template: 'curious' | 'cyber_snow' | 'speak_surprised') => {
    switch (template) {
      case 'curious':
        setSocketPayload(JSON.stringify({ emotion: 'curious', animation: 'twitch_right' }, null, 2));
        break;
      case 'cyber_snow':
        setSocketPayload(JSON.stringify({ theme: 'cyber', particle: 'snow', speech: "Let's change our mood completely!" }, null, 2));
        break;
      case 'speak_surprised':
        setSocketPayload(JSON.stringify({ emotion: 'surprised', speech: "Wow! What was that?", animation: 'blink' }, null, 2));
        break;
    }
  };

  const THEME_OPTIONS: { name: ThemeName; label: string; colorClass: string }[] = [
    { name: 'classic', label: 'Classic Wolf', colorClass: 'bg-slate-600 border-slate-400' },
    { name: 'white', label: 'White Wolf', colorClass: 'bg-slate-100 border-slate-300' },
    { name: 'black', label: 'Black Wolf', colorClass: 'bg-slate-900 border-slate-800' },
    { name: 'silver', label: 'Silver Wolf', colorClass: 'bg-slate-300 border-slate-100' },
    { name: 'forest', label: 'Forest Wolf', colorClass: 'bg-emerald-800 border-emerald-600' },
    { name: 'cyber', label: 'Cyber Wolf', colorClass: 'bg-indigo-900 border-pink-500' },
    { name: 'galaxy', label: 'Galaxy Wolf', colorClass: 'bg-purple-900 border-fuchsia-400' },
    { name: 'shadow', label: 'Shadow Wolf', colorClass: 'bg-zinc-800 border-purple-900' },
    { name: 'fire', label: 'Fire Wolf', colorClass: 'bg-red-950 border-orange-600' },
  ];

  const EXPRESSION_OPTIONS: { name: Expression; label: string }[] = [
    { name: 'neutral', label: 'Neutral' },
    { name: 'happy', label: 'Happy' },
    { name: 'curious', label: 'Curious' },
    { name: 'thinking', label: 'Thinking' },
    { name: 'listening', label: 'Listening' },
    { name: 'confused', label: 'Confused' },
    { name: 'excited', label: 'Excited' },
    { name: 'focused', label: 'Focused' },
    { name: 'relaxed', label: 'Relaxed' },
    { name: 'sleepy', label: 'Sleepy' },
    { name: 'yawning', label: 'Yawning' },
    { name: 'playful', label: 'Playful' },
    { name: 'proud', label: 'Proud' },
    { name: 'shy', label: 'Shy' },
    { name: 'concerned', label: 'Concerned' },
    { name: 'sad', label: 'Sad' },
    { name: 'disappointed', label: 'Disappointed' },
    { name: 'surprised', label: 'Surprised' },
    { name: 'celebrating', label: 'Celebrating' },
    { name: 'determined', label: 'Determined' },
    { name: 'angry', label: 'Angry' },
  ];

  const PARTICLE_OPTIONS: { name: ParticleType; label: string }[] = [
    { name: 'dust', label: 'Dust Motes' },
    { name: 'stars', label: 'Shining Stars' },
    { name: 'glow', label: 'Warm Glow' },
    { name: 'fireflies', label: 'Fireflies' },
    { name: 'magic', label: 'Magic Sparks' },
    { name: 'rain', label: 'Heavy Rain' },
    { name: 'snow', label: 'Gentle Snow' },
    { name: 'leaves', label: 'Fallen Leaves' },
  ];

  const TIMEOFDAY_OPTIONS: { name: TimeOfDay; label: string; icon: any }[] = [
    { name: 'morning', label: 'Morning Dawn', icon: Sun },
    { name: 'afternoon', label: 'Afternoon Clear', icon: CloudSun },
    { name: 'evening', label: 'Evening Sunset', icon: Sunset },
    { name: 'night', label: 'Deep Night', icon: Moon },
  ];

  return (
    <div className="flex h-screen w-screen flex-row overflow-hidden bg-slate-950 font-sans text-slate-100 select-none">
      {/* 1. MAIN COMPANION INTERACTIVE WINDOW */}
      <div className="relative flex flex-1 flex-col items-center justify-center bg-[#070b13]">
        
        {/* Canvas container with absolute bounding limits */}
        <div className="relative h-full w-full" id="robo-viewport">
          <canvas
            ref={canvasRef}
            className="block h-full w-full cursor-crosshair"
          />
        </div>

        {/* Floating Quick Action Overlays inside Viewport (Only shown when Studio Mode is active) */}
        {isStudioMode && (
          <div className="absolute top-5 left-5 flex flex-col gap-2 pointer-events-auto">
            <div className="flex items-center gap-2 rounded-full border border-slate-800 bg-slate-900/80 px-4 py-2 backdrop-blur-md">
              <span className="relative flex h-2 w-2">
                <span className={`absolute inline-flex h-full w-full animate-ping rounded-full opacity-75 ${socketStatus === 'connected' ? 'bg-emerald-400' : 'bg-red-400'}`}></span>
                <span className={`relative inline-flex h-2 w-2 rounded-full ${socketStatus === 'connected' ? 'bg-emerald-500' : 'bg-red-500'}`}></span>
              </span>
              <span className="text-xs font-mono font-medium text-slate-300">
                SOCKET: {socketStatus.toUpperCase()}
              </span>
            </div>
          </div>
        )}

        {isStudioMode && (
          <div className="absolute top-5 right-5 flex gap-2 pointer-events-auto">
            {/* Developer toggle shortcut hint */}
            <button
              onClick={toggleStudioMode}
              id="btn-toggle-dev"
              className="flex items-center gap-2 rounded-full border border-orange-500 bg-orange-950/40 px-4 py-2 text-xs font-mono font-medium text-orange-400 shadow-lg shadow-orange-500/10 backdrop-blur-md transition-all duration-200"
            >
              <Activity size={13} className="animate-pulse" />
              STUDIO METRICS [D]
            </button>
          </div>
        )}

        {/* Hover pointer feedback bar (Only shown in Studio Mode) */}
        {isStudioMode && (
          <div className="absolute bottom-5 left-5 rounded-lg border border-slate-800/40 bg-slate-950/60 px-3 py-1.5 text-[11px] font-mono text-slate-400 backdrop-blur-sm pointer-events-none">
            🖱️ Click canvas to spark reaction or drag to track cursor
          </div>
        )}

        {/* Discrete Floating Studio Mode Toggle (Subtle glass pill, low opacity to keep companion feel pure) */}
        <div className="absolute bottom-5 right-5 z-20 pointer-events-auto">
          <button
            onClick={toggleStudioMode}
            className={`flex items-center gap-2 rounded-full border px-3.5 py-2 text-xs font-mono font-semibold backdrop-blur-md transition-all duration-300 ${
              isStudioMode
                ? 'border-orange-500 bg-orange-950/50 text-orange-400 shadow-md shadow-orange-500/10'
                : 'border-slate-800/40 bg-slate-900/30 text-slate-400 opacity-20 hover:opacity-100 hover:border-slate-700 hover:text-slate-200'
            }`}
            title="Toggle Studio Mode (Ctrl+Shift+D, F12 or D)"
          >
            <Sliders size={13} className={isStudioMode ? 'animate-pulse' : ''} />
            <span>{isStudioMode ? 'CLOSE STUDIO' : 'STUDIO MODE'}</span>
          </button>
        </div>
      </div>

      {/* 2. CONTROL DECK (SIDEBAR CONTROL RIG) - Animates sliding smoothly with zero warp */}
      <div 
        className={`flex flex-col border-l border-slate-900 bg-slate-950 overflow-hidden transition-all duration-300 ease-in-out ${
          isStudioMode ? 'w-[400px] opacity-100' : 'w-0 opacity-0 border-l-transparent pointer-events-none'
        }`}
      >
        <div className="w-[400px] flex flex-col h-full overflow-y-auto shrink-0">
          
          {/* Workspace Brand Header */}
          <div className="flex flex-col border-b border-slate-900 p-5">
            <div className="flex items-center gap-2.5">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-orange-500 text-slate-950 shadow-md shadow-orange-500/10">
                <Cpu size={18} className="stroke-[2.5]" />
              </div>
              <div>
                <h1 className="text-sm font-bold tracking-wider text-slate-100">PIXIE-ROBO</h1>
                <p className="text-[10px] uppercase tracking-widest text-orange-500 font-bold font-mono">Living Companion Rig</p>
              </div>
            </div>
          </div>

          {/* Main Rig Controller Settings */}
          <div className="flex-1 space-y-6 p-5 pb-10">
            
            {/* SECTION A: DIRECT INPUT EXPRESS SPEECH */}
            <div className="space-y-3" id="express-speech-section">
              <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-400">
                <MessageSquare size={13} className="text-orange-500" />
                <h3>Expressive Speech Bubbles</h3>
              </div>
              <form onSubmit={handleSpeakSubmit} className="flex flex-col gap-2">
                <div className="relative">
                  <input
                    type="text"
                    value={speakText}
                    onChange={(e) => setSpeakText(e.target.value)}
                    placeholder="Type anything for Pixie-Robo to say..."
                    className="w-full rounded-lg border border-slate-800 bg-slate-900/60 px-3 py-2 text-xs text-slate-200 placeholder-slate-600 outline-none transition-all focus:border-orange-500/50 focus:bg-slate-900"
                  />
                </div>
                <button
                  type="submit"
                  id="btn-speak"
                  className="flex w-full items-center justify-center gap-1.5 rounded-lg bg-orange-600 px-3 py-2 text-xs font-semibold text-white shadow-md shadow-orange-600/10 transition-all hover:bg-orange-500 active:scale-[0.98]"
                >
                  <Volume2 size={13} />
                  Speak Text (With Lip-Sync)
                </button>
              </form>
            </div>

            {/* SECTION B: SELECT EXPRESSION */}
            <div className="space-y-3" id="expression-selector-section">
              <div className="flex items-center justify-between text-xs font-bold uppercase tracking-wider text-slate-400">
                <div className="flex items-center gap-2">
                  <Sliders size={13} className="text-orange-500" />
                  <h3>Set Emotion / Expression</h3>
                </div>
                <span className="rounded bg-slate-900 px-1.5 py-0.5 text-[9px] font-mono text-slate-500">
                  {currentExpression.toUpperCase()}
                </span>
              </div>
              <div className="grid grid-cols-3 gap-1.5">
                {EXPRESSION_OPTIONS.map((opt) => (
                  <button
                    key={opt.name}
                    onClick={() => handleExpressionChange(opt.name)}
                    className={`rounded-md border py-1.5 text-[11px] font-medium transition-all duration-150 ${
                      currentExpression === opt.name
                        ? 'border-orange-500/70 bg-orange-950/25 text-orange-400'
                        : 'border-slate-800 bg-slate-900/40 text-slate-400 hover:border-slate-700 hover:text-slate-200'
                    }`}
                  >
                    {opt.label}
                  </button>
                ))}
              </div>
            </div>

            {/* SECTION C: SELECT THEME FUR COLOR */}
            <div className="space-y-3" id="theme-selector-section">
              <div className="flex items-center justify-between text-xs font-bold uppercase tracking-wider text-slate-400">
                <div className="flex items-center gap-2">
                  <Zap size={13} className="text-orange-500" />
                  <h3>Companion Theme / Skin</h3>
                </div>
                <span className="rounded bg-slate-900 px-1.5 py-0.5 text-[9px] font-mono text-slate-500">
                  {currentTheme.toUpperCase()}
                </span>
              </div>
              <div className="grid grid-cols-3 gap-2">
                {THEME_OPTIONS.map((opt) => (
                  <button
                    key={opt.name}
                    onClick={() => handleThemeChange(opt.name)}
                    className={`flex items-center gap-2 rounded-md border p-2 text-left transition-all duration-150 ${
                      currentTheme === opt.name
                        ? 'border-orange-500/70 bg-orange-950/20'
                        : 'border-slate-800 bg-slate-900/20 hover:border-slate-700'
                    }`}
                  >
                    <span className={`h-3 w-3 rounded-full border ${opt.colorClass} shrink-0`} />
                    <span className={`text-[10px] font-semibold tracking-wide ${
                      currentTheme === opt.name ? 'text-orange-400' : 'text-slate-400'
                    }`}>
                      {opt.label.split(' ')[0]}
                    </span>
                  </button>
                ))}
              </div>
            </div>

            {/* SECTION D: INTERACTION TESTING TRIGGERS */}
            <div className="space-y-3" id="tactile-actions-section">
              <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-400">
                <Play size={13} className="text-orange-500" />
                <h3>Direct Impulse Animation Triggers</h3>
              </div>
              <div className="grid grid-cols-2 gap-1.5">
                <button
                  onClick={() => handleDirectAction('nod')}
                  className="rounded-md border border-slate-800 bg-slate-900/40 py-2 text-xs font-semibold text-slate-300 transition hover:border-slate-700 hover:bg-slate-900 hover:text-white"
                >
                  Trigger Head Nod (Yes)
                </button>
                <button
                  onClick={() => handleDirectAction('shake')}
                  className="rounded-md border border-slate-800 bg-slate-900/40 py-2 text-xs font-semibold text-slate-300 transition hover:border-slate-700 hover:bg-slate-900 hover:text-white"
                >
                  Trigger Head Shake (No)
                </button>
                <button
                  onClick={() => handleDirectAction('twitch_left')}
                  className="rounded-md border border-slate-800 bg-slate-900/40 py-2 text-xs font-semibold text-slate-300 transition hover:border-slate-700 hover:bg-slate-900 hover:text-white"
                >
                  Twitch Left Ear
                </button>
                <button
                  onClick={() => handleDirectAction('twitch_right')}
                  className="rounded-md border border-slate-800 bg-slate-900/40 py-2 text-xs font-semibold text-slate-300 transition hover:border-slate-700 hover:bg-slate-900 hover:text-white"
                >
                  Twitch Right Ear
                </button>
                <button
                  onClick={() => handleDirectAction('twitch_both')}
                  className="rounded-md border border-slate-800 bg-slate-900/40 py-2 text-xs font-semibold text-slate-300 transition hover:border-slate-700 hover:bg-slate-900 hover:text-white col-span-2"
                >
                  Trigger Double Ear Twitch
                </button>
              </div>
            </div>

            {/* SECTION E: ENVIRONMENTAL ATMOSPHERE */}
            <div className="grid grid-cols-2 gap-4" id="environment-grid-section">
              <div className="space-y-3">
                <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-400">
                  <Sparkles size={13} className="text-orange-500" />
                  <h3>Weather Effects</h3>
                </div>
                <select
                  value={currentWeather}
                  onChange={(e) => handleWeatherChange(e.target.value as ParticleType)}
                  className="w-full rounded-md border border-slate-800 bg-slate-900 px-2 py-1.5 text-xs text-slate-300 outline-none focus:border-orange-500/50"
                >
                  {PARTICLE_OPTIONS.map((opt) => (
                    <option key={opt.name} value={opt.name}>
                      {opt.label}
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-3">
                <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-400">
                  <Sun size={13} className="text-orange-500" />
                  <h3>Time Gradient</h3>
                </div>
                <select
                  value={currentTimeOfDay}
                  onChange={(e) => handleTimeOfDayChange(e.target.value as TimeOfDay)}
                  className="w-full rounded-md border border-slate-800 bg-slate-900 px-2 py-1.5 text-xs text-slate-300 outline-none focus:border-orange-500/50"
                >
                  {TIMEOFDAY_OPTIONS.map((opt) => (
                    <option key={opt.name} value={opt.name}>
                      {opt.label}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* SECTION F: WEBSOCKET SIMULATOR LAB */}
            <div className="rounded-lg border border-slate-900 bg-[#0a0f1d] p-4 space-y-3.5" id="websocket-simulator-section">
              <div className="flex items-center justify-between border-b border-slate-900 pb-2">
                <div className="flex items-center gap-2">
                  <Monitor size={14} className="text-orange-500" />
                  <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300">WebSocket Simulator</h3>
                </div>
                <span className="rounded bg-slate-900 px-1.5 py-0.5 text-[9px] font-mono text-slate-400">
                  {recentPacketsCount} Packets Rx
                </span>
              </div>

              <p className="text-[10px] text-slate-400 leading-relaxed">
                Use this lab to simulate real-time JSON packets that standard Python FastAPI backends will stream to the client.
              </p>

              {/* Quick inject template pills */}
              <div className="flex flex-wrap gap-1.5">
                <button
                  onClick={() => injectPayloadTemplate('curious')}
                  className="rounded bg-slate-900 px-2 py-1 text-[10px] text-slate-400 hover:bg-slate-800"
                >
                  + Template: Curious
                </button>
                <button
                  onClick={() => injectPayloadTemplate('cyber_snow')}
                  className="rounded bg-slate-900 px-2 py-1 text-[10px] text-slate-400 hover:bg-slate-800"
                >
                  + Template: Cyber/Snow
                </button>
                <button
                  onClick={() => injectPayloadTemplate('speak_surprised')}
                  className="rounded bg-slate-900 px-2 py-1 text-[10px] text-slate-400 hover:bg-slate-800"
                >
                  + Template: Surprised Voice
                </button>
              </div>

              {/* Raw JSON input box */}
              <div className="space-y-1.5">
                <textarea
                  value={socketPayload}
                  onChange={(e) => setSocketPayload(e.target.value)}
                  rows={4}
                  className="w-full rounded border border-slate-800 bg-[#05070e] p-2 font-mono text-[11px] text-emerald-400 outline-none focus:border-emerald-500/50"
                />
              </div>

              <button
                onClick={handleSendCustomPayload}
                id="btn-simulate-payload"
                className="flex w-full items-center justify-center gap-1.5 rounded bg-emerald-600 py-1.5 text-xs font-semibold text-white hover:bg-emerald-500 transition-all active:scale-[0.98]"
              >
                <RefreshCw size={12} className="animate-spin-slow" />
                Simulate Incoming Packet
              </button>
            </div>

          </div>
        </div>
      </div>
    </div>
  );
}
