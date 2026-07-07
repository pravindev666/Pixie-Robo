/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { CharacterEngine } from './character_engine';
import { ThemeManager } from './theme_manager';
import { BackgroundEngine } from './background_engine';
import { ParticleEngine } from './particle_engine';
import { SpeechEngine } from './speech_engine';
import { SocketClient, SocketMessage } from './socket_client';
import { DeveloperMode } from './developer_mode';
import { WolfRenderer } from './wolf_renderer';
import { Expression, ThemeName, ParticleType, DevMetrics, TimeOfDay } from './types';
import { SensorsController } from './SensorsController';
import { ExpressionEngine } from './expression_engine';

export class PixieRoboEngine {
  private canvas: HTMLCanvasElement;
  private ctx: CanvasRenderingContext2D;
  private animFrameId: number | null = null;
  private lastTime = 0;

  // Engine Sub-Modules
  public characterEngine: CharacterEngine;
  public themeManager: ThemeManager;
  public backgroundEngine: BackgroundEngine;
  public particleEngine: ParticleEngine;
  public speechEngine: SpeechEngine;
  public socketClient: SocketClient;
  public developerMode: DeveloperMode;
  public sensorsController: SensorsController;
  private renderer: WolfRenderer;

  // Performance/FPS Stats
  private fpsHistory: number[] = [];
  private fpsTimer = 0;
  private frameCount = 0;
  private currentFps = 60;
  private lastFrameDurationMs = 0;

  // Event Listeners for clean teardown
  private resizeObserver: ResizeObserver | null = null;

  constructor(canvas: HTMLCanvasElement) {
    this.canvas = canvas;
    const context = canvas.getContext('2d');
    if (!context) {
      throw new Error('Failed to obtain CanvasRenderingContext2D');
    }
    this.ctx = context;

    // Instantiate Independent Modular Sub-systems
    this.characterEngine = new CharacterEngine();
    this.themeManager = new ThemeManager();
    this.backgroundEngine = new BackgroundEngine(this.themeManager.getTimeOfDay());
    this.particleEngine = new ParticleEngine();
    this.speechEngine = new SpeechEngine();
    this.socketClient = new SocketClient();
    this.developerMode = new DeveloperMode();
    this.renderer = new WolfRenderer();

    // Sensors & Voice Listener (activated by user via on-screen button)
    this.sensorsController = new SensorsController(
      this.characterEngine,
      this.speechEngine
    );

    // Set default particle type based on time/theme
    this.particleEngine.setParticleType('dust');

    // Wire-up Sub-Systems
    this.setupWebSocketListeners();
    this.setupInteractivity();
    this.handleResize();
    this.startLoop();
  }

