/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

export type Expression =
  | 'neutral'
  | 'happy'
  | 'curious'
  | 'thinking'
  | 'listening'
  | 'confused'
  | 'excited'
  | 'focused'
  | 'relaxed'
  | 'sleepy'
  | 'yawning'
  | 'playful'
  | 'proud'
  | 'shy'
  | 'concerned'
  | 'sad'
  | 'disappointed'
  | 'surprised'
  | 'celebrating'
  | 'determined'
  | 'angry';

export type ThemeName =
  | 'classic'
  | 'white'
  | 'black'
  | 'silver'
  | 'forest'
  | 'cyber'
  | 'galaxy'
  | 'shadow'
  | 'fire';

export type TimeOfDay = 'morning' | 'afternoon' | 'evening' | 'night';

export type ParticleType =
  | 'stars'
  | 'glow'
  | 'fireflies'
  | 'dust'
  | 'magic'
  | 'rain'
  | 'snow'
  | 'leaves';

export interface ThemeColors {
  backgroundStart: string;
  backgroundEnd: string;
  accent: string;
  accentGlow: string;
  furPrimary: string;
  furSecondary: string;
  furAccents: string;
  eyesIris: string;
  eyesSclera: string;
  eyesPupil: string;
  mouthInner: string;
  earsInner: string;
  particles: string[];
}

export interface CharacterFeature {
  draw(ctx: CanvasRenderingContext2D, state: CharacterState, theme: ThemeColors): void;
  update(deltaTime: number, state: CharacterState): void;
}

export interface CharacterState {
  // Target coordinates for look-at behaviors
  lookTarget: { x: number; y: number }; // -1 to +1 range
  lookCurrent: { x: number; y: number };

  // Head parameters
  headRotation: number; // in radians
  headTranslation: { x: number; y: number };
  headScale: { x: number; y: number };
  headTilt: number; // lateral roll

  // Eyes parameters
  blinkLeft: number; // 0 = open, 1 = fully closed
  blinkRight: number;
  pupilDilation: number; // 0 = constricted, 1 = wide
  squintLeft: number; // 0 = open, 1 = squinting
  squintRight: number;
  eyebrowLeftHeight: number; // offset
  eyebrowRightHeight: number;
  eyebrowLeftAngle: number;
  eyebrowRightAngle: number;

  // Ears parameters
  earLeftAngle: number; // ears pinned back or up
  earRightAngle: number;
  earLeftTwitch: number; // transient movement
  earRightTwitch: number;

  // Mouth parameters
  mouthOpen: number; // 0 = closed, 1 = wide open
  mouthSmile: number; // -1 = frown, 0 = straight, 1 = smile
  mouthWidth: number; // scale

  // Breathing parameter
  breathingCycle: number; // 0..2*PI loop
  breathingAmplitude: number; // current chest lift

  // Current expressions and blending
  currentExpression: Expression;
  expressionWeights: Record<Expression, number>;

  // Inertial physics values (spring-damper)
  earsPhysics: {
    left: Spring;
    right: Spring;
  };
  headPhysics: {
    rotation: Spring;
    translationX: Spring;
    translationY: Spring;
  };
}

export interface Spring {
  current: number;
  target: number;
  velocity: number;
  stiffness: number;
  damping: number;
}

export interface Particle {
  id: number;
  x: number;
  y: number;
  vx: number;
  vy: number;
  size: number;
  color: string;
  alpha: number;
  life: number;
  maxLife: number;
  angle?: number;
  angularVelocity?: number;
  type: ParticleType;
}

export interface DevMetrics {
  fps: number;
  emotion: Expression;
  theme: ThemeName;
  socketStatus: 'connected' | 'disconnected' | 'connecting';
  currentIdleAnimation: string;
  cpuLoadString: string;
  wsMessageCount: number;
}
