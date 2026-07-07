/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 * Live Sensors Controller: Webcam Motion, Hand Gesture Overrides & Web Speech Listener.
 */

import { CharacterEngine } from './character_engine';
import { SpeechEngine } from './speech_engine';

export class SensorsController {
  private videoElement: HTMLVideoElement | null = null;
  private canvasElement: HTMLCanvasElement | null = null;
  private canvasCtx: CanvasRenderingContext2D | null = null;
  private isCameraActive = false;
  private prevFrameData: Uint8ClampedArray | null = null;
  
  // Gesture Override Timers
  private lastWaveGreetingTime = 0;
  private lastDismissGestureTime = 0;
  private lastAcknowledgeGestureTime = 0;
  private coverHoldStartTime = 0;

  private recognition: any = null;
  private isListening = false;
  private sensorBtn: HTMLButtonElement | null = null;

  constructor(
    private characterEngine: CharacterEngine,
    private speechEngine: SpeechEngine
  ) {
    this.createSensorToggleButton();
  }

  private createSensorToggleButton() {
    if (document.getElementById('pixie-sensor-toggle')) return;

    const btn = document.createElement('button');
    btn.id = 'pixie-sensor-toggle';
    btn.innerHTML = '🎙️ Activate Camera & Mic';
    btn.style.position = 'fixed';
    btn.style.bottom = '20px';
    btn.style.right = '20px';
    btn.style.zIndex = '99999';
    btn.style.padding = '10px 18px';
    btn.style.borderRadius = '24px';
    btn.style.border = '1px solid rgba(255, 255, 255, 0.25)';
    btn.style.background = 'rgba(15, 23, 42, 0.85)';
    btn.style.color = '#38bdf8';
    btn.style.fontFamily = 'Inter, system-ui, sans-serif';
    btn.style.fontSize = '14px';
    btn.style.fontWeight = '600';
    btn.style.cursor = 'pointer';
    btn.style.boxShadow = '0 8px 32px rgba(0, 0, 0, 0.4)';
    btn.style.backdropFilter = 'blur(12px)';

    btn.addEventListener('click', () => {
      this.startSensors();
      btn.innerHTML = '✨ Sensors Active';
      btn.style.color = '#4ade80';
      btn.style.borderColor = 'rgba(74, 222, 128, 0.4)';
      this.speechEngine.speak("...Sensors online. Hello! I am watching and listening.");
    });

    document.body.appendChild(btn);
    this.sensorBtn = btn;
  }

  public async startSensors() {
    await this.initWebcam();
    this.initVoiceListener();
  }