  /**
   * Setup Real-Time Socket callback interactions
   */
  private setupWebSocketListeners() {
    this.socketClient.onMessage((msg: SocketMessage) => {
      // 1. Log socket payload to developer metrics console
      this.developerMode.addLog(`RECV: ${JSON.stringify(msg)}`);

      const raw = msg as any;
      if (raw.event_type === 'StateChanged' && raw.payload) {
        const state = raw.payload.state || raw.payload.behavior;
        if (state) {
          const mappedState = state.toLowerCase();
          if (mappedState === 'sleeping' || mappedState === 'sleepy') {
            this.setExpression('sleepy');
          } else if (mappedState === 'curious' || mappedState === 'observing') {
            this.setExpression('curious');
          } else if (mappedState === 'excited') {
            this.setExpression('excited');
          } else if (mappedState === 'waking') {
            this.setExpression('surprised');
            setTimeout(() => this.setExpression('neutral'), 2000);
          } else {
            this.setExpression('relaxed');
          }
        }
      }

      // 2. React to Emotion / Expression Changes
      if (msg.emotion) {
        this.setExpression(msg.emotion);
      }

      // 3. React to Animations
      if (msg.animation) {
        switch (msg.animation) {
          case 'blink':
            this.characterEngine.triggerDirectBlink();
            break;
          case 'twitch_left':
            this.characterEngine.triggerEarTwitch('left');
            break;
          case 'twitch_right':
            this.characterEngine.triggerEarTwitch('right');
            break;
          case 'twitch_both':
            this.characterEngine.triggerEarTwitch('both');
            break;
          case 'yawn':
            this.setExpression('yawning');
            setTimeout(() => this.setExpression('neutral'), 1800);
            break;
          case 'shake':
            this.triggerHeadShake();
            break;
          case 'nod':
            this.triggerHeadNod();
            break;
        }
      }

      // 4. React to Speech Requests
      if (msg.speech) {
        this.speak(msg.speech);
      }

      // 5. React to Particle Weather switches
      if (msg.particle) {
        this.particleEngine.setParticleType(msg.particle);
        this.developerMode.addLog(`WEATHER: ${msg.particle}`);
      }

      // 6. React to Theme modifications
      if (msg.theme) {
        const themeLower = msg.theme.toLowerCase() as ThemeName;
        this.setTheme(themeLower);
      }

      // 7. React to real backend ActionRequested events (companion reminders, expressions)
      if (raw.event_type === 'ActionRequested' && raw.payload) {
        const p = raw.payload;
        if (p.speech) {
          this.speak(p.speech);
        }
        if (p.emotion) {
          this.setExpression(p.emotion as Expression);
        }
        if (p.contract?.animation) {
          // Trigger animation from expression contract
          const anim = p.contract.animation;
          if (anim === 'ear_twitch') this.characterEngine.triggerEarTwitch('both');
          if (anim === 'blink') this.characterEngine.triggerDirectBlink();
        }
      }

      // 8. React to RoutineTriggered events (daily schedule)
      if (raw.event_type === 'RoutineTriggered' && raw.payload) {
        const p = raw.payload;
        if (p.speech) {
          this.speak(p.speech);
        }
        if (p.emotion) {
          this.setExpression(p.emotion as Expression);
        }
        this.developerMode.addLog(`ROUTINE: ${p.routine} @ ${p.time}`);
      }

      // 9. React to WaterReminder events
      if (raw.event_type === 'WaterReminder' && raw.payload) {
        if (raw.payload.speech) {
          this.speak(raw.payload.speech);
        }
        this.setExpression('concerned');
        this.characterEngine.triggerEarTwitch('both');
      }

      // 10. Face Position Tracking — backend camera sends face coords
      if (raw.event_type === 'FacePosition' && raw.payload) {
        const fx = raw.payload.center_x || 0;
        const fy = raw.payload.center_y || 0;
        this.characterEngine.setLookTarget(fx, fy, true);
      }

      // 11. Person Detected — someone appeared in front of camera
      if (raw.event_type === 'PersonDetected') {
        this.setExpression('curious');
        this.characterEngine.triggerEarTwitch('both');
        this.developerMode.addLog('CAMERA: Person detected!');
      }

      // 12. Person Left — no face for 30+ seconds
      if (raw.event_type === 'PersonLeft') {
        this.setExpression('relaxed');
        this.developerMode.addLog('CAMERA: Person left.');
      }

      // 13. Brightness Changed — room lighting awareness
      if (raw.event_type === 'BrightnessChanged' && raw.payload) {
        const level = raw.payload.level;
        if (level === 'dark') {
          this.setTheme('midnight' as ThemeName);
        } else if (level === 'bright') {
          this.setTheme('forest' as ThemeName);
        }
        this.developerMode.addLog(`BRIGHTNESS: ${level} (${raw.payload.brightness})`);
      }

      // 14. Face Captured — person registration success
      if (raw.event_type === 'FaceCaptured' && raw.payload) {
        this.setExpression('excited');
        this.characterEngine.triggerEarTwitch('both');
        this.developerMode.addLog(`FACE REGISTERED: ${raw.payload.name}`);
      }

      // 15. MicroExpressionTick — sync offline micro-movements to backend's biological drive
      if (raw.event_type === 'MicroExpressionTick' && raw.payload) {
        const p = raw.payload;
        const config = EXPRESSION_CONFIGS[this.characterEngine.state.currentExpression] || EXPRESSION_CONFIGS.neutral;

        if (p.pupil && typeof p.pupil.size === 'number') {
          this.characterEngine.state.pupilDilation = p.pupil.size;
        }
        if (p.breath && typeof p.breath.value === 'number') {
          this.characterEngine.state.breathingAmplitude = p.breath.value * 6.0;
        }
        if (p.blink) {
          this.characterEngine.triggerDirectBlink();
        }
        if (p.saccade) {
          let sx = 0, sy = 0;
          if (p.saccade.direction === 'left') sx = -p.saccade.magnitude;
          else if (p.saccade.direction === 'right') sx = p.saccade.magnitude;
          else if (p.saccade.direction === 'up') sy = -p.saccade.magnitude;
          else if (p.saccade.direction === 'down') sy = p.saccade.magnitude;
          this.characterEngine.setLookTarget(sx * 4.0, sy * 4.0, false);
          setTimeout(() => {
            this.characterEngine.setLookTarget(0, 0, false);
          }, p.saccade.return_ms || 600);
        }
        if (p.ear) {
          const angleOffset = (p.ear.angle || 0) * (Math.PI / 180);
          this.characterEngine.state.earsPhysics.left.target = config.earLeftAngle + angleOffset + ((p.ear.droop || 0) * 0.4);
          this.characterEngine.state.earsPhysics.right.target = config.earRightAngle - angleOffset - ((p.ear.droop || 0) * 0.4);
        }
        if (p.ear_flick) {
          const dir = p.ear_flick.direction === 'left' ? 'left' : p.ear_flick.direction === 'right' ? 'right' : 'both';
          this.characterEngine.triggerEarTwitch(dir);
        }
        if (p.weight_shift) {
          let tx = 0, ty = 0;
          if (p.weight_shift.direction === 'left') tx = -10;
          else if (p.weight_shift.direction === 'right') tx = 10;
          else if (p.weight_shift.direction === 'forward') ty = -10;
          this.characterEngine.state.headPhysics.translationX.target = tx;
          this.characterEngine.state.headPhysics.translationY.target = ty;
          setTimeout(() => {
            this.characterEngine.state.headPhysics.translationX.target = 0;
            this.characterEngine.state.headPhysics.translationY.target = 0;
          }, p.weight_shift.duration_ms || 1200);
        }
      }

      // 16. ReunionGreeting — user returned after some time
      if (raw.event_type === 'ReunionGreeting' && raw.payload) {
        const p = raw.payload;
        if (p.speech) {
          this.speak(p.speech);
        }
        if (p.tier === 'warm_glance') {
          this.setExpression('relaxed');
          this.characterEngine.triggerEarTwitch('both');
        } else if (p.tier === 'gentle_welcome') {
          this.setExpression('relaxed');
        } else if (p.tier === 'warm_reunion') {
          this.setExpression('happy');
        } else if (p.tier === 'warmest_reunion') {
          this.setExpression('excited');
        }
        this.developerMode.addLog(`REUNION: Tier ${p.tier} after ${p.gap_seconds}s`);
      }

      // 17. FarewellExpressed — user leaving room
      if (raw.event_type === 'FarewellExpressed' && raw.payload) {
        const p = raw.payload;
        if (p.speech) {
          this.speak(p.speech);
        }
        this.setExpression('sad');
        setTimeout(() => this.setExpression('neutral'), 6000);
        this.developerMode.addLog(`FAREWELL: Backpack grab status: ${p.backpack_detected}`);
      }

      // 18. UnusuallyQuiet — quiet detection trigger
      if (raw.event_type === 'UnusuallyQuiet' && raw.payload) {
        const p = raw.payload;
        if (p.speech) {
          this.speak(p.speech);
        }
        this.setExpression('listening');
        this.developerMode.addLog(`QUIET: Normal avg ${p.running_avg} vs recent ${p.recent_avg}`);
      }

      // 19. VoiceFamiliarityAssessed — voice encounter profiling
      if (raw.event_type === 'VoiceFamiliarityAssessed' && raw.payload) {
        const p = raw.payload;
        this.developerMode.addLog(`VOICE: Encounter #${p.count} -> ${p.familiarity.toUpperCase()}`);
      }
    });

    this.socketClient.onStatusChange((status) => {
      this.developerMode.addLog(`SOCKET STATUS: ${status.toUpperCase()}`);
    });

    this.socketClient.connect();
  }

