"""
API Service
HTTP client for backend communication
"""

import axios, { AxiosInstance, AxiosError } from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';


const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

class ApiService {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Add request interceptor for auth
    this.client.interceptors.request.use(async (config) => {
      const token = await AsyncStorage.getItem('authToken');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    });

    // Add response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      async (error: AxiosError) => {
        if (error.response?.status === 401) {
          // Token expired or invalid
          await AsyncStorage.removeItem('authToken');
          // Navigate to login
        }
        return Promise.reject(error);
      }
    );
  }

  // Auth endpoints
  async register(email: string, password: string, name: string, phone: string) {
    const response = await this.client.post('/api/auth/register', {
      email,
      password,
      name,
      phone,
    });
    return response.data;
  }

  async login(email: string, password: string) {
    const response = await this.client.post('/api/auth/login', {
      email,
      password,
    });
    return response.data;
  }

  // Journey endpoints
  async startJourney(destinationLat: number, destinationLng: number) {
    const response = await this.client.post('/api/journey/start', {
      user_id: 'current_user', // Should come from auth context
      destination_lat: destinationLat,
      destination_lng: destinationLng,
    });
    return response.data;
  }

  async endJourney(journeyId: string) {
    const response = await this.client.post(`/api/journey/end/${journeyId}`);
    return response.data;
  }

  async getJourneyStats(journeyId: string) {
    const response = await this.client.get(`/api/journey/stats/${journeyId}`);
    return response.data;
  }

  // Emergency endpoints
  async triggerEmergency(latitude: number, longitude: number, emergencyType: string = 'sos') {
    const response = await this.client.post('/api/emergency/trigger', {
      user_id: 'current_user',
      latitude,
      longitude,
      emergency_type: emergencyType,
    });
    return response.data;
  }

  async cancelEmergency(userId: string) {
    const response = await this.client.post(`/api/emergency/cancel?user_id=${userId}`);
    return response.data;
  }

  // Location endpoints
  async getCurrentLocation(userId: string) {
    const response = await this.client.get(`/api/location/${userId}`);
    return response.data;
  }

  async subscribeToLocation(userId: string, familyMemberId: string) {
    const response = await this.client.post('/api/location/subscribe', null, {
      params: {
        user_id: userId,
        family_member_id: familyMemberId,
      },
    });
    return response.data;
  }

  getApiUrl() {
    return API_BASE_URL;
  }
}

export const apiService = new ApiService();
