/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { TimeOfDay } from './types';

interface GradientStop {
  color1: string;
  color2: string;
  accent: string;
}

const TIME_GRADIENTS: Record<TimeOfDay, GradientStop> = {
  morning: {
    color1: '#1e1b4b', // Deep indigo dawn
    color2: '#311042', // Soft magenta-plum
    accent: '#f472b6', // Sun-ray pink
  },
  afternoon: {
    color1: '#0f172a', // Deep slate
    color2: '#1e293b', // Calm slate blue
    accent: '#38bdf8', // Cool sky
  },
  evening: {
    color1: '#1c0a21', // Dark violet
    color2: '#3c162f', // Wine red sunset
    accent: '#fb7185', // Coral sunset
  },
  night: {
    color1: '#020617', // Pitch black-blue
    color2: '#0b0f19', // Darkest space
    accent: '#818cf8', // Moon starlight
  },
};

export class BackgroundEngine {
  private currentGradient: GradientStop;
  private targetGradient: GradientStop;
  private blendTime = 0;
  private duration = 2.0; // Blend transition duration in seconds
  private glowAngle = 0;

  constructor(initialTime: TimeOfDay) {
    this.currentGradient = { ...TIME_GRADIENTS[initialTime] };
    this.targetGradient = { ...TIME_GRADIENTS[initialTime] };
  }

  public setTimeOfDay(time: TimeOfDay) {
    this.targetGradient = { ...TIME_GRADIENTS[time] };
    this.blendTime = 0;
  }

  public update(deltaTimeSec: number) {
    this.glowAngle += 0.2 * deltaTimeSec;
    if (this.currentGradient.color1 !== this.targetGradient.color1) {
      this.blendTime += deltaTimeSec;
      const progress = Math.min(this.blendTime / this.duration, 1.0);
      
      this.currentGradient.color1 = this.interpolateColor(this.currentGradient.color1, this.targetGradient.color1, progress);
      this.currentGradient.color2 = this.interpolateColor(this.currentGradient.color2, this.targetGradient.color2, progress);
      this.currentGradient.accent = this.interpolateColor(this.currentGradient.accent, this.targetGradient.accent, progress);
    }
  }

  public draw(ctx: CanvasRenderingContext2D, width: number, height: number, customThemeBgStart?: string, customThemeBgEnd?: string) {
    // Determine gradient endpoints
    // If the theme specifies custom colors, we blend with them or use them directly!
    const baseColor1 = customThemeBgStart || this.currentGradient.color1;
    const baseColor2 = customThemeBgEnd || this.currentGradient.color2;

    // Create primary linear background gradient
    const bgGradient = ctx.createLinearGradient(0, 0, 0, height);
    bgGradient.addColorStop(0, baseColor1);
    bgGradient.addColorStop(1, baseColor2);
    ctx.fillStyle = bgGradient;
    ctx.fillRect(0, 0, width, height);

    // Create a slow-moving atmospheric radial glow to simulate dynamic lighting behind the companion
    const glowX = width / 2 + Math.cos(this.glowAngle) * (width * 0.1);
    const glowY = height / 2 + Math.sin(this.glowAngle * 0.7) * (height * 0.15);
    const glowRadius = Math.max(width, height) * 0.6;

    const radialGlow = ctx.createRadialGradient(
      glowX, glowY, 10,
      glowX, glowY, glowRadius
    );
    radialGlow.addColorStop(0, this.hexToRgba(this.currentGradient.accent, 0.08));
    radialGlow.addColorStop(0.5, this.hexToRgba(this.currentGradient.accent, 0.03));
    radialGlow.addColorStop(1, 'rgba(0,0,0,0)');

    ctx.fillStyle = radialGlow;
    ctx.fillRect(0, 0, width, height);
  }

  // Linear color interpolation
  private interpolateColor(color1: string, color2: string, factor: number): string {
    const c1 = this.hexToRgb(color1);
    const c2 = this.hexToRgb(color2);
    
    const r = Math.round(c1.r + factor * (c2.r - c1.r));
    const g = Math.round(c1.g + factor * (c2.g - c1.g));
    const b = Math.round(c1.b + factor * (c2.b - c1.b));
    
    return `rgb(${r}, ${g}, ${b})`;
  }

  private hexToRgb(hex: string) {
    // Strip standard prefixes if present
    const cleanHex = hex.replace('#', '').replace('rgb(', '').replace(')', '');
    
    if (cleanHex.includes(',')) {
      const parts = cleanHex.split(',').map(Number);
      return { r: parts[0], g: parts[1], b: parts[2] };
    }

    const bigint = parseInt(cleanHex, 16);
    const r = (bigint >> 16) & 255;
    const g = (bigint >> 8) & 255;
    const b = bigint & 255;
    
    return { r, g, b };
  }

  private hexToRgba(hex: string, alpha: number): string {
    const rgb = this.hexToRgb(hex);
    return `rgba(${rgb.r}, ${rgb.g}, ${rgb.b}, ${alpha})`;
  }
}