  /**
   * Setup physical cursor tracking and canvas touch/click interactivity
   */
  private setupInteractivity() {
    // 1. Mouse coordinates look-at tracker
    const handlePointerMove = (e: PointerEvent) => {
      const rect = this.canvas.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;

      // Map to normalized -1.0 to 1.0 range
      const lookX = ((x / rect.width) - 0.5) * 2.0;
      const lookY = ((y / rect.height) - 0.5) * 2.0;

      // Update look target
      this.characterEngine.setLookTarget(lookX, lookY, true);
    };

    const handlePointerLeave = () => {
      // Revert head to straight forward, enabling natural look-around behaviors
      this.characterEngine.setLookTarget(0, 0, false);
    };

    // 2. Click interaction triggers
    const handlePointerDown = (e: PointerEvent) => {
      const rect = this.canvas.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;

      // Emit nice, responsive particles at cursor location
      const colors = this.themeManager.getColors().particles;
      this.particleEngine.emit(x, y, 12, colors);

      // Trigger standard reactive physical animations
      const rand = Math.random();
      if (rand < 0.3) {
        this.characterEngine.triggerEarTwitch('both');
        this.developerMode.addLog('TACTILE: Ear twitch triggered.');
      } else if (rand < 0.6) {
        this.characterEngine.triggerDirectBlink();
        this.developerMode.addLog('TACTILE: Eye blink triggered.');
      } else {
        // Soft happy smile interaction
        const prevExpression = this.characterEngine.state.currentExpression;
        this.setExpression('happy');
        this.developerMode.addLog('TACTILE: Sparked happy reaction.');
        setTimeout(() => {
          if (this.characterEngine.state.currentExpression === 'happy') {
            this.setExpression(prevExpression);
          }
        }, 1500);
      }
    };

    // 3. Handle Keyboard Developer Toggles ('D')
    const handleKeyDown = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement;
      if (target && (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA' || target.isContentEditable)) {
        return;
      }
      if (e.key === 'd' || e.key === 'D') {
        this.developerMode.toggle();
      }
    };

    // Attach listener triggers
    this.canvas.addEventListener('pointermove', handlePointerMove);
    this.canvas.addEventListener('pointerleave', handlePointerLeave);
    this.canvas.addEventListener('pointerdown', handlePointerDown);
    window.addEventListener('keydown', handleKeyDown);

    // Register cleaner
    this.cleanupInteractivity = () => {
      this.canvas.removeEventListener('pointermove', handlePointerMove);
      this.canvas.removeEventListener('pointerleave', handlePointerLeave);
      this.canvas.removeEventListener('pointerdown', handlePointerDown);
      window.removeEventListener('keydown', handleKeyDown);
    };
  }

