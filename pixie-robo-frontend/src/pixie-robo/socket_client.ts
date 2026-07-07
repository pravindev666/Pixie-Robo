/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 * WebSocket Client — connects to the Python backend brain.
 * Tries real connection first, falls back to quiet idle mode (no random spam).
 */

import { Expression } from './types';

export interface SocketMessage {
  emotion?: Expression;
  animation?: 'blink' | 'twitch_left' | 'twitch_right' | 'twitch_both' | 'shake' | 'nod' | 'yawn';
  speech?: string;
  particle?: 'stars' | 'glow' | 'fireflies' | 'dust' | 'magic' | 'rain' | 'snow' | 'leaves';
  theme?: string;
  // Raw event bus packets from Python backend
  event_type?: string;
  payload?: any;
  source?: string;
}

export type SocketStatus = 'connected' | 'disconnected' | 'connecting';

export class SocketClient {
  private url: string;
  private socket: WebSocket | null = null;
  private status: SocketStatus = 'disconnected';
  private onMessageCallbacks: ((msg: SocketMessage) => void)[] = [];
  private onStatusChangeCallbacks: ((status: SocketStatus) => void)[] = [];
  private messageCount = 0;
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null;

  constructor(url = 'ws://localhost:8420/ws/events') {
    this.url = url;
  }

  public connect() {
    try {
      this.status = 'connecting';
      this.triggerStatusChange('connecting');
      this.socket = new WebSocket(this.url);

      this.socket.onopen = () => {
        this.status = 'connected';
        this.triggerStatusChange('connected');
        console.log('[Pixie.Socket] Connected to Python brain at', this.url);
      };

      this.socket.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data) as SocketMessage;
          this.messageCount++;
          this.triggerMessage(data);
        } catch (e) {
          console.error('[Pixie.Socket] Payload parsing failed:', e);
        }
      };

      this.socket.onclose = () => {
        this.status = 'disconnected';
        this.triggerStatusChange('disconnected');
        console.log('[Pixie.Socket] Disconnected. Retrying in 5s...');
        // Auto-reconnect after 5 seconds
        this.reconnectTimer = setTimeout(() => this.connect(), 5000);
      };

      this.socket.onerror = () => {
        console.warn('[Pixie.Socket] Connection error. Brain may not be running.');
        this.status = 'disconnected';
        this.triggerStatusChange('disconnected');
      };
    } catch (err) {
      console.warn('[Pixie.Socket] WebSocket creation failed:', err);
      this.status = 'disconnected';
      this.triggerStatusChange('disconnected');
      // Retry connection
      this.reconnectTimer = setTimeout(() => this.connect(), 5000);
    }
  }

  public getStatus(): SocketStatus {
    return this.status;
  }

  public getMessageCount(): number {
    return this.messageCount;
  }

  public onMessage(callback: (msg: SocketMessage) => void) {
    this.onMessageCallbacks.push(callback);
  }

  public onStatusChange(callback: (status: SocketStatus) => void) {
    this.onStatusChangeCallbacks.push(callback);
    callback(this.status);
  }

  public sendMockMessage(msg: SocketMessage) {
    this.messageCount++;
    this.triggerMessage(msg);
  }

  private triggerMessage(msg: SocketMessage) {
    for (const cb of this.onMessageCallbacks) {
      cb(msg);
    }
  }

  private triggerStatusChange(status: SocketStatus) {
    for (const cb of this.onStatusChangeCallbacks) {
      cb(status);
    }
  }

  public disconnect() {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
    }
    if (this.socket) {
      this.socket.close();
    }
    this.status = 'disconnected';
    this.triggerStatusChange('disconnected');
  }
}
