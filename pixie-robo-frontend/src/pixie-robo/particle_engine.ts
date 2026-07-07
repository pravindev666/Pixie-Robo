/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { Particle, ParticleType } from './types';

export class ParticleEngine {
  private particles: Particle[] = [];
  private pool: Particle[] = [];
  private nextId = 0;
  private currentType: ParticleType = 'dust';
  private emissionTimer = 0;
  private windX = 0;
  private windY = 0;
  private windTime = 0;

  constructor() {
    // Warm up the pool with 200 particles to avoid memory allocation spikes
    for (let i = 0; i < 200; i++) {
      this.pool.push({
        id: -1,
        x: 0,
        y: 0,
        vx: 0,
        vy: 0,
        size: 0,
        color: '#ffffff',
        alpha: 0,
        life: 0,
        maxLife: 0,
        type: 'dust',
      });
    }
  }

  public setParticleType(type: ParticleType) {
    this.currentType = type;
  }

  private getParticle(): Particle {
    if (this.pool.length > 0) {
      const p = this.pool.pop()!;
      p.id = this.nextId++;
      p.life = 0;
      p.alpha = 1.0;
      p.angle = Math.random() * Math.PI * 2;
      p.angularVelocity = (Math.random() - 0.5) * 2;
      return p;
    }
    // Backup allocation if pool runs out
    return {
      id: this.nextId++,
      x: 0,
      y: 0,
      vx: 0,
      vy: 0,
      size: 0,
      color: '#ffffff',
      alpha: 1,
      life: 0,
      maxLife: 100,
      angle: Math.random() * Math.PI * 2,
      angularVelocity: (Math.random() - 0.5) * 2,
      type: this.currentType,
    };
  }

  private releaseParticle(p: Particle) {
    p.id = -1;
    this.pool.push(p);
  }

  public emit(x: number, y: number, count = 1, colors: string[] = ['#ffffff']) {
    for (let i = 0; i < count; i++) {
      const p = this.getParticle();
      p.type = this.currentType;
      p.x = x;
      p.y = y;
      
      const angle = Math.random() * Math.PI * 2;
      let speed = 0;
      p.color = colors[Math.floor(Math.random() * colors.length)];

      switch (this.currentType) {
        case 'stars':
          speed = Math.random() * 80 + 30;
          p.vx = Math.cos(angle) * speed;
          p.vy = Math.sin(angle) * speed;
          p.size = Math.random() * 3 + 1;
          p.maxLife = Math.random() * 1.5 + 0.5;
          break;
        case 'glow':
          speed = Math.random() * 30 + 10;
          p.vx = Math.cos(angle) * speed;
          p.vy = Math.sin(angle) * speed;
          p.size = Math.random() * 12 + 6;
          p.maxLife = Math.random() * 2.0 + 1.0;
          break;
        case 'fireflies':
          p.vx = (Math.random() - 0.5) * 40;
          p.vy = -Math.random() * 30 - 10;
          p.size = Math.random() * 4 + 2;
          p.maxLife = Math.random() * 5.0 + 3.0;
          break;
        case 'dust':
          p.vx = (Math.random() - 0.5) * 4.0;
          p.vy = (Math.random() - 0.5) * 4.0;
          p.size = Math.random() * 2 + 1;
          p.maxLife = Math.random() * 8.0 + 6.0;
          break;
        case 'magic':
          speed = Math.random() * 120 + 40;
          p.vx = Math.cos(angle) * speed;
          p.vy = Math.sin(angle) * speed - 50; // rise slightly
          p.size = Math.random() * 5 + 2;
          p.maxLife = Math.random() * 1.0 + 0.5;
          break;
        case 'rain':
          p.vx = -100 - Math.random() * 50; // heavy slant
          p.vy = Math.random() * 400 + 600; // fast fall
          p.size = Math.random() * 1.5 + 0.5;
          p.maxLife = Math.random() * 1.2 + 0.8;
          break;
        case 'snow':
          p.vx = (Math.random() - 0.5) * 40;
          p.vy = Math.random() * 60 + 40;
          p.size = Math.random() * 4 + 1.5;
          p.maxLife = Math.random() * 4.0 + 3.0;
          break;
        case 'leaves':
          p.vx = -Math.random() * 80 - 40;
          p.vy = Math.random() * 50 + 50;
          p.size = Math.random() * 12 + 6; // leaf size
          p.maxLife = Math.random() * 5.0 + 4.0;
          break;
      }
      this.particles.push(p);
    }
  }

