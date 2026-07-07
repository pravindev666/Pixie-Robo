/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { CharacterState } from './types';

export class SpeechEngine {
  private fullText = '';
  private currentText = '';
  private isTyping = false;
  private charIndex = 0;
  private typeTimer = 0;
  private typeSpeed = 0.04; // Seconds per character (40ms)

  private bubbleAlpha = 0;
  private targetBubbleAlpha = 0;
  private bubbleFadeSpeed = 6.0; // multiplier

  private bubbleLifetime = 0;
  private maxBubbleLifetime = 5.0; // Auto dismiss after 5 seconds of completion

  private syllableTimer = 0;

  constructor() {}

  public speak(text: string) {
    this.fullText = text;
    this.currentText = '';
    this.charIndex = 0;
    this.isTyping = true;
    this.typeTimer = 0;
    this.targetBubbleAlpha = 1.0;
    this.bubbleLifetime = 0;

    // Play soft voice out loud through computer speakers using Web Speech Synthesis!
    if ('speechSynthesis' in window) {
      try {
        window.speechSynthesis.cancel(); // cancel any active utterance
        const utterance = new SpeechSynthesisUtterance(text.replace(/^\.\.\./, ''));
        utterance.rate = 0.95; // calm, clear speech rate
        utterance.pitch = 1.05; // warm pitch
        window.speechSynthesis.speak(utterance);
      } catch (e) {
        console.warn('[Pixie.SpeechEngine] TTS audio playback error:', e);
      }
    }
  }

  public clear() {
    this.targetBubbleAlpha = 0;
    this.isTyping = false;
  }

  public update(deltaTimeSec: number, state: CharacterState) {
    // 1. Easing speech bubble opacity
    if (this.bubbleAlpha !== this.targetBubbleAlpha) {
      this.bubbleAlpha += (this.targetBubbleAlpha - this.bubbleAlpha) * this.bubbleFadeSpeed * deltaTimeSec;
      if (Math.abs(this.bubbleAlpha - this.targetBubbleAlpha) < 0.01) {
        this.bubbleAlpha = this.targetBubbleAlpha;
      }
    }

    // 2. Typing animation loop
    if (this.isTyping) {
      this.typeTimer += deltaTimeSec;
      
      // Perform mouth lip-sync animation while speaking/typing!
      this.syllableTimer += deltaTimeSec * 16.0;
      // Oscillate mouth open/close representing syllable phonemes
      state.mouthOpen = (Math.sin(this.syllableTimer) + 1.0) * 0.5 * 0.35; // open up to 35%
      
      if (this.typeTimer >= this.typeSpeed) {
        this.typeTimer = 0;
        this.currentText += this.fullText[this.charIndex];
        this.charIndex++;

        // Random organic punctuation delays for dramatic pause
        const lastChar = this.currentText[this.currentText.length - 1];
        if (lastChar === '.' || lastChar === '?' || lastChar === '!') {
          this.typeSpeed = 0.45; // long pause at period
        } else if (lastChar === ',') {
          this.typeSpeed = 0.22; // small comma pause
        } else {
          this.typeSpeed = 0.03 + Math.random() * 0.02; // standard letter pacing
        }

        if (this.charIndex >= this.fullText.length) {
          this.isTyping = false;
          state.mouthOpen = 0.0; // Close mouth when typing completes
        }
      }
    } else if (this.bubbleAlpha > 0 && this.targetBubbleAlpha > 0) {
      // Mouth rests closed
      state.mouthOpen = 0;

      // Increment bubble lifetime
      this.bubbleLifetime += deltaTimeSec;
      if (this.bubbleLifetime >= this.maxBubbleLifetime) {
        this.clear();
      }
    }
  }

