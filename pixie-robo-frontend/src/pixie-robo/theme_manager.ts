/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { ThemeColors, ThemeName, TimeOfDay } from './types';

export const THEMES: Record<ThemeName, ThemeColors> = {
  classic: {
    backgroundStart: '#0f172a', // deep slate blue
    backgroundEnd: '#020617',
    accent: '#f97316', // orange
    accentGlow: 'rgba(249, 115, 22, 0.3)',
    furPrimary: '#475569', // slate grey
    furSecondary: '#1e293b', // dark slate
    furAccents: '#f1f5f9', // white/light slate
    eyesIris: '#f97316', // orange amber
    eyesSclera: '#f8fafc',
    eyesPupil: '#020617',
    mouthInner: '#f43f5e', // rose
    earsInner: '#fda4af', // light pink
    particles: ['#f97316', '#38bdf8', '#e2e8f0'],
  },
  white: {
    backgroundStart: '#0f172a',
    backgroundEnd: '#030712',
    accent: '#38bdf8', // sky blue
    accentGlow: 'rgba(56, 189, 248, 0.3)',
    furPrimary: '#f8fafc', // pure white
    furSecondary: '#e2e8f0', // soft light slate
    furAccents: '#94a3b8', // cool gray shadows
    eyesIris: '#0ea5e9', // icy blue
    eyesSclera: '#ffffff',
    eyesPupil: '#020617',
    mouthInner: '#f43f5e',
    earsInner: '#fecdd3',
    particles: ['#38bdf8', '#7dd3fc', '#ffffff'],
  },
  black: {
    backgroundStart: '#090d16',
    backgroundEnd: '#020205',
    accent: '#10b981', // emerald
    accentGlow: 'rgba(16, 185, 129, 0.3)',
    furPrimary: '#111827', // deep charcoal
    furSecondary: '#030712', // solid black
    furAccents: '#374151', // lighter charcoal highlights
    eyesIris: '#10b981', // emerald green
    eyesSclera: '#f8fafc',
    eyesPupil: '#020617',
    mouthInner: '#e11d48',
    earsInner: '#fda4af',
    particles: ['#10b981', '#34d399', '#4b5563'],
  },
  silver: {
    backgroundStart: '#1e293b',
    backgroundEnd: '#0f172a',
    accent: '#eab308', // gold
    accentGlow: 'rgba(234, 179, 8, 0.3)',
    furPrimary: '#cbd5e1', // silver
    furSecondary: '#64748b', // steel
    furAccents: '#f8fafc', // light silver highlight
    eyesIris: '#eab308', // gold iris
    eyesSclera: '#ffffff',
    eyesPupil: '#020617',
    mouthInner: '#f43f5e',
    earsInner: '#ffe4e6',
    particles: ['#eab308', '#fef08a', '#e2e8f0'],
  },
  forest: {
    backgroundStart: '#061c14', // deep forest
    backgroundEnd: '#020a07',
    accent: '#84cc16', // lime green
    accentGlow: 'rgba(132, 204, 22, 0.3)',
    furPrimary: '#1b4332', // moss forest green
    furSecondary: '#081c15', // very dark green
    furAccents: '#d9f99d', // bright yellow-green
    eyesIris: '#2ec4b6', // teal hazel
    eyesSclera: '#f8fafc',
    eyesPupil: '#020617',
    mouthInner: '#f43f5e',
    earsInner: '#fecdd3',
    particles: ['#84cc16', '#22c55e', '#a3e635'],
  },
  cyber: {
    backgroundStart: '#0c0a1c',
    backgroundEnd: '#02010a',
    accent: '#ec4899', // hot pink
    accentGlow: 'rgba(236, 72, 153, 0.4)',
    furPrimary: '#1e1b4b', // tech indigo
    furSecondary: '#090514', // deep violet black
    furAccents: '#06b6d4', // neon cyan
    eyesIris: '#ec4899', // laser pink
    eyesSclera: '#e0f2fe',
    eyesPupil: '#02010a',
    mouthInner: '#f43f5e',
    earsInner: '#fda4af',
    particles: ['#ec4899', '#06b6d4', '#a855f7'],
  },
  galaxy: {
    backgroundStart: '#0b0f19',
    backgroundEnd: '#02040a',
    accent: '#8b5cf6', // neon purple
    accentGlow: 'rgba(139, 92, 246, 0.3)',
    furPrimary: '#2e1065', // royal purple
    furSecondary: '#0f052d', // void black
    furAccents: '#f472b6', // soft magenta nebula highlights
    eyesIris: '#8b5cf6', // celestial purple
    eyesSclera: '#ffffff',
    eyesPupil: '#02040a',
    mouthInner: '#db2777',
    earsInner: '#fbcfe8',
    particles: ['#8b5cf6', '#f472b6', '#38bdf8'],
  },
  shadow: {
    backgroundStart: '#110c1a',
    backgroundEnd: '#05030a',
    accent: '#a855f7', // purple
    accentGlow: 'rgba(168, 85, 247, 0.3)',
    furPrimary: '#1c1917', // stone black
    furSecondary: '#0c0a09', // shadow brown-black
    furAccents: '#4c1d95', // deep purple highlights
    eyesIris: '#6b21a8', // dark violet
    eyesSclera: '#f1f5f9',
    eyesPupil: '#000000',
    mouthInner: '#be123c',
    earsInner: '#f87171',
    particles: ['#a855f7', '#6366f1', '#1e1b4b'],
  },
  fire: {
    backgroundStart: '#1c0a0a',
    backgroundEnd: '#0a0202',
    accent: '#ef4444', // fire red
    accentGlow: 'rgba(239, 68, 68, 0.4)',
    furPrimary: '#2d0f0f', // volcanic ash
    furSecondary: '#0c0202', // magma black
    furAccents: '#f97316', // blaze orange highlights
    eyesIris: '#f97316', // molten orange
    eyesSclera: '#fef2f2',
    eyesPupil: '#020101',
    mouthInner: '#991b1b',
    earsInner: '#fecaca',
    particles: ['#ef4444', '#f97316', '#f59e0b'],
  },
};

export class ThemeManager {
  private currentTheme: ThemeName = 'classic';
  private timeOfDay: TimeOfDay = 'night';

  constructor() {
    this.detectTimeOfDay();
  }

  private detectTimeOfDay() {
    const hours = new Date().getHours();
    if (hours >= 6 && hours < 12) {
      this.timeOfDay = 'morning';
    } else if (hours >= 12 && hours < 17) {
      this.timeOfDay = 'afternoon';
    } else if (hours >= 17 && hours < 21) {
      this.timeOfDay = 'evening';
    } else {
      this.timeOfDay = 'night';
    }
  }

  public setTheme(theme: ThemeName) {
    if (THEMES[theme]) {
      this.currentTheme = theme;
    }
  }

  public getTheme(): ThemeName {
    return this.currentTheme;
  }

  public getColors(): ThemeColors {
    return THEMES[this.currentTheme];
  }

  public getTimeOfDay(): TimeOfDay {
    return this.timeOfDay;
  }

  public setTimeOfDay(time: TimeOfDay) {
    this.timeOfDay = time;
  }
}