  public update(deltaTimeSec: number, width: number, height: number, colors: string[]) {
    this.windTime += deltaTimeSec;
    // Generate organic shifting breeze
    this.windX = Math.sin(this.windTime * 0.5) * 40 + Math.cos(this.windTime * 1.5) * 10;
    this.windY = Math.cos(this.windTime * 0.3) * 10;

    // Environmental emission triggers
    this.emissionTimer += deltaTimeSec;
    const threshold = this.getEmissionInterval();
    if (this.emissionTimer >= threshold) {
      this.emissionTimer = 0;
      this.triggerAmbientEmission(width, height, colors);
    }

    // Process existing active particles
    for (let i = this.particles.length - 1; i >= 0; i--) {
      const p = this.particles[i];
      p.life += deltaTimeSec;

      if (p.life >= p.maxLife) {
        this.particles.splice(i, 1);
        this.releaseParticle(p);
        continue;
      }

      // Compute life fraction
      const lifeFraction = p.life / p.maxLife;

      // Apply dynamics based on type
      switch (p.type) {
        case 'stars':
          p.vx *= 0.95;
          p.vy *= 0.95;
          p.alpha = Math.max(0, Math.sin(lifeFraction * Math.PI));
          break;
        case 'glow':
          p.vx *= 0.97;
          p.vy *= 0.97;
          p.alpha = Math.max(0, 1.0 - lifeFraction);
          break;
        case 'fireflies':
          // Sinusoidal flight path
          p.vx += Math.sin(p.life * 2 + p.id) * 30 * deltaTimeSec;
          p.vy += Math.cos(p.life * 1.5) * 15 * deltaTimeSec;
          p.alpha = Math.max(0, Math.sin(lifeFraction * Math.PI) * (0.4 + Math.abs(Math.sin(p.life * 5)) * 0.6));
          break;
        case 'dust':
          p.vx += this.windX * 0.1 * deltaTimeSec;
          p.alpha = Math.max(0, Math.sin(lifeFraction * Math.PI) * 0.6);
          break;
        case 'magic':
          p.vx += (Math.random() - 0.5) * 20;
          p.vy -= 10 * deltaTimeSec; // rising force
          p.alpha = Math.max(0, 1.0 - lifeFraction);
          break;
        case 'rain':
          p.alpha = Math.min(1.0, (1.0 - lifeFraction) * 2);
          break;
        case 'snow':
          // Fluttering sideways
          p.vx += Math.sin(p.life * 3 + p.id) * 15 * deltaTimeSec + this.windX * 0.1 * deltaTimeSec;
          p.alpha = Math.max(0, Math.sin(lifeFraction * Math.PI));
          break;
        case 'leaves':
          // Fluttering leaf rotation & heavy sway
          p.vx += Math.sin(p.life * 2) * 40 * deltaTimeSec + this.windX * 0.3 * deltaTimeSec;
          if (p.angle !== undefined && p.angularVelocity !== undefined) {
            p.angle += p.angularVelocity * deltaTimeSec;
          }
          p.alpha = Math.max(0, Math.sin(lifeFraction * Math.PI) * 0.9);
          break;
      }

      // Update positions
      p.x += p.vx * deltaTimeSec;
      p.y += p.vy * deltaTimeSec;

      // Handle screen wrap/boundary checks for weather effects
      if (p.type === 'rain' && p.y > height) {
        p.y = -10;
        p.x = Math.random() * (width + 200);
        p.life = 0;
      }
      if (p.type === 'snow' && p.y > height) {
        p.y = -10;
        p.x = Math.random() * width;
        p.life = 0;
      }
      if (p.type === 'leaves' && (p.y > height || p.x < -20)) {
        p.y = -10;
        p.x = Math.random() * (width + 100);
        p.life = 0;
      }
    }
  }