  private cleanupInteractivity() {}

  /**
   * Resizes the canvas with HDPI support for retina/pixel sharp quality
   */
  private handleResize() {
    this.resizeObserver = new ResizeObserver((entries) => {
      for (const entry of entries) {
        const { width, height } = entry.contentRect;
        
        // Match physical size to pixel ratio for vector crispness
        const dpr = window.devicePixelRatio || 1;
        this.canvas.width = width * dpr;
        this.canvas.height = height * dpr;
        
        this.canvas.style.width = `${width}px`;
        this.canvas.style.height = `${height}px`;
        
        this.ctx.scale(dpr, dpr);
        
        // Log resize debug log
        this.developerMode.addLog(`RESIZE: Canvas sized to [${Math.round(width)}x${Math.round(height)}]`);
      }
    });

    this.resizeObserver.observe(this.canvas.parentElement || this.canvas);
  }

  /**
   * Start the rendering requestAnimationFrame loop
   */
  private startLoop() {
    this.lastTime = performance.now();
    
    const loop = (timestamp: number) => {
      const frameStartTime = performance.now();
      
      // Calculate high-precision deltaTime
      let deltaTimeSec = (timestamp - this.lastTime) / 1000;
      this.lastTime = timestamp;

      // Protection against background tab frozen delta spikes
      if (deltaTimeSec > 0.15) {
        deltaTimeSec = 0.016; // recovery frame time
      }

      this.update(deltaTimeSec);
      this.draw();

      // Compute FPS Frame rate metrics
      this.frameCount++;
      this.fpsTimer += deltaTimeSec;
      if (this.fpsTimer >= 1.0) {
        this.currentFps = this.frameCount;
        this.frameCount = 0;
        this.fpsTimer = 0;
      }

      // Compute CPU load rendering durations
      const frameEndTime = performance.now();
      this.lastFrameDurationMs = frameEndTime - frameStartTime;

      this.animFrameId = requestAnimationFrame(loop);
    };

    this.animFrameId = requestAnimationFrame(loop);
  }

  /**
   * Primary game engine Update tick
   */
  private update(deltaTimeSec: number) {
    const width = this.canvas.width / (window.devicePixelRatio || 1);
    const height = this.canvas.height / (window.devicePixelRatio || 1);
    const colors = this.themeManager.getColors();

    // 1. Update background atmospheric gradient transitions
    this.backgroundEngine.update(deltaTimeSec);

    // 2. Update character model physical components
    const isOfflineMode = this.socketClient.getStatus() !== 'connected';
    this.characterEngine.update(deltaTimeSec, isOfflineMode);

    // 3. Update active atmospheric weather particles
    this.particleEngine.update(deltaTimeSec, width, height, colors.particles);

    // 4. Update typing bubble speech states
    this.speechEngine.update(deltaTimeSec, this.characterEngine.state);
  }

