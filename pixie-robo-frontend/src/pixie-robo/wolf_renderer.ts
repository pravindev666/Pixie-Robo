/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { CharacterState, ThemeColors } from './types';

export class WolfRenderer {
  constructor() {}

  public draw(
    ctx: CanvasRenderingContext2D,
    width: number,
    height: number,
    state: CharacterState,
    theme: ThemeColors
  ) {
    // 1. Establish central anchor for character drawing
    const centerX = width / 2;
    const centerY = height / 2 + 10; // Clean, centered placement to avoid ear cut-off

    ctx.save();

    // 2. Global Head Coordinate Space (Breathing, Rotation, Tilt, Translation)
    ctx.translate(centerX, centerY);
    
    // Apply organic breathing lift and translations
    const breathingOffset = -state.breathingAmplitude * 0.7; // soft, subtle rising breathing lift
    ctx.translate(state.headTranslation.x, state.headTranslation.y + breathingOffset);
    
    // Apply head physical rotation and lateral tilt roll
    ctx.rotate(state.headRotation + state.headTilt);
    
    // Apply breathing scaling deformation
    ctx.scale(state.headScale.x, state.headScale.y);

    // --- Draw Components (Back to Front) ---
    this.drawNeckAndChest(ctx, theme, state);
    this.drawEars(ctx, state, theme);
    this.drawHeadBaseAndCheeks(ctx, state, theme);
    this.drawForeheadMarkings(ctx, theme);
    this.drawSnoutAndNose(ctx, theme);
    this.drawMouth(ctx, state, theme);
    this.drawEyes(ctx, state, theme);
    this.drawEyebrows(ctx, state, theme);

    ctx.restore();
  }

  /**
   * Draw the chest and neck base with a premium futuristic glowing spirit core
   */
  private drawNeckAndChest(ctx: CanvasRenderingContext2D, theme: ThemeColors, state: CharacterState) {
    ctx.save();
    
    // Soft shadow under the neck/chest for depth
    ctx.shadowColor = 'rgba(0, 0, 0, 0.3)';
    ctx.shadowBlur = 20;
    ctx.shadowOffsetX = 0;
    ctx.shadowOffsetY = 10;

    // Sleek minimalist trapezoidal neck
    ctx.fillStyle = theme.furSecondary;
    ctx.beginPath();
    ctx.moveTo(-65, 80);
    ctx.bezierCurveTo(-75, 140, -100, 220, -130, 320);
    ctx.lineTo(130, 320);
    ctx.bezierCurveTo(100, 220, 75, 140, 65, 80);
    ctx.closePath();
    ctx.fill();

    ctx.shadowBlur = 0; // reset shadow for inner layers

    // Inner neck plating (slate/accent body)
    ctx.fillStyle = theme.furPrimary;
    ctx.beginPath();
    ctx.moveTo(-55, 82);
    ctx.bezierCurveTo(-65, 140, -85, 220, -110, 320);
    ctx.lineTo(110, 320);
    ctx.bezierCurveTo(85, 220, 65, 140, 55, 82);
    ctx.closePath();
    ctx.fill();

    // Futuristic Glowing Spirit Core (Apple-like clean geometric design)
    const pulse = 1.0 + Math.sin(state.breathingCycle) * 0.12;
    ctx.save();
    ctx.translate(0, 190);
    ctx.scale(pulse, pulse);

    // Glow backing
    ctx.shadowColor = theme.accent;
    ctx.shadowBlur = 18;
    ctx.fillStyle = theme.accent;
    ctx.beginPath();
    ctx.arc(0, 0, 16, 0, Math.PI * 2);
    ctx.fill();

    // Inner bright diamond core
    ctx.shadowBlur = 0;
    ctx.fillStyle = theme.furAccents;
    ctx.beginPath();
    ctx.moveTo(0, -9);
    ctx.lineTo(9, 0);
    ctx.lineTo(0, 9);
    ctx.lineTo(-9, 0);
    ctx.closePath();
    ctx.fill();

    ctx.restore();
    ctx.restore();
  }

