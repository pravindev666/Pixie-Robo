/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { CharacterState, DevMetrics, ThemeColors } from './types';

export class DeveloperMode {
  private active = false;
  private logs: string[] = [];

  constructor() {
    this.addLog('System initialized.');
    this.addLog('Simulator connected.');
  }

  public toggle() {
    this.active = !this.active;
    this.addLog(`Developer Mode: ${this.active ? 'ENABLED' : 'DISABLED'}`);
  }

  public setActive(active: boolean) {
    if (this.active !== active) {
      this.active = active;
      this.addLog(`Developer Mode: ${this.active ? 'ENABLED' : 'DISABLED'}`);
    }
  }

  public isActive(): boolean {
    return this.active;
  }

  public addLog(message: string) {
    const timestamp = new Date().toLocaleTimeString();
    this.logs.unshift(`[${timestamp}] ${message}`);
    if (this.logs.length > 8) {
      this.logs.pop(); // Keep only recent logs
    }
  }

  public draw(
    ctx: CanvasRenderingContext2D,
    width: number,
    height: number,
    metrics: DevMetrics,
    state: CharacterState,
    themeColors: ThemeColors
  ) {
    if (!this.active) return;

    ctx.save();

    // Backdrop transparent overlay container on the left
    const panelWidth = 320;
    const panelHeight = height - 40;
    const x = 20;
    const y = 20;

    ctx.fillStyle = 'rgba(15, 23, 42, 0.9)'; // Dark slate semi-transparent
    ctx.strokeStyle = themeColors.accent; // Highlight border
    ctx.lineWidth = 1.5;

    ctx.beginPath();
    ctx.roundRect(x, y, panelWidth, panelHeight, 12);
    ctx.fill();
    ctx.stroke();

    // Text configuration
    ctx.font = '12px "JetBrains Mono", "Courier New", monospace';
    ctx.fillStyle = '#f8fafc'; // light gray text
    ctx.shadowBlur = 0;

    let drawY = y + 25;
    const lineSpacing = 18;

    // --- Panel Header ---
    ctx.fillStyle = themeColors.accent;
    ctx.font = 'bold 13px "JetBrains Mono", "Courier New", monospace';
    ctx.fillText('⚡ PIXIE-ROBO DEV METRICS', x + 15, drawY);
    ctx.font = '12px "JetBrains Mono", "Courier New", monospace';
    drawY += lineSpacing * 1.5;

    // --- Performance Section ---
    ctx.fillStyle = '#94a3b8';
    ctx.fillText('// PERFORMANCE', x + 15, drawY);
    drawY += lineSpacing;

    ctx.fillStyle = '#f8fafc';
    ctx.fillText(`FPS:         ${metrics.fps} FPS`, x + 15, drawY);
    // Color code the FPS indicator for quick debug
    if (metrics.fps >= 55) ctx.fillStyle = '#10b981'; // emerald
    else if (metrics.fps >= 40) ctx.fillStyle = '#f59e0b'; // amber
    else ctx.fillStyle = '#ef4444'; // rose
    ctx.beginPath();
    ctx.arc(x + panelWidth - 25, drawY - 4, 5, 0, Math.PI * 2);
    ctx.fill();
    
    ctx.fillStyle = '#f8fafc';
    drawY += lineSpacing;
    ctx.fillText(`CPU Core:    ${metrics.cpuLoadString}`, x + 15, drawY);
    drawY += lineSpacing * 1.3;

    // --- Character State Section ---
    ctx.fillStyle = '#94a3b8';
    ctx.fillText('// COMPANION MODULES', x + 15, drawY);
    drawY += lineSpacing;

    ctx.fillStyle = '#f8fafc';
    ctx.fillText(`Emotion:     ${metrics.emotion.toUpperCase()}`, x + 15, drawY);
    drawY += lineSpacing;
    ctx.fillText(`Idle Mode:   ${metrics.currentIdleAnimation}`, x + 15, drawY);
    drawY += lineSpacing;
    ctx.fillText(`Theme:       ${metrics.theme.toUpperCase()}`, x + 15, drawY);
    drawY += lineSpacing;
    ctx.fillText(`Look Vector: [x: ${state.lookCurrent.x.toFixed(2)}, y: ${state.lookCurrent.y.toFixed(2)}]`, x + 15, drawY);
    drawY += lineSpacing * 1.3;

    // --- Physics Spring System ---
    ctx.fillStyle = '#94a3b8';
    ctx.fillText('// PHYSICAL SPRINGS', x + 15, drawY);
    drawY += lineSpacing;

    ctx.fillStyle = '#f8fafc';
    const headRotDeg = (state.headRotation * 180 / Math.PI).toFixed(1);
    ctx.fillText(`Head Rot:    ${headRotDeg}°`, x + 15, drawY);
    ctx.fillStyle = 'rgba(255, 255, 255, 0.4)';
    ctx.fillText(`target: ${(state.headPhysics.rotation.target * 180 / Math.PI).toFixed(0)}°`, x + 180, drawY);
    
    ctx.fillStyle = '#f8fafc';
    drawY += lineSpacing;
    ctx.fillText(`Head Trans:  [x: ${state.headTranslation.x.toFixed(0)}, y: ${state.headTranslation.y.toFixed(0)}]`, x + 15, drawY);
    
    drawY += lineSpacing;
    const earL = (state.earLeftAngle * 180 / Math.PI).toFixed(1);
    ctx.fillText(`Ear L Angle: ${earL}°`, x + 15, drawY);
    
    drawY += lineSpacing;
    const earR = (state.earRightAngle * 180 / Math.PI).toFixed(1);
    ctx.fillText(`Ear R Angle: ${earR}°`, x + 15, drawY);
    drawY += lineSpacing * 1.3;

    // --- WebSocket Section ---
    ctx.fillStyle = '#94a3b8';
    ctx.fillText('// TELEMETRY SOCKET', x + 15, drawY);
    drawY += lineSpacing;

    // Socket status bubble
    ctx.fillStyle = '#f8fafc';
    ctx.fillText(`Status:      ${metrics.socketStatus}`, x + 15, drawY);
    if (metrics.socketStatus === 'connected') ctx.fillStyle = '#10b981';
    else if (metrics.socketStatus === 'connecting') ctx.fillStyle = '#f59e0b';
    else ctx.fillStyle = '#ef4444';
    ctx.beginPath();
    ctx.arc(x + panelWidth - 25, drawY - 4, 5, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#f8fafc';
    drawY += lineSpacing;
    ctx.fillText(`Rx Packets:  ${metrics.wsMessageCount}`, x + 15, drawY);
    drawY += lineSpacing * 1.3;

    // --- Telemetry Console Logs ---
    ctx.fillStyle = '#94a3b8';
    ctx.fillText('// INCOMING TELEMETRY LOGS', x + 15, drawY);
    drawY += lineSpacing * 1.1;

    for (let i = 0; i < this.logs.length; i++) {
      ctx.fillStyle = i === 0 ? themeColors.accent : '#94a3b8'; // Highlight newest log
      ctx.fillText(this.logs[i], x + 15, drawY);
      drawY += lineSpacing * 0.95;
    }

    // --- Footer Key Tip ---
    ctx.fillStyle = '#64748b';
    ctx.fillText('Press [D] to hide overlay', x + 15, panelHeight - 15);

    ctx.restore();
  }
}