  /**
   * Primary game engine Draw tick
   */
  private draw() {
    const width = this.canvas.width / (window.devicePixelRatio || 1);
    const height = this.canvas.height / (window.devicePixelRatio || 1);
    const colors = this.themeManager.getColors();

    this.ctx.clearRect(0, 0, width, height);

    // 1. Background linear gradient
    this.backgroundEngine.draw(
      this.ctx,
      width,
      height,
      colors.backgroundStart,
      colors.backgroundEnd
    );

    // 2. Background particles
    this.particleEngine.draw(this.ctx);

    // 3. Dynamic character rendering & Speech bubble
    // Burn-in prevention: subtle sinusoidal pixel drift (+/- 12px over 120s) for 24/7 kiosk LCD display safety
    const burnInTime = performance.now() / 1000;
    const burnInOffsetX = Math.sin(burnInTime * 0.05) * 12;
    const burnInOffsetY = Math.cos(burnInTime * 0.07) * 8;

    this.ctx.save();
    this.ctx.translate(burnInOffsetX, burnInOffsetY);
    this.renderer.draw(this.ctx, width, height, this.characterEngine.state, colors);
    this.speechEngine.draw(this.ctx, width / 2, height / 2 + 35);
    this.ctx.restore();

    // 5. Interactive Dev Mode Diagnostic Panel Overlay
    const cpuStr = `${this.lastFrameDurationMs.toFixed(2)}ms`;
    const metrics: DevMetrics = {
      fps: this.currentFps,
      emotion: this.characterEngine.state.currentExpression,
      theme: this.themeManager.getTheme(),
      socketStatus: this.socketClient.getStatus(),
      currentIdleAnimation: this.characterEngine.getIdleAnimationName(),
      cpuLoadString: cpuStr,
      wsMessageCount: this.socketClient.getMessageCount(),
    };

    this.developerMode.draw(
      this.ctx,
      width,
      height,
      metrics,
      this.characterEngine.state,
      colors
    );
  }

  // --- Dynamic API Helpers ---

  public setExpression(expression: Expression) {
    if (this.characterEngine.state.currentExpression !== expression) {
      this.developerMode.addLog(`EMOTION: -> ${expression.toUpperCase()}`);
      ExpressionEngine.applyExpression(expression, this.characterEngine.state);
    }
  }

  public setTheme(theme: ThemeName) {
    if (this.themeManager.getTheme() !== theme) {
      this.themeManager.setTheme(theme);
      this.developerMode.addLog(`THEME: -> ${theme.toUpperCase()}`);
      
      // Flash glowing explosion particles during theme change to look premium!
      const colors = this.themeManager.getColors().particles;
      const width = this.canvas.width / (window.devicePixelRatio || 1);
      const height = this.canvas.height / (window.devicePixelRatio || 1);
      this.particleEngine.emit(width / 2, height / 2, 45, colors);
    }
  }

  public setTimeOfDay(time: TimeOfDay) {
    this.backgroundEngine.setTimeOfDay(time);
    this.developerMode.addLog(`TIME TRANSITION: -> ${time.toUpperCase()}`);
  }

  public setWeather(weather: ParticleType) {
    this.particleEngine.setParticleType(weather);
    this.developerMode.addLog(`WEATHER TRANSITION: -> ${weather.toUpperCase()}`);
  }

  public speak(text: string) {
    this.speechEngine.speak(text);
    this.developerMode.addLog(`SPEAK: "${text}"`);
  }

  /**
   * Action trigger: Head Shake (No) physical impulse
   */
  private triggerHeadShake() {
    this.developerMode.addLog('ANIMATION: Shake');
    this.characterEngine.state.headPhysics.rotation.velocity = 15; // physical kick
    // Wiggle ears
    this.characterEngine.triggerEarTwitch('both');
  }

  /**
   * Action trigger: Head Nod (Yes) physical impulse
   */
  private triggerHeadNod() {
    this.developerMode.addLog('ANIMATION: Nod');
    this.characterEngine.state.headPhysics.translationY.velocity = 450; // physical downward impulse
    this.characterEngine.triggerDirectBlink();
  }

  /**
   * Clean termination of rendering thread and listeners
   */
  public destroy() {
    if (this.animFrameId) {
      cancelAnimationFrame(this.animFrameId);
    }
    if (this.resizeObserver) {
      this.resizeObserver.disconnect();
    }
    this.cleanupInteractivity();
    this.socketClient.disconnect();
  }
}