  /**
   * Draw the large, stylized geometric ears with spring-driven physical tracking
   */
  private drawEars(ctx: CanvasRenderingContext2D, state: CharacterState, theme: ThemeColors) {
    const earY = -65;
    const earX = 65;

    // --- LEFT EAR ---
    ctx.save();
    ctx.translate(-earX, earY);
    ctx.rotate(state.earLeftAngle + state.earLeftTwitch);

    // Outer ear (Sleek dark frame)
    ctx.fillStyle = theme.furSecondary;
    ctx.beginPath();
    ctx.moveTo(-32, 10);
    ctx.bezierCurveTo(-48, -45, -42, -110, -12, -145);
    ctx.bezierCurveTo(12, -110, 22, -45, 18, 10);
    ctx.closePath();
    ctx.fill();

    // Inner ear (Cozy accent/pink)
    ctx.fillStyle = theme.earsInner;
    ctx.beginPath();
    ctx.moveTo(-22, 5);
    ctx.bezierCurveTo(-34, -40, -30, -95, -10, -128);
    ctx.bezierCurveTo(10, -95, 16, -40, 12, 5);
    ctx.closePath();
    ctx.fill();

    ctx.restore();

    // --- RIGHT EAR ---
    ctx.save();
    ctx.translate(earX, earY);
    ctx.rotate(state.earRightAngle + state.earRightTwitch);

    // Outer ear (Sleek dark frame)
    ctx.fillStyle = theme.furSecondary;
    ctx.beginPath();
    ctx.moveTo(32, 10);
    ctx.bezierCurveTo(48, -45, 42, -110, 12, -145);
    ctx.bezierCurveTo(-12, -110, -22, -45, -18, 10);
    ctx.closePath();
    ctx.fill();

    // Inner ear (Cozy accent/pink)
    ctx.fillStyle = theme.earsInner;
    ctx.beginPath();
    ctx.moveTo(22, 5);
    ctx.bezierCurveTo(34, -40, 30, -95, 10, -128);
    ctx.bezierCurveTo(-10, -95, -16, -40, -12, 5);
    ctx.closePath();
    ctx.fill();

    ctx.restore();
  }

