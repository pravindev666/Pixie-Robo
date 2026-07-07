/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { Expression, CharacterState } from './types';

export interface ExpressionConfig {
  blinkLeft: number;
  blinkRight: number;
  pupilDilation: number;
  squintLeft: number;
  squintRight: number;
  eyebrowLeftHeight: number;
  eyebrowRightHeight: number;
  eyebrowLeftAngle: number;
  eyebrowRightAngle: number;
  earLeftAngle: number; // in radians offset
  earRightAngle: number;
  mouthOpen: number;
  mouthSmile: number; // -1 to +1
  mouthWidth: number; // scale multiplier
  headRotation: number; // in radians
  headTilt: number; // in radians
  headTranslation: { x: number; y: number };
  breathingSpeed: number; // multiplier
  breathingAmplitude: number;
}

export const EXPRESSION_CONFIGS: Record<Expression, ExpressionConfig> = {
  neutral: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.5, squintLeft: 0, squintRight: 0,
    eyebrowLeftHeight: 0, eyebrowRightHeight: 0, eyebrowLeftAngle: 0, eyebrowRightAngle: 0,
    earLeftAngle: 0, earRightAngle: 0,
    mouthOpen: 0, mouthSmile: 0.1, mouthWidth: 1.0,
    headRotation: 0, headTilt: 0, headTranslation: { x: 0, y: 0 },
    breathingSpeed: 1.0, breathingAmplitude: 1.0,
  },
  happy: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.65, squintLeft: 0.2, squintRight: 0.2,
    eyebrowLeftHeight: 12, eyebrowRightHeight: 12, eyebrowLeftAngle: -0.1, eyebrowRightAngle: 0.1,
    earLeftAngle: -0.15, earRightAngle: 0.15, // ears outward, happy/perky
    mouthOpen: 0.15, mouthSmile: 0.9, mouthWidth: 1.25,
    headRotation: 0, headTilt: 0.05, headTranslation: { x: 0, y: -5 },
    breathingSpeed: 1.4, breathingAmplitude: 1.3,
  },
  curious: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.8, squintLeft: 0, squintRight: 0,
    eyebrowLeftHeight: 15, eyebrowRightHeight: -4, eyebrowLeftAngle: -0.15, eyebrowRightAngle: 0.15, // asymmetric brows!
    earLeftAngle: -0.1, earRightAngle: -0.2, // ears tilt forward/alert
    mouthOpen: 0.0, mouthSmile: 0.2, mouthWidth: 0.95,
    headRotation: 0.05, headTilt: -0.15, headTranslation: { x: 10, y: -5 }, // cute head tilt
    breathingSpeed: 1.1, breathingAmplitude: 0.9,
  },
  thinking: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.4, squintLeft: 0.3, squintRight: 0.3,
    eyebrowLeftHeight: -5, eyebrowRightHeight: 8, eyebrowLeftAngle: 0.2, eyebrowRightAngle: -0.1,
    earLeftAngle: 0.1, earRightAngle: -0.15,
    mouthOpen: 0, mouthSmile: -0.2, mouthWidth: 0.8,
    headRotation: -0.1, headTilt: 0.08, headTranslation: { x: -8, y: 10 },
    breathingSpeed: 0.7, breathingAmplitude: 0.8,
  },
  listening: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.6, squintLeft: 0.0, squintRight: 0.0,
    eyebrowLeftHeight: 8, eyebrowRightHeight: 8, eyebrowLeftAngle: -0.05, eyebrowRightAngle: 0.05,
    earLeftAngle: -0.25, earRightAngle: -0.25, // ears alert, pointing forward
    mouthOpen: 0, mouthSmile: 0.2, mouthWidth: 1.0,
    headRotation: 0.0, headTilt: 0.12, headTranslation: { x: 0, y: -8 }, // forward tilt
    breathingSpeed: 0.5, breathingAmplitude: 0.6, // breathing slows down
  },
  confused: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.7, squintLeft: 0.1, squintRight: 0.25,
    eyebrowLeftHeight: 14, eyebrowRightHeight: -10, eyebrowLeftAngle: -0.2, eyebrowRightAngle: 0.25,
    earLeftAngle: -0.2, earRightAngle: 0.15, // one ear alert, one down
    mouthOpen: 0.08, mouthSmile: -0.4, mouthWidth: 0.9,
    headRotation: 0.12, headTilt: -0.22, headTranslation: { x: 15, y: -2 },
    breathingSpeed: 1.2, breathingAmplitude: 1.0,
  },
  excited: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.9, squintLeft: 0, squintRight: 0,
    eyebrowLeftHeight: 18, eyebrowRightHeight: 18, eyebrowLeftAngle: -0.1, eyebrowRightAngle: 0.1,
    earLeftAngle: -0.3, earRightAngle: 0.3, // very wide-alert
    mouthOpen: 0.4, mouthSmile: 1.0, mouthWidth: 1.4,
    headRotation: 0, headTilt: 0.0, headTranslation: { x: 0, y: -25 }, // high energy push up
    breathingSpeed: 2.2, breathingAmplitude: 1.8, // heavy panting speed
  },
  focused: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.35, squintLeft: 0.4, squintRight: 0.4,
    eyebrowLeftHeight: -12, eyebrowRightHeight: -12, eyebrowLeftAngle: 0.25, eyebrowRightAngle: -0.25, // focused/intense brows
    earLeftAngle: -0.1, earRightAngle: -0.1,
    mouthOpen: 0, mouthSmile: -0.1, mouthWidth: 0.85,
    headRotation: 0, headTilt: 0, headTranslation: { x: 0, y: 15 }, // head lowered
    breathingSpeed: 0.9, breathingAmplitude: 0.9,
  },
  relaxed: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.45, squintLeft: 0.15, squintRight: 0.15,
    eyebrowLeftHeight: 2, eyebrowRightHeight: 2, eyebrowLeftAngle: -0.05, eyebrowRightAngle: 0.05,
    earLeftAngle: 0.1, earRightAngle: 0.1, // ears floppy relaxed
    mouthOpen: 0, mouthSmile: 0.3, mouthWidth: 1.05,
    headRotation: 0, headTilt: 0.05, headTranslation: { x: 0, y: 5 },
    breathingSpeed: 0.75, breathingAmplitude: 0.85,
  },
  sleepy: {
    blinkLeft: 0.7, blinkRight: 0.7, pupilDilation: 0.3, squintLeft: 0.1, squintRight: 0.1,
    eyebrowLeftHeight: -4, eyebrowRightHeight: -4, eyebrowLeftAngle: -0.05, eyebrowRightAngle: 0.05,
    earLeftAngle: 0.25, earRightAngle: 0.25, // ears drooped
    mouthOpen: 0, mouthSmile: 0.0, mouthWidth: 0.95,
    headRotation: 0, headTilt: 0.1, headTranslation: { x: 0, y: 25 }, // head heavy
    breathingSpeed: 0.45, breathingAmplitude: 0.7,
  },
  yawning: {
    blinkLeft: 0.8, blinkRight: 0.8, pupilDilation: 0.5, squintLeft: 0.3, squintRight: 0.3,
    eyebrowLeftHeight: 10, eyebrowRightHeight: 10, eyebrowLeftAngle: -0.1, eyebrowRightAngle: 0.1,
    earLeftAngle: 0.35, earRightAngle: 0.35, // ears completely pinned sideways
    mouthOpen: 0.9, mouthSmile: 0.1, mouthWidth: 1.1, // giant yawn mouth open
    headRotation: 0, headTilt: -0.08, headTranslation: { x: 0, y: -15 },
    breathingSpeed: 1.6, breathingAmplitude: 1.6,
  },
  playful: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.85, squintLeft: 0.1, squintRight: 0.1,
    eyebrowLeftHeight: 12, eyebrowRightHeight: 12, eyebrowLeftAngle: -0.2, eyebrowRightAngle: 0.2,
    earLeftAngle: -0.2, earRightAngle: 0.25, // dynamic play ears
    mouthOpen: 0.25, mouthSmile: 0.8, mouthWidth: 1.2,
    headRotation: 0.15, headTilt: 0.22, headTranslation: { x: -12, y: -10 },
    breathingSpeed: 1.8, breathingAmplitude: 1.5,
  },
  proud: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.5, squintLeft: 0.25, squintRight: 0.25,
    eyebrowLeftHeight: 6, eyebrowRightHeight: 6, eyebrowLeftAngle: -0.15, eyebrowRightAngle: 0.15,
    earLeftAngle: -0.2, earRightAngle: -0.2, // high alert ears
    mouthOpen: 0, mouthSmile: 0.5, mouthWidth: 1.15,
    headRotation: 0, headTilt: -0.05, headTranslation: { x: 0, y: -30 }, // chin held high
    breathingSpeed: 1.0, breathingAmplitude: 1.3,
  },
  shy: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.6, squintLeft: 0.2, squintRight: 0.2,
    eyebrowLeftHeight: -5, eyebrowRightHeight: -5, eyebrowLeftAngle: -0.1, eyebrowRightAngle: 0.1,
    earLeftAngle: 0.15, earRightAngle: 0.15,
    mouthOpen: 0, mouthSmile: 0.15, mouthWidth: 0.85,
    headRotation: -0.22, headTilt: 0.15, headTranslation: { x: -20, y: 15 }, // looking down and away
    breathingSpeed: 1.1, breathingAmplitude: 0.8,
  },
  concerned: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.55, squintLeft: 0, squintRight: 0,
    eyebrowLeftHeight: 6, eyebrowRightHeight: 6, eyebrowLeftAngle: 0.3, eyebrowRightAngle: -0.3, // worried brow lift inner
    earLeftAngle: 0.1, earRightAngle: 0.1,
    mouthOpen: 0.05, mouthSmile: -0.5, mouthWidth: 0.9,
    headRotation: 0, headTilt: 0.1, headTranslation: { x: 0, y: 5 },
    breathingSpeed: 1.2, breathingAmplitude: 1.1,
  },
  sad: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.45, squintLeft: 0.1, squintRight: 0.1,
    eyebrowLeftHeight: 4, eyebrowRightHeight: 4, eyebrowLeftAngle: 0.4, eyebrowRightAngle: -0.4, // sad droop inner eyebrows
    earLeftAngle: 0.35, earRightAngle: 0.35, // ears drooping heavily
    mouthOpen: 0, mouthSmile: -0.8, mouthWidth: 0.8, // frown
    headRotation: 0, headTilt: 0.05, headTranslation: { x: 0, y: 35 }, // head droops down
    breathingSpeed: 0.6, breathingAmplitude: 0.5, // slow shallow breaths
  },
  disappointed: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.4, squintLeft: 0.2, squintRight: 0.2,
    eyebrowLeftHeight: -6, eyebrowRightHeight: -6, eyebrowLeftAngle: 0.15, eyebrowRightAngle: -0.15,
    earLeftAngle: 0.3, earRightAngle: 0.3,
    mouthOpen: 0, mouthSmile: -0.6, mouthWidth: 0.85,
    headRotation: -0.05, headTilt: 0.05, headTranslation: { x: -5, y: 20 },
    breathingSpeed: 0.7, breathingAmplitude: 0.6,
  },
  surprised: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.95, squintLeft: -0.1, squintRight: -0.1, // wide eyes
    eyebrowLeftHeight: 25, eyebrowRightHeight: 25, eyebrowLeftAngle: -0.2, eyebrowRightAngle: 0.2, // extreme raise
    earLeftAngle: -0.35, earRightAngle: -0.35, // super high alert
    mouthOpen: 0.45, mouthSmile: 0.0, mouthWidth: 0.8, // "O" shape mouth
    headRotation: 0, headTilt: -0.05, headTranslation: { x: 0, y: -20 }, // pull back head
    breathingSpeed: 2.0, breathingAmplitude: 1.5,
  },
  celebrating: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.85, squintLeft: 0.3, squintRight: 0.3,
    eyebrowLeftHeight: 15, eyebrowRightHeight: 15, eyebrowLeftAngle: -0.15, eyebrowRightAngle: 0.15,
    earLeftAngle: -0.2, earRightAngle: 0.2,
    mouthOpen: 0.3, mouthSmile: 1.0, mouthWidth: 1.35,
    headRotation: 0, headTilt: 0.1, headTranslation: { x: 0, y: -15 },
    breathingSpeed: 1.8, breathingAmplitude: 1.6,
  },
  determined: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.45, squintLeft: 0.35, squintRight: 0.35,
    eyebrowLeftHeight: -10, eyebrowRightHeight: -10, eyebrowLeftAngle: 0.35, eyebrowRightAngle: -0.35, // stern
    earLeftAngle: -0.1, earRightAngle: -0.1,
    mouthOpen: 0, mouthSmile: -0.2, mouthWidth: 0.9,
    headRotation: 0, headTilt: 0, headTranslation: { x: 0, y: -5 },
    breathingSpeed: 1.3, breathingAmplitude: 1.2,
  },
  angry: {
    blinkLeft: 0, blinkRight: 0, pupilDilation: 0.3, squintLeft: 0.4, squintRight: 0.4,
    eyebrowLeftHeight: -14, eyebrowRightHeight: -14, eyebrowLeftAngle: 0.5, eyebrowRightAngle: -0.5, // fierce furrow
    earLeftAngle: 0.4, earRightAngle: 0.4, // ears pinned back flat (aggression)
    mouthOpen: 0.12, mouthSmile: -0.9, mouthWidth: 1.0, // warning bared mouth
    headRotation: 0, headTilt: 0, headTranslation: { x: 0, y: 10 },
    breathingSpeed: 1.7, breathingAmplitude: 1.4,
  },
};

export class ExpressionEngine {
  public static applyExpression(expression: Expression, state: CharacterState) {
    state.currentExpression = expression;
    const config = EXPRESSION_CONFIGS[expression] || EXPRESSION_CONFIGS.neutral;

    // Apply exact values to physical spring target parameter endpoints
    // This allows the spring physics solver to automatically interpolate them smoothly!
    state.headPhysics.rotation.target = config.headRotation;
    state.headPhysics.translationX.target = config.headTranslation.x;
    state.headPhysics.translationY.target = config.headTranslation.y;

    state.earsPhysics.left.target = config.earLeftAngle;
    state.earsPhysics.right.target = config.earRightAngle;

    // Note: Eyelids, squinting, pupils, and eyebrows are updated via direct targets in character engine
  }
}