  public draw(ctx: CanvasRenderingContext2D) {
    ctx.save();
    for (const p of this.particles) {
      ctx.globalAlpha = p.alpha;
      ctx.fillStyle = p.color;

      if (p.type === 'leaves') {
        // Draw elegant vector leaves
        ctx.save();
        ctx.translate(p.x, p.y);
        ctx.rotate(p.angle || 0);
        ctx.beginPath();
        // Drawing an almond leaf shape
        ctx.moveTo(0, -p.size / 2);
        ctx.quadraticCurveTo(p.size / 2, 0, 0, p.size / 2);
        ctx.quadraticCurveTo(-p.size / 2, 0, 0, -p.size / 2);
        ctx.fill();
        
        // Leaf center spine
        ctx.strokeStyle = 'rgba(0,0,0,0.15)';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(0, -p.size / 2);
        ctx.lineTo(0, p.size / 2);
        ctx.stroke();
        ctx.restore();
      } else if (p.type === 'rain') {
        // Rain streak
        ctx.strokeStyle = p.color;
        ctx.lineWidth = p.size;
        ctx.beginPath();
        ctx.moveTo(p.x, p.y);
        // slant streak
        ctx.lineTo(p.x - p.vx * 0.015, p.y - p.vy * 0.015);
        ctx.stroke();
      } else if (p.type === 'glow') {
        // Draw smooth radial glowing dot
        const grad = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.size);
        grad.addColorStop(0, p.color);
        grad.addColorStop(0.5, this.adjustAlpha(p.color, 0.4));
        grad.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        ctx.fill();
      } else {
        // Star or circle
        ctx.beginPath();
        if (p.type === 'stars' && p.size > 2) {
          // Draw a tiny four-point star spark
          const s = p.size * 1.5;
          ctx.moveTo(p.x, p.y - s);
          ctx.lineTo(p.x + s * 0.3, p.y - s * 0.3);
          ctx.lineTo(p.x + s, p.y);
          ctx.lineTo(p.x + s * 0.3, p.y + s * 0.3);
          ctx.lineTo(p.x, p.y + s);
          ctx.lineTo(p.x - s * 0.3, p.y + s * 0.3);
          ctx.lineTo(p.x - s, p.y);
          ctx.lineTo(p.x - s * 0.3, p.y - s * 0.3);
          ctx.closePath();
        } else {
          ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        }
        ctx.fill();
      }
    }
    ctx.restore();
  }

  private getEmissionInterval(): number {
    switch (this.currentType) {
      case 'rain': return 0.02; // ultra high emission rate
      case 'snow': return 0.08;
      case 'leaves': return 0.25;
      case 'fireflies': return 0.15;
      case 'glow': return 0.3;
      case 'stars': return 0.15;
      case 'dust': return 0.12;
      default: return 0.1;
    }
  }

  private triggerAmbientEmission(width: number, height: number, colors: string[]) {
    // Determine random positions based on weather vs environment
    if (this.currentType === 'rain' || this.currentType === 'snow' || this.currentType === 'leaves') {
      // Emit from top or top-right
      const emitX = Math.random() * (width + 200);
      this.emit(emitX, -20, 1, colors);
    } else {
      // General ambient particles floating anywhere
      const rx = Math.random() * width;
      const ry = Math.random() * height;
      this.emit(rx, ry, 1, colors);
    }
  }

  private adjustAlpha(color: string, alpha: number): string {
    if (color.startsWith('#')) {
      const bigint = parseInt(color.replace('#', ''), 16);
      const r = (bigint >> 16) & 255;
      const g = (bigint >> 8) & 255;
      const b = bigint & 255;
      return `rgba(${r}, ${g}, ${b}, ${alpha})`;
    }
    return color;
  }
}