  /**
   * Draw the perfectly smooth head base and beautiful animated blush cheek pads
   */
  private drawHeadBaseAndCheeks(ctx: CanvasRenderingContext2D, state: CharacterState, theme: ThemeColors) {
    ctx.save();

    // Head shadow
    ctx.shadowColor = 'rgba(0,0,0,0.2)';
    ctx.shadowBlur = 25;
    ctx.shadowOffsetX = 0;
    ctx.shadowOffsetY = 8;

    // Outer Head frame for sticker-like premium contour
    ctx.fillStyle = theme.furSecondary;
    ctx.beginPath();
    ctx.arc(0, 15, 114, 0, Math.PI * 2);
    ctx.arc(-82, 45, 42, 0, Math.PI * 2);
    ctx.arc(82, 45, 42, 0, Math.PI * 2);
    ctx.closePath();
    ctx.fill();

    ctx.shadowBlur = 0; // reset shadow

    // Main head body (beautiful clean vector shape)
    ctx.fillStyle = theme.furPrimary;
    ctx.beginPath();
    ctx.arc(0, 15, 110, 0, Math.PI * 2);
    ctx.arc(-82, 45, 38, 0, Math.PI * 2);
    ctx.arc(82, 45, 38, 0, Math.PI * 2);
    ctx.closePath();
    ctx.fill();

    // Procedural glowing blush cheek pads (opacity adjusts dynamically with happy/excited state weights!)
    const happyWeight = state.expressionWeights['happy'] || 0;
    const excitedWeight = state.expressionWeights['excited'] || 0;
    const playfulWeight = state.expressionWeights['playful'] || 0;
    const expressionBlush = Math.max(happyWeight, excitedWeight, playfulWeight);
    
    ctx.save();
    ctx.globalAlpha = 0.5 + expressionBlush * 0.45; // glows brighter when happy
    ctx.fillStyle = theme.earsInner; // soft pink or neon accent
    ctx.beginPath();
    ctx.arc(-72, 48, 20, 0, Math.PI * 2);
    ctx.arc(72, 48, 20, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    ctx.restore();
  }

  /**
   * Minimalist forehead spirit diamond (Pixie's glowing forehead brand)
   */
  private drawForeheadMarkings(ctx: CanvasRenderingContext2D, theme: ThemeColors) {
    ctx.save();
    ctx.translate(0, -58);

    // Glowing Diamond brand symbol
    ctx.shadowColor = theme.accent;
    ctx.shadowBlur = 8;
    ctx.fillStyle = theme.accent;
    ctx.beginPath();
    ctx.moveTo(0, -18);
    ctx.lineTo(10, 0);
    ctx.lineTo(0, 18);
    ctx.lineTo(-10, 0);
    ctx.closePath();
    ctx.fill();

    ctx.restore();
  }

  /**
   * Cute, minimalist muzzle and shiny button nose
   */
  private drawSnoutAndNose(ctx: CanvasRenderingContext2D, theme: ThemeColors) {
    ctx.save();

    // Sleek white/accented muzzle area
    ctx.fillStyle = theme.furAccents;
    ctx.beginPath();
    ctx.ellipse(0, 72, 36, 22, 0, 0, Math.PI * 2);
    ctx.fill();

    // Cute tiny button nose
    ctx.fillStyle = theme.furSecondary;
    ctx.beginPath();
    ctx.ellipse(0, 60, 10, 6, 0, 0, Math.PI * 2);
    ctx.fill();

    // Specluar white shiny dot
    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.arc(-3, 58, 2.2, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  /**
   * Draw the clean, elegant minimal mouth line and tongue/fangs during speech
   */
  private drawMouth(ctx: CanvasRenderingContext2D, state: CharacterState, theme: ThemeColors) {
    ctx.save();

    const mouthY = 78;
    const mouthWidth = 16 * state.mouthWidth;

    if (state.mouthOpen > 0.05) {
      // Dynamic open mouth
      const openHeight = state.mouthOpen * 24;
      
      // Mouth interior
      ctx.fillStyle = theme.mouthInner;
      ctx.beginPath();
      ctx.ellipse(0, mouthY + openHeight / 2, mouthWidth, openHeight / 2, 0, 0, Math.PI * 2);
      ctx.fill();

      // Adorable single minimalist fang!
      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.moveTo(-4, mouthY);
      ctx.lineTo(0, mouthY + 5);
      ctx.lineTo(4, mouthY);
      ctx.closePath();
      ctx.fill();

      // Mouth outline
      ctx.strokeStyle = theme.furSecondary;
      ctx.lineWidth = 3.5;
      ctx.beginPath();
      ctx.ellipse(0, mouthY + openHeight / 2, mouthWidth, openHeight / 2, 0, 0, Math.PI * 2);
      ctx.stroke();
    } else {
      // Minimalist double-curve cat smile (W-mouth)
      ctx.strokeStyle = theme.furSecondary;
      ctx.lineWidth = 3.5;
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';

      ctx.beginPath();
      // Left curve
      ctx.arc(-5.5, mouthY - 1, 5.5, 0, Math.PI, false);
      ctx.stroke();

      ctx.beginPath();
      // Right curve
      ctx.arc(5.5, mouthY - 1, 5.5, 0, Math.PI, false);
      ctx.stroke();
    }

    ctx.restore();
  }

  /**
   * Draw the oversized, gorgeous, deeply expressive eyes (the primary communication channel)
   */
  private drawEyes(ctx: CanvasRenderingContext2D, state: CharacterState, theme: ThemeColors) {
    const eyeSpacing = 48; // cute close-together wide visual proportions
    const eyeY = 12;
    const eyeRadius = 31;

    // --- LEFT EYE ---
    this.renderSingleEye(
      ctx,
      -eyeSpacing,
      eyeY,
      eyeRadius,
      state.blinkLeft,
      state.squintLeft,
      state.lookCurrent.x,
      state.lookCurrent.y,
      state.pupilDilation,
      theme
    );

    // --- RIGHT EYE ---
    this.renderSingleEye(
      ctx,
      eyeSpacing,
      eyeY,
      eyeRadius,
      state.blinkRight,
      state.squintRight,
      state.lookCurrent.x,
      state.lookCurrent.y,
      state.pupilDilation,
      theme
    );
  }

  /**
   * Renders a highly responsive, glass-lens modular eye
   */
  private renderSingleEye(
    ctx: CanvasRenderingContext2D,
    x: number,
    y: number,
    r: number,
    blink: number,
    squint: number,
    lookX: number,
    lookY: number,
    dilation: number,
    theme: ThemeColors
  ) {
    ctx.save();
    ctx.translate(x, y);

    // 1. Premium eye outer eyeliner outline
    ctx.fillStyle = theme.furSecondary;
    ctx.beginPath();
    ctx.arc(0, 0, r + 4, 0, Math.PI * 2);
    ctx.fill();

    // 2. Eyeball clipping boundary
    ctx.save();
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, Math.PI * 2);
    ctx.clip();

    // Sclera (eyeball backing)
    ctx.fillStyle = theme.eyesSclera;
    ctx.fillRect(-r * 1.5, -r * 1.5, r * 3, r * 3);

    // 3. Iris floating in look direction
    const maxOffset = r * 0.28;
    const irisOffsetX = lookX * maxOffset;
    const irisOffsetY = lookY * maxOffset;

    ctx.save();
    ctx.translate(irisOffsetX, irisOffsetY);

    // Base Iris
    ctx.fillStyle = theme.eyesIris;
    ctx.beginPath();
    ctx.arc(0, 0, r * 0.72, 0, Math.PI * 2);
    ctx.fill();

    // Glowing Radial gradient for high-end digital iris lens look
    const radialIris = ctx.createRadialGradient(0, 0, 1, 0, 0, r * 0.7);
    radialIris.addColorStop(0, '#ffffff'); // pure inner glare
    radialIris.addColorStop(0.35, theme.eyesIris);
    radialIris.addColorStop(1, 'rgba(0,0,0,0.3)'); // outer shadow ring
    ctx.fillStyle = radialIris;
    ctx.beginPath();
    ctx.arc(0, 0, r * 0.72, 0, Math.PI * 2);
    ctx.fill();

    // Dilation-responsive Pupil
    const pupilRadius = (r * 0.36) * (0.6 + dilation * 0.6);
    ctx.fillStyle = theme.eyesPupil;
    ctx.beginPath();
    ctx.arc(0, 0, pupilRadius, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore(); // Exit iris coordinate frame

    // Stationary specularity highlights for glassy finish
    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.arc(-r * 0.24, -r * 0.24, r * 0.18, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = 'rgba(255, 255, 255, 0.4)';
    ctx.beginPath();
    ctx.arc(r * 0.24, r * 0.24, r * 0.1, 0, Math.PI * 2);
    ctx.fill();

    // 4. Blinking lids
    if (blink > 0.01) {
      ctx.fillStyle = theme.furSecondary;
      const lidY = -r * 1.1 + (r * 2.2) * blink;
      ctx.fillRect(-r * 1.5, -r * 1.5, r * 3, lidY + r * 1.5);
    } else if (squint > 0.01) {
      ctx.fillStyle = theme.furSecondary;
      const squintHeight = (r * 0.35) * squint;
      // top lid squint
      ctx.fillRect(-r * 1.5, -r * 1.5, r * 3, squintHeight);
      // bottom lid squint
      ctx.fillRect(-r * 1.5, r * 1.5 - squintHeight, r * 3, squintHeight);
    }

    ctx.restore(); // Exit eyeball clipping
    ctx.restore(); // Exit translation
  }

  /**
   * Draw the exaggerated, floating eyebrows that anchor expressions
   */
  private drawEyebrows(ctx: CanvasRenderingContext2D, state: CharacterState, theme: ThemeColors) {
    const spacing = 48;
    const baseBrowY = -34;
    const browWidth = 36;
    const browHeight = 7;

    // Helper to draw a sleek rounded capsule
    const drawCapsule = (c: CanvasRenderingContext2D, w: number, h: number) => {
      c.beginPath();
      const radius = h / 2;
      c.arc(-w / 2 + radius, 0, radius, Math.PI / 2, Math.PI * 1.5);
      c.arc(w / 2 - radius, 0, radius, Math.PI * 1.5, Math.PI / 2);
      c.closePath();
      c.fill();
    };

    // --- LEFT EYEBROW ---
    ctx.save();
    ctx.translate(-spacing, baseBrowY - state.eyebrowLeftHeight);
    ctx.rotate(state.eyebrowLeftAngle);
    ctx.fillStyle = theme.furSecondary;
    drawCapsule(ctx, browWidth, browHeight);
    ctx.restore();

    // --- RIGHT EYEBROW ---
    ctx.save();
    ctx.translate(spacing, baseBrowY - state.eyebrowRightHeight);
    ctx.rotate(state.eyebrowRightAngle);
    ctx.fillStyle = theme.furSecondary;
    drawCapsule(ctx, browWidth, browHeight);
    ctx.restore();
  }
}
