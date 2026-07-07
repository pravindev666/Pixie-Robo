/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { CharacterState, Expression } from './types';
import { createSpring, updateSpring, lerp } from './spring';
import { EXPRESSION_CONFIGS } from './expression_engine';

export class CharacterEngine {
  public state!: CharacterState;
  
  // Timers for random/organic behaviors
  private blinkTimer = 0;
  private blinkDuration = 0;
  private isBlinking = false;
  private blinkStage = 0; // 0=closing, 1=opening

  private twitchTimerLeft = 0;
  private twitchTimerRight = 0;
  private twitchActiveLeft = 0; // timer for active twitch deformation
  private twitchActiveRight = 0;

  private lookAroundTimer = 0;
  private nextLookTarget = { x: 0, y: 0 };
  private isTrackingMouse = false;

  private currentIdleName = 'breathing';

  constructor() {
    this.resetState();
  }

  public resetState() {
    this.state = {
      lookTarget: { x: 0, y: 0 },
      lookCurrent: { x: 0, y: 0 },
      
      headRotation: 0,
      headTranslation: { x: 0, y: 0 },
      headScale: { x: 1, y: 1 },
      headTilt: 0,

      blinkLeft: 0,
      blinkRight: 0,
      pupilDilation: 0.5,
      squintLeft: 0,
      squintRight: 0,
      eyebrowLeftHeight: 0,
      eyebrowRightHeight: 0,
      eyebrowLeftAngle: 0,
      eyebrowRightAngle: 0,

      earLeftAngle: 0,
      earRightAngle: 0,
      earLeftTwitch: 0,
      earRightTwitch: 0,

      mouthOpen: 0,
      mouthSmile: 0.1,
      mouthWidth: 1.0,

      breathingCycle: 0,
      breathingAmplitude: 0,

      currentExpression: 'neutral',
      expressionWeights: {} as Record<Expression, number>,

      earsPhysics: {
        left: createSpring(0, 80, 10), // perky ears spring
        right: createSpring(0, 80, 10),
      },
      headPhysics: {
        rotation: createSpring(0, 60, 12),
        translationX: createSpring(0, 50, 14),
        translationY: createSpring(0, 50, 14),
      },
    };

    // Initialize expression weights
    const expressions: Expression[] = [
      'neutral', 'happy', 'curious', 'thinking', 'listening', 'confused', 'excited', 'focused',
      'relaxed', 'sleepy', 'yawning', 'playful', 'proud', 'shy', 'concerned', 'sad', 'disappointed',
      'surprised', 'celebrating', 'determined', 'angry'
    ];
    for (const exp of expressions) {
      this.state.expressionWeights[exp] = exp === 'neutral' ? 1.0 : 0.0;
    }

    this.blinkTimer = Math.random() * 4 + 2;
    this.twitchTimerLeft = Math.random() * 3 + 2;
    this.twitchTimerRight = Math.random() * 3 + 4;
    this.lookAroundTimer = Math.random() * 6 + 3;
  }

  public setLookTarget(x: number, y: number, trackMouse = true) {
    this.state.lookTarget.x = Math.max(-1.0, Math.min(1.0, x));
    this.state.lookTarget.y = Math.max(-1.0, Math.min(1.0, y));
    this.isTrackingMouse = trackMouse;
    if (trackMouse) {
      this.lookAroundTimer = 3.0; // delay next random look-around
    }
  }

  public getIdleAnimationName(): string {
    return this.currentIdleName;
  }

  public triggerDirectBlink() {
    this.isBlinking = true;
    this.blinkStage = 0;
    this.blinkDuration = 0.12;
    this.state.blinkLeft = 0;
    this.state.blinkRight = 0;
  }

  public triggerEarTwitch(side: 'left' | 'right' | 'both') {
    if (side === 'left' || side === 'both') {
      this.twitchActiveLeft = 0.25; // 250ms twitch
    }
    if (side === 'right' || side === 'both') {
      this.twitchActiveRight = 0.25;
    }
  }

