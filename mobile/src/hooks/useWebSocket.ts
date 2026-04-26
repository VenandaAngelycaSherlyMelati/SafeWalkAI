"""
useWebSocket Hook
Custom hook for WebSocket connection
"""

import { useState, useEffect, useCallback } from 'react';
import { WebSocketService } from '../services/websocket';
import { apiService } from '../services/api';


export const useWebSocket = (userId: string) => {
  const [ws, setWs] = useState<WebSocketService | null>(null);
  const [wsConnected, setWsConnected] = useState(false);
  const [messages, setMessages] = useState<any[]>([]);

  useEffect(() => {
    const wsService = new WebSocketService(
      apiService.getApiUrl(),
      userId
    );

    wsService.connect(
      (data) => {
        console.log('📨 Received:', data);
        setMessages((prev) => [...prev, data]);
      },
      (error) => {
        console.error('❌ WebSocket error:', error);
        setWsConnected(false);
      }
    ).then(() => {
      setWsConnected(true);
      setWs(wsService);
    }).catch((error) => {
      console.error('Failed to connect WebSocket:', error);
      setWsConnected(false);
    });

    return () => {
      wsService.close();
    };
  }, [userId]);

  const sendLocation = useCallback((locationData: any) => {
    if (ws && wsConnected) {
      ws.send(locationData);
    }
  }, [ws, wsConnected]);

  return {
    wsConnected,
    messages,
    sendLocation,
  };
};
