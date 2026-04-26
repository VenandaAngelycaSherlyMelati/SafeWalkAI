"""
useLocation Hook
Custom hook for location tracking
"""

import { useState, useEffect } from 'react';
import * as Location from 'expo-location';


export const useLocation = () => {
  const [location, setLocation] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    startLocationTracking();
  }, []);

  const startLocationTracking = async () => {
    try {
      // Request permissions
      const { status } = await Location.requestForegroundPermissionsAsync();
      
      if (status !== 'granted') {
        setError('Location permission denied');
        setIsLoading(false);
        return;
      }

      // Start watching location
      const subscription = await Location.watchPositionAsync(
        {
          accuracy: Location.Accuracy.High,
          timeInterval: 5000,  // Update every 5 seconds
          distanceInterval: 10, // Or 10 meters
        },
        (loc) => {
          setLocation({
            latitude: loc.coords.latitude,
            longitude: loc.coords.longitude,
            accuracy: loc.coords.accuracy,
            timestamp: new Date(),
          });
          setIsLoading(false);
        }
      );

      return () => {
        subscription.remove();
      };
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
      setIsLoading(false);
    }
  };

  return { location, error, isLoading };
};