  public draw(ctx: CanvasRenderingContext2D, charX: number, charY: number) {
    if (this.bubbleAlpha <= 0.01) return;

    ctx.save();
    ctx.globalAlpha = this.bubbleAlpha;

    // Positioning the speech bubble slightly above and to the right of the head
    const bubbleX = charX + 160;
    const bubbleY = charY - 140;
    const maxWidth = 260;

    // Word wrap rendering logic
    ctx.font = '500 15px "Inter", "system-ui", sans-serif';
    const lines = this.wrapText(ctx, this.currentText, maxWidth - 32);
    
    // Calculate bubble height dynamically based on wrapped line count
    const lineHeight = 22;
    const bubbleHeight = Math.max(65, lines.length * lineHeight + 32);
    const bubbleWidth = maxWidth;

    // --- Draw Ghibli glassmorphism speech bubble container ---
    // Drop shadow
    ctx.shadowColor = 'rgba(0, 0, 0, 0.35)';
    ctx.shadowBlur = 24;
    ctx.shadowOffsetX = 0;
    ctx.shadowOffsetY = 8;

    // White semi-transparent backdrop
    ctx.fillStyle = 'rgba(15, 23, 42, 0.85)'; // high contrast dark slate bubble background
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.15)';
    ctx.lineWidth = 1.5;

    // Rounded rectangle bubble shape
    const r = 16; // border radius
    ctx.beginPath();
    ctx.moveTo(bubbleX + r, bubbleY);
    ctx.lineTo(bubbleX + bubbleWidth - r, bubbleY);
    ctx.arcTo(bubbleX + bubbleWidth, bubbleY, bubbleX + bubbleWidth, bubbleY + r, r);
    ctx.lineTo(bubbleX + bubbleWidth, bubbleY + bubbleHeight - r);
    ctx.arcTo(bubbleX + bubbleWidth, bubbleY + bubbleHeight, bubbleX + bubbleWidth - r, bubbleY + bubbleHeight, r);
    
    // Draw bubble anchor tail pointing to the wolf snout area
    ctx.lineTo(bubbleX + 35, bubbleY + bubbleHeight);
    ctx.lineTo(bubbleX + 15, bubbleY + bubbleHeight + 15);
    ctx.lineTo(bubbleX + 15, bubbleY + bubbleHeight);

    ctx.lineTo(bubbleX + r, bubbleY + bubbleHeight);
    ctx.arcTo(bubbleX, bubbleY + bubbleHeight, bubbleX, bubbleY + bubbleHeight - r, r);
    ctx.lineTo(bubbleX, bubbleY + r);
    ctx.arcTo(bubbleX, bubbleY, bubbleX + r, bubbleY, r);
    ctx.closePath();
    ctx.fill();
    
    // Border stroke
    ctx.shadowColor = 'transparent'; // Reset shadows before stroke
    ctx.stroke();

    // --- Draw speech text ---
    ctx.fillStyle = '#f8fafc'; // light text for contrast
    ctx.shadowColor = 'transparent';
    ctx.shadowBlur = 0;
    
    for (let i = 0; i < lines.length; i++) {
      ctx.fillText(lines[i], bubbleX + 16, bubbleY + 24 + i * lineHeight);
    }

    // Little typing blinking cursor indicator when actively writing
    if (this.isTyping && Math.floor(Date.now() / 250) % 2 === 0) {
      const lastLineIndex = lines.length - 1;
      const lastLine = lines[lastLineIndex] || '';
      const textWidth = ctx.measureText(lastLine).width;
      
      const cursorX = bubbleX + 16 + textWidth + 3;
      const cursorY = bubbleY + 24 + lastLineIndex * lineHeight - 12;
      ctx.fillStyle = '#38bdf8'; // light sky-blue caret
      ctx.fillRect(cursorX, cursorY, 6, 14);
    }

    ctx.restore();
  }

  private wrapText(ctx: CanvasRenderingContext2D, text: string, maxWidth: number): string[] {
    const words = text.split(' ');
    const lines: string[] = [];
    let currentLine = words[0] || '';

    for (let i = 1; i < words.length; i++) {
      const word = words[i];
      const width = ctx.measureText(currentLine + ' ' + word).width;
      if (width < maxWidth) {
        currentLine += ' ' + word;
      } else {
        lines.push(currentLine);
        currentLine = word;
      }
    }
    if (currentLine) {
      lines.push(currentLine);
    }
    return lines;
  }
}