  public update(deltaTimeSec: number, isOfflineMode = true) {
    if (isNaN(deltaTimeSec) || deltaTimeSec <= 0) return;

    const config = EXPRESSION_CONFIGS[this.state.currentExpression] || EXPRESSION_CONFIGS.neutral;

    // --- 1. Natural Breathing Loop ---
    if (isOfflineMode) {
      this.state.breathingCycle += deltaTimeSec * 2.2 * config.breathingSpeed;
      if (this.state.breathingCycle > Math.PI * 2) {
        this.state.breathingCycle -= Math.PI * 2;
      }
      
      // Smooth cosine wave breathing lift
      const baseBreath = (Math.cos(this.state.breathingCycle) + 1.0) * 0.5; // 0..1 range
      this.state.breathingAmplitude = baseBreath * 6.0 * config.breathingAmplitude; // max 6px chest lift
      
      // Breathing also subtly scales head and alters head Y slightly
      this.state.headScale.y = 1.0 + baseBreath * 0.015 * config.breathingAmplitude;
      this.state.headScale.x = 1.0 - baseBreath * 0.007 * config.breathingAmplitude;
    } else {
      // In online mode, breathing amplitude is directly written by socket.
      // We scale the head proportionally based on that amplitude.
      const relativeBreath = this.state.breathingAmplitude / 6.0;
      this.state.headScale.y = 1.0 + relativeBreath * 0.015 * config.breathingAmplitude;
      this.state.headScale.x = 1.0 - relativeBreath * 0.007 * config.breathingAmplitude;
    }

    // Set current idle name
    if (this.state.currentExpression === 'sleepy') {
      this.currentIdleName = 'deep_sleep_snore';
    } else if (config.breathingSpeed > 1.5) {
      this.currentIdleName = 'excited_panting';
    } else {
      this.currentIdleName = 'alive_breathing';
    }


    // --- 2. Micro-look Target Interpolation ---
    // Look coordinates slide smoothly to target
    const lookSpeed = this.isTrackingMouse ? 8.0 : 2.5;
    this.state.lookCurrent.x = lerp(this.state.lookCurrent.x, this.state.lookTarget.x, lookSpeed * deltaTimeSec);
    this.state.lookCurrent.y = lerp(this.state.lookCurrent.y, this.state.lookTarget.y, lookSpeed * deltaTimeSec);


    // --- 3. Random Look-Around Logic ---
    if (isOfflineMode && !this.isTrackingMouse) {
      this.lookAroundTimer -= deltaTimeSec;
      if (this.lookAroundTimer <= 0) {
        this.lookAroundTimer = Math.random() * 5 + 3; // every 3-8 seconds
        if (Math.random() < 0.65) {
          // Look at a new random point
          this.nextLookTarget.x = (Math.random() - 0.5) * 0.75;
          this.nextLookTarget.y = (Math.random() - 0.5) * 0.4;
          this.state.lookTarget = { ...this.nextLookTarget };
        } else {
          // Look straight back at the screen/user
          this.state.lookTarget = { x: 0, y: 0 };
        }
      }
    }


    // --- 4. Blink State Machine ---
    if (this.isBlinking) {
      const rate = 1.0 / this.blinkDuration;
      if (this.blinkStage === 0) {
        // Closing eyelids
        this.state.blinkLeft += rate * deltaTimeSec;
        this.state.blinkRight += rate * deltaTimeSec;
        if (this.state.blinkLeft >= 1.0) {
          this.state.blinkLeft = 1.0;
          this.state.blinkRight = 1.0;
          this.blinkStage = 1; // Start opening
          // 20% chance of a double blink: pause shortly closed
          if (Math.random() < 0.2) {
            this.blinkStage = 0.5; // Custom pause state
          }
        }
      } else if (this.blinkStage === 0.5) {
        // Closed delay
        this.isBlinking = false;
        setTimeout(() => {
          this.isBlinking = true;
          this.blinkStage = 1;
        }, 80);
      } else {
        // Opening eyelids
        this.state.blinkLeft -= rate * deltaTimeSec;
        this.state.blinkRight -= rate * deltaTimeSec;
        if (this.state.blinkLeft <= config.blinkLeft) {
          this.state.blinkLeft = config.blinkLeft;
          this.state.blinkRight = config.blinkRight;
          this.isBlinking = false;
        }
      }
    } else if (isOfflineMode) {
      // Natural eyelid target settling
      this.state.blinkLeft = lerp(this.state.blinkLeft, config.blinkLeft, 8 * deltaTimeSec);
      this.state.blinkRight = lerp(this.state.blinkRight, config.blinkRight, 8 * deltaTimeSec);
      
      this.blinkTimer -= deltaTimeSec;
      if (this.blinkTimer <= 0) {
        // Random blink trigger
        const r = Math.random();
        if (r < 0.08) {
          // Slow blink
          this.blinkDuration = 0.35;
        } else if (r < 0.16) {
          // Half blink
          this.state.blinkLeft = 0.5;
          this.state.blinkRight = 0.5;
          this.blinkDuration = 0.15;
        } else {
          // Standard quick blink
          this.blinkDuration = 0.12;
        }
        this.isBlinking = true;
        this.blinkStage = 0;
        this.blinkTimer = Math.random() * 4 + 3.5; // reschedule
      }
    } else {
      // Connected mode target settling (let sockets inject blinks directly)
      this.state.blinkLeft = lerp(this.state.blinkLeft, config.blinkLeft, 8 * deltaTimeSec);
      this.state.blinkRight = lerp(this.state.blinkRight, config.blinkRight, 8 * deltaTimeSec);
    }


    // --- 5. Micro Ear Twitch Timers ---
    if (isOfflineMode) {
      this.twitchTimerLeft -= deltaTimeSec;
      if (this.twitchTimerLeft <= 0) {
        this.twitchTimerLeft = Math.random() * 6 + 4;
        this.twitchActiveLeft = 0.24; // trigger left ear twitch
      }
      
      this.twitchTimerRight -= deltaTimeSec;
      if (this.twitchTimerRight <= 0) {
        this.twitchTimerRight = Math.random() * 6 + 5;
        this.twitchActiveRight = 0.24; // trigger right ear twitch
      }
    }

    // Process active twitch decays
    if (this.twitchActiveLeft > 0) {
      this.twitchActiveLeft -= deltaTimeSec;
      // High frequency twitch oscillation using sine wave
      this.state.earLeftTwitch = Math.sin(this.twitchActiveLeft * 70) * 0.15;
    } else {
      this.state.earLeftTwitch = 0;
    }

    if (this.twitchActiveRight > 0) {
      this.twitchActiveRight -= deltaTimeSec;
      this.state.earRightTwitch = Math.sin(this.twitchActiveRight * 75) * 0.15;
    } else {
      this.state.earRightTwitch = 0;
    }


    // --- 6. Physics Spring Solvers ---
    // Calculate head target angles based on look-around state and current expression
    // Look-around causes head to rotate, tilt, and shift slightly in the look direction
    const expressionHeadRot = config.headRotation;
    const lookHeadRot = this.state.lookCurrent.x * 0.18; // rotate slightly to track looking
    this.state.headPhysics.rotation.target = expressionHeadRot + lookHeadRot;

    const expressionHeadX = config.headTranslation.x;
    const lookHeadX = this.state.lookCurrent.x * 24; // translation tracking
    this.state.headPhysics.translationX.target = expressionHeadX + lookHeadX;

    const expressionHeadY = config.headTranslation.y;
    const lookHeadY = this.state.lookCurrent.y * 14;
    this.state.headPhysics.translationY.target = expressionHeadY + lookHeadY;

    // Apply look-at offsets to ears to flare them outward when looking in their direction
    const earFlareL = Math.max(0, -this.state.lookCurrent.x) * 0.08;
    const earFlareR = Math.max(0, this.state.lookCurrent.x) * 0.08;

    this.state.earsPhysics.left.target = config.earLeftAngle + earFlareL;
    this.state.earsPhysics.right.target = config.earRightAngle + earFlareR;

    // Update physical spring simulation values
    this.state.headRotation = updateSpring(this.state.headPhysics.rotation, deltaTimeSec);
    this.state.headTranslation.x = updateSpring(this.state.headPhysics.translationX, deltaTimeSec);
    this.state.headTranslation.y = updateSpring(this.state.headPhysics.translationY, deltaTimeSec);

    this.state.earLeftAngle = updateSpring(this.state.earsPhysics.left, deltaTimeSec);
    this.state.earRightAngle = updateSpring(this.state.earsPhysics.right, deltaTimeSec);


    // --- 7. Eye and Eyebrow Linear Parameter Blending ---
    // Smoothly interpolate parameters that are not physical springs to keep CPU overhead very low
    const lerpRate = 9.0 * deltaTimeSec;
    this.state.pupilDilation = lerp(this.state.pupilDilation, config.pupilDilation, lerpRate);
    this.state.squintLeft = lerp(this.state.squintLeft, config.squintLeft, lerpRate);
    this.state.squintRight = lerp(this.state.squintRight, config.squintRight, lerpRate);

    this.state.eyebrowLeftHeight = lerp(this.state.eyebrowLeftHeight, config.eyebrowLeftHeight, lerpRate);
    this.state.eyebrowRightHeight = lerp(this.state.eyebrowRightHeight, config.eyebrowRightHeight, lerpRate);
    this.state.eyebrowLeftAngle = lerp(this.state.eyebrowLeftAngle, config.eyebrowLeftAngle, lerpRate);
    this.state.eyebrowRightAngle = lerp(this.state.eyebrowRightAngle, config.eyebrowRightAngle, lerpRate);

    this.state.mouthSmile = lerp(this.state.mouthSmile, config.mouthSmile, lerpRate);
    this.state.mouthOpen = lerp(this.state.mouthOpen, config.mouthOpen, lerpRate);
    this.state.mouthWidth = lerp(this.state.mouthWidth, config.mouthWidth, lerpRate);

    // Apply head tilt from look-at tracking and expression
    const targetHeadTilt = config.headTilt + (this.state.lookCurrent.x * 0.06);
    this.state.headTilt = lerp(this.state.headTilt, targetHeadTilt, lerpRate);
  }
}
