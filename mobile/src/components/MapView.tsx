"""
MapView Component
Display current location and route on map
"""

import React, { useEffect, useState } from 'react';
import {
  View,
  StyleSheet,
} from 'react-native';
import MapView, { Marker, Polyline } from 'react-native-maps';


export const MapViewComponent = ({ 
  currentLocation,
  route,
  destination,
  onRegionChange,
}: any) => {
  const [region, setRegion] = useState({
    latitude: currentLocation?.latitude || 1.3521,
    longitude: currentLocation?.longitude || 103.8198,
    latitudeDelta: 0.05,
    longitudeDelta: 0.05,
  });

  useEffect(() => {
    if (currentLocation) {
      setRegion({
        ...region,
        latitude: currentLocation.latitude,
        longitude: currentLocation.longitude,
      });
    }
  }, [currentLocation]);

  return (
    <MapView
      style={styles.map}
      region={region}
      onRegionChange={(newRegion) => {
        setRegion(newRegion);
        onRegionChange?.(newRegion);
      }}
      showsUserLocation={true}
      followsUserLocation={true}
    >
      {/* Route polyline */}
      {route && route.length > 0 && (
        <Polyline
          coordinates={route}
          strokeColor="#667eea"
          strokeWidth={3}
          lineDashPattern={[5]}
        />
      )}

      {/* Current location marker */}
      {currentLocation && (
        <Marker
          coordinate={{
            latitude: currentLocation.latitude,
            longitude: currentLocation.longitude,
          }}
          title="Your Location"
          pinColor="blue"
        />
      )}

      {/* Destination marker */}
      {destination && (
        <Marker
          coordinate={{
            latitude: destination.latitude,
            longitude: destination.longitude,
          }}
          title="Destination"
          pinColor="red"
        />
      )}
    </MapView>
  );
};

const styles = StyleSheet.create({
  map: {
    flex: 1,
  },
});
