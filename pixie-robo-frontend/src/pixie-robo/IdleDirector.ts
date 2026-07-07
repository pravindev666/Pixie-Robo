/**
 * IdleDirector: Generates non-repetitive, biologically inspired idle behaviors.
 * Combines organic breathing, state-tied variable blinking, gaze shifts, ear twitches, posture sways, and yawns.
 */

import { GazeController, GazeTarget } from './GazeController';

export type BiologicalState = 'relaxed' | 'focused' | 'sleepy' | 'excited' | 'curious' | 'waking' | 'sleeping';

export class IdleDirector {
  public gazeController: GazeController = new GazeController();

  // Organic state variables
  public blinkProgress: number = 0; // 0 = open, 1 = closed
  public isBlinking: boolean = false;
  public leftEyelidOffset: number = 0; // Controlled asymmetry
  public rightEyelidOffset: number = 0;
  
  public breathPhase: number = 0;
  public breathScale: number = 1;
  public breathRate: number = 12; // Breaths per minute

  public bodySwayX: number = 0;
  public bodySwayY: number = 0;
  public earTwitchLeft: number = 0;
  public earTwitchRight: number = 0;

  private currentQualitativeState: BiologicalState = 'relaxed';
  private timeInState: number = 0;

  // Timers
  private nextBlinkTime: number = 3.0;
  private blinkTimer: number = 0;
  private nextGazeTime: number = 4.0;
  private gazeTimer: number = 0;
  private nextEarTwitchTime: number = 2.5;
  private earTwitchTimer: number = 0;

  constructor() {
    this.scheduleNextBlink();
    this.scheduleNextGaze();
  }

  public setState(state: BiologicalState) {
    if (this.currentQualitativeState === state) return;
    this.currentQualitativeState = state;
    this.timeInState = 0;

    // Update state-driven breathing rate
    switch (state) {
      case 'sleeping':
      case 'sleepy':
        this.breathRate = 7;
        break;
      case 'excited':
        this.breathRate = 18;
        break;
      case 'focused':
        this.breathRate = 10;
        break;
      case 'relaxed':
      case 'curious':
      default:
        this.breathRate = 12;
        break;
    }
  }

  private scheduleNextBlink() {
    // Biological variable blinking curves tied to state
    let baseMin = 3.0;
    let baseMax = 6.0;

    switch (this.currentQualitativeState) {
      case 'focused':
        baseMin = 8.0; baseMax = 12.0;
        break;
      case 'sleepy':
        baseMin = 1.5; baseMax = 3.5;
        break;
      case 'excited':
        baseMin = 1.0; baseMax = 2.5;
        break;
      case 'sleeping':
        baseMin = 999.0; baseMax = 999.0;
        break;
    }

    // Organic distribution curve
    this.nextBlinkTime = baseMin + Math.random() * (baseMax - baseMin);
    this.blinkTimer = 0;
  }

  private scheduleNextGaze() {
    this.nextGazeTime = 3.0 + Math.random() * 5.0;
    this.gazeTimer = 0;
  }

  public update(dt: number) {
    this.timeInState += dt;

    // 1. Organic Breathing Cycle
    const breathFrequency = (this.breathRate / 60) * Math.PI * 2;
    this.breathPhase += dt * breathFrequency;
    this.breathScale = 1 + Math.sin(this.breathPhase) * 0.035;

    // 2. Posture Sway
    this.bodySwayX = Math.sin(this.breathPhase * 0.5) * 2.5;
    this.bodySwayY = Math.cos(this.breathPhase * 0.7) * 1.5;

    // 3. Sleeping / Waking State Override
    if (this.currentQualitativeState === 'sleeping') {
      this.blinkProgress = 1.0; // Closed eyes
      this.gazeController.setGaze('down');
      this.gazeController.update(dt);
      return;
    }

    // 4. Biological Blinking Logic
    this.blinkTimer += dt;
    if (this.blinkTimer >= this.nextBlinkTime && !this.isBlinking) {
      this.isBlinking = true;
      // Controlled biological asymmetry (eyelid offset)
      this.leftEyelidOffset = (Math.random() - 0.5) * 0.05;
      this.rightEyelidOffset = (Math.random() - 0.5) * 0.05;
    }

    if (this.isBlinking) {
      const blinkSpeed = this.currentQualitativeState === 'sleepy' ? 4 : 10;
      this.blinkProgress += dt * blinkSpeed;
      if (this.blinkProgress >= 1.0) {
        this.blinkProgress = 0;
        this.isBlinking = false;
        this.scheduleNextBlink();
      }
    }

    // 5. Ambient Gaze Shifts & Anticipation
    this.gazeTimer += dt;
    if (this.gazeTimer >= this.nextGazeTime) {
      const targets: GazeTarget[] = ['center', 'left', 'right', 'ambient', 'center'];
      const chosen = targets[Math.floor(Math.random() * targets.length)];
      this.gazeController.setGaze(chosen);
      this.scheduleNextGaze();
    }

    this.gazeController.update(dt);

    // 6. Asymmetric Ear Twitches
    this.earTwitchTimer += dt;
    if (this.earTwitchTimer >= this.nextEarTwitchTime) {
      this.earTwitchTimer = 0;
      this.nextEarTwitchTime = 2.0 + Math.random() * 4.0;
      if (Math.random() > 0.5) {
        this.earTwitchLeft = 0.3;
      } else {
        this.earTwitchRight = 0.3;
      }
    }

    this.earTwitchLeft *= Math.max(0, 1 - dt * 6);
    this.earTwitchRight *= Math.max(0, 1 - dt * 6);
  }
}