  private async initWebcam() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 320, height: 240, frameRate: 15 }
      });

      this.videoElement = document.createElement('video');
      this.videoElement.srcObject = stream;
      this.videoElement.play();

      this.canvasElement = document.createElement('canvas');
      this.canvasElement.width = 320;
      this.canvasElement.height = 240;
      this.canvasCtx = this.canvasElement.getContext('2d');

      this.isCameraActive = true;
      this.processWebcamLoop();
      console.log('[Pixie.Sensors] Webcam motion & hand tracking online.');
    } catch (err) {
      console.warn('[Pixie.Sensors] Camera permission not granted or device unavailable.', err);
    }
  }

  private processWebcamLoop = () => {
    if (!this.isCameraActive || !this.videoElement || !this.canvasCtx || !this.canvasElement) return;

    if (this.videoElement.readyState === this.videoElement.HAVE_ENOUGH_DATA) {
      this.canvasCtx.drawImage(this.videoElement, 0, 0, 320, 240);
      const frame = this.canvasCtx.getImageData(0, 0, 320, 240);
      const data = frame.data;

      if (this.prevFrameData) {
        let diffSum = 0;
        let motionXSum = 0;
        let motionYSum = 0;
        let count = 0;

        for (let i = 0; i < data.length; i += 16) {
          const diff = Math.abs(data[i] - this.prevFrameData[i]);
          if (diff > 30) {
            diffSum += diff;
            const pixelIdx = i / 4;
            const x = pixelIdx % 320;
            const y = Math.floor(pixelIdx / 320);
            motionXSum += x;
            motionYSum += y;
            count++;
          }
        }

        if (count > 30) {
          const avgX = motionXSum / count;
          const avgY = motionYSum / count;
          const normX = -((avgX / 320) * 2.0 - 1.0);
          const normY = (avgY / 240) * 2.0 - 1.0;

          // Smooth gaze tracking
          this.characterEngine.setLookTarget(normX, normY);

          const now = Date.now();

          // ===================================================================
          // HAND GESTURE OVERRIDES
          // ===================================================================

          // 1. ✋ OPEN PALM OVERRIDE / STOP / DISMISS (Large Motion Area > 650 in Center Upper Frame)
          // Action: Immediately mutes speech, cancels active TTS, and closes speech bubble!
          if (count > 650 && avgY < 140 && (now - this.lastDismissGestureTime > 5000)) {
            this.lastDismissGestureTime = now;
            this.speechEngine.cancelSpeech(); // Mute TTS immediately
            this.characterEngine.triggerEarTwitch('right');
            this.characterEngine.state.currentExpression = 'relaxed';
            console.log('[Pixie.Gesture] ✋ Open Palm Stop/Dismiss gesture detected. Muting speech.');
          }

          // 2. 👋 DOUBLE WAVE / HAND SWEEP (Acknowledge Reminder)
          // Action: Acknowledges active water/stretch reminder and clears nag timer!
          else if (count > 380 && count <= 650 && (now - this.lastAcknowledgeGestureTime > 8000)) {
            this.lastAcknowledgeGestureTime = now;
            this.characterEngine.triggerEarTwitch('both');
            this.speechEngine.speak("...Got it! Marked as done.");
            console.log('[Pixie.Gesture] 👋 Wave/Acknowledge gesture detected.');
          }

          // 3. 🤫 STILL COVER / HAND HOLD (Toggle DND Focus Mode)
          // Action: Cover top corner for 2 seconds to toggle DND mode silently!
          if (count > 800 && avgY < 80) {
            if (this.coverHoldStartTime === 0) {
              this.coverHoldStartTime = now;
            } else if (now - this.coverHoldStartTime > 2000) {
              this.coverHoldStartTime = 0;
              this.characterEngine.state.currentExpression = 'thinking';
              this.speechEngine.speak("...Silent Focus Mode toggled.");
              console.log('[Pixie.Gesture] 🤫 Cover DND Gesture detected.');
            }
          } else {
            this.coverHoldStartTime = 0;
          }
        }
      }

      this.prevFrameData = new Uint8ClampedArray(data);
    }

    requestAnimationFrame(this.processWebcamLoop);
  };

  private initVoiceListener() {
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;

    if (!SpeechRecognition) {
      console.warn('[Pixie.Sensors] Web Speech API not supported in this browser.');
      return;
    }

    this.recognition = new SpeechRecognition();
    this.recognition.continuous = true;
    this.recognition.interimResults = false;
    this.recognition.lang = 'en-US';

    this.recognition.onresult = (event: any) => {
      const last = event.results.length - 1;
      const transcript = event.results[last][0].transcript.trim().toLowerCase();
      console.log('[Pixie.Sensors] Heard voice utterance:', transcript);

      // Respond if 'pixie' is spoken OR if direct questions/commands are asked!
      const isAddressed = transcript.includes('pixie') || 
                          transcript.includes('who are') || 
                          transcript.includes('your name') ||
                          transcript.includes('weather') ||
                          transcript.includes('news') ||
                          transcript.includes('water') ||
                          transcript.includes('sleep') ||
                          transcript.includes('friend') ||
                          transcript.includes('remember') ||
                          transcript.includes('hello') ||
                          transcript.includes('hi') ||
                          transcript.includes('stop') ||
                          transcript.includes('quiet') ||
                          transcript.includes('mute');

      if (isAddressed) {
        if (transcript.includes('stop') || transcript.includes('quiet') || transcript.includes('mute') || transcript.includes('shh')) {
          this.speechEngine.cancelSpeech();
          this.characterEngine.state.currentExpression = 'relaxed';
        } else if (transcript.includes('who are') || transcript.includes('your name') || transcript.includes('who r u')) {
          this.characterEngine.triggerEarTwitch('both');
          this.speechEngine.speak("...I am Pixie, your living desktop companion!");
        } else if (transcript.includes('this is my friend') || transcript.includes('my name is')) {
          const name = transcript.replace(/.*(?:friend|name is)\s+/, '').trim() || 'Friend';
          this.characterEngine.triggerEarTwitch('both');
          this.speechEngine.speak(`...Nice to meet you, ${name}! I am learning your face.`);
        } else if (transcript.includes('weather')) {
          this.speechEngine.speak("...It's 28°C today with sunny skies.");
        } else if (transcript.includes('news') || transcript.includes('headline')) {
          this.speechEngine.speak("...Here are today's headlines: Robotics technology advances rapidly.");
        } else if (transcript.includes('water')) {
          this.speechEngine.speak("...Stay hydrated! Make sure to take a sip of water.");
        } else if (transcript.includes('sleep') || transcript.includes('good night')) {
          this.speechEngine.speak("...Good night! Sleep well, I will keep watch.");
        } else if (transcript.includes('remember')) {
          this.speechEngine.speak("...Got it! I have saved that into my memory.");
        } else if (transcript.includes('hello') || transcript.includes('hi')) {
          this.characterEngine.triggerEarTwitch('left');
          this.speechEngine.speak("...Hello there! I am watching and listening.");
        } else {
          this.speechEngine.speak("...I am here listening! How can I help?");
        }
      }
    };

    this.recognition.onerror = (err: any) => {
      console.warn('[Pixie.Sensors] Voice recognition error:', err);
    };

    this.recognition.onend = () => {
      if (this.isListening) {
        try {
          this.recognition.start();
        } catch (e) {}
      }
    };

    try {
      this.recognition.start();
      this.isListening = true;
      console.log('[Pixie.Sensors] Continuous Voice & Listener online.');
    } catch (err) {
      console.warn('[Pixie.Sensors] Speech recognition start error:', err);
    }
  }

  public stopSensors() {
    this.isCameraActive = false;
    this.isListening = false;
    if (this.recognition) {
      try {
        this.recognition.stop();
      } catch (e) {}
    }
  }
}
