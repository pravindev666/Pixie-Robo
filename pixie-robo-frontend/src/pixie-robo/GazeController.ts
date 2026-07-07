/**
 * GazeController: Handles biological eye glances and head/ear anticipation sequencing.
 * Sequence: Eyes glance (50ms) -> Head rotation (150ms) -> Ear tilt (250ms) -> Body sway.
 */

export type GazeTarget = 'center' | 'left' | 'right' | 'up' | 'down' | 'ambient';

export class GazeController {
  public eyeX: number = 0;
  public eyeY: number = 0;
  public headX: number = 0;
  public headY: number = 0;
  public earTiltLeft: number = 0;
  public earTiltRight: number = 0;

  private targetEyeX: number = 0;
  private targetEyeY: number = 0;
  private targetHeadX: number = 0;
  private targetHeadY: number = 0;

  private currentTarget: GazeTarget = 'center';
  private anticipationTimer: number = 0;

  public setCursorCoordinates(normX: number, normY: number) {
    this.currentTarget = 'ambient';
    this.targetEyeX = Math.max(-0.8, Math.min(0.8, normX * 0.8));
    this.targetEyeY = Math.max(-0.6, Math.min(0.6, normY * 0.6));
    this.targetHeadX = Math.max(-0.5, Math.min(0.5, normX * 0.5));
    this.targetHeadY = Math.max(-0.4, Math.min(0.4, normY * 0.4));
    this.anticipationTimer = 0;
  }

  public setGaze(target: GazeTarget) {
    if (this.currentTarget === target) return;
    this.currentTarget = target;
    this.anticipationTimer = 0;

    switch (target) {
      case 'left':
        this.targetEyeX = -0.7;
        this.targetEyeY = -0.1;
        this.targetHeadX = -0.5;
        this.targetHeadY = -0.1;
        break;
      case 'right':
        this.targetEyeX = 0.7;
        this.targetEyeY = -0.1;
        this.targetHeadX = 0.5;
        this.targetHeadY = -0.1;
        break;
      case 'up':
        this.targetEyeX = 0.0;
        this.targetEyeY = -0.6;
        this.targetHeadX = 0.0;
        this.targetHeadY = -0.4;
        break;
      case 'down':
        this.targetEyeX = 0.0;
        this.targetEyeY = 0.5;
        this.targetHeadX = 0.0;
        this.targetHeadY = 0.3;
        break;
      case 'ambient':
        const dir = Math.random() > 0.5 ? 1 : -1;
        this.targetEyeX = 0.4 * dir;
        this.targetEyeY = (Math.random() - 0.5) * 0.3;
        this.targetHeadX = 0.25 * dir;
        this.targetHeadY = 0.1;
        break;
      case 'center':
      default:
        this.targetEyeX = 0;
        this.targetEyeY = 0;
        this.targetHeadX = 0;
        this.targetHeadY = 0;
        break;
    }
  }

  public update(dt: number) {
    this.anticipationTimer += dt;

    // 1. Immediate eye glance (fast lerp)
    this.eyeX += (this.targetEyeX - this.eyeX) * Math.min(1, dt * 15);
    this.eyeY += (this.targetEyeY - this.eyeY) * Math.min(1, dt * 15);

    // 2. Head follows with slight delay (anticipation)
    if (this.anticipationTimer > 0.08) {
      this.headX += (this.targetHeadX - this.headX) * Math.min(1, dt * 8);
      this.headY += (this.targetHeadY - this.headY) * Math.min(1, dt * 8);
    }

    // 3. Ears follow and tilt (asymmetric biological tilt)
    if (this.anticipationTimer > 0.15) {
      this.earTiltLeft = this.headX * 0.4 + Math.sin(this.anticipationTimer * 3) * 0.05;
      this.earTiltRight = -this.headX * 0.4 + Math.cos(this.anticipationTimer * 3) * 0.05;
    }
  }
}
