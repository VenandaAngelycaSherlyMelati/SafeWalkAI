"""
Audio Service
Microphone capture and audio processing
"""

import * as Speech from 'expo-speech';
import * as Permissions from 'expo-permissions';


export class AudioService {
  private isRecording = false;
  private audioBuffer: number[] = [];

  async requestMicrophonePermission(): Promise<boolean> {
    try {
      const { status } = await Permissions.askAsync(Permissions.AUDIO);
      return status === 'granted';
    } catch (error) {
      console.error('Failed to request microphone permission:', error);
      return false;
    }
  }

  async startRecording(): Promise<boolean> {
    try {
      const hasPermission = await this.requestMicrophonePermission();
      if (!hasPermission) {
        console.error('Microphone permission not granted');
        return false;
      }

      this.isRecording = true;
      this.audioBuffer = [];
      
      // In production, use react-native-audio-recorder-player
      // or similar library for actual audio capture
      console.log('Audio recording started');
      
      return true;
    } catch (error) {
      console.error('Failed to start recording:', error);
      return false;
    }
  }

  async stopRecording(): Promise<Uint8Array | null> {
    try {
      this.isRecording = false;
      
      if (this.audioBuffer.length === 0) {
        return null;
      }

      // Convert audio buffer to bytes
      const audioData = new Uint8Array(this.audioBuffer);
      return audioData;
    } catch (error) {
      console.error('Failed to stop recording:', error);
      return null;
    }
  }

  async speakAlert(message: string) {
    try {
      await Speech.speak(message, {
        language: 'en',
        pitch: 1.0,
        rate: 1.0,
      });
    } catch (error) {
      console.error('Failed to speak alert:', error);
    }
  }

  isCurrentlyRecording(): boolean {
    return this.isRecording;
  }
}

export const audioService = new AudioService();
