"""
Journey Screen Component
Track active journey with real-time location and risk assessment
"""

import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  Alert,
  ActivityIndicator,
} from 'react-native';
import MapView, { Marker, Polyline } from 'react-native-maps';
import MaterialCommunityIcons from 'react-native-vector-icons/MaterialCommunityIcons';
import { useLocation } from '../hooks/useLocation';
import { useWebSocket } from '../hooks/useWebSocket';


export const JourneyScreen = ({ navigation, route }: any) => {
  const [journeyActive, setJourneyActive] = useState(!route?.params?.endJourney);
  const [duration, setDuration] = useState(0);
  const [distance, setDistance] = useState(0);
  const [riskScore, setRiskScore] = useState(0.3);
  const [mapRegion, setMapRegion] = useState({
    latitude: 1.3521,
    longitude: 103.8198,
    latitudeDelta: 0.05,
    longitudeDelta: 0.05,
  });
  
  const { location } = useLocation();
  const { wsConnected, sendLocation } = useWebSocket('user123');
  const [locationHistory, setLocationHistory] = useState<any[]>([]);

  useEffect(() => {
    if (journeyActive) {
      const timer = setInterval(() => {
        setDuration(prev => prev + 1);
      }, 1000);
      return () => clearInterval(timer);
    }
  }, [journeyActive]);

  useEffect(() => {
    if (location && journeyActive) {
      // Update map region
      setMapRegion({
        ...mapRegion,
        latitude: location.latitude,
        longitude: location.longitude,
      });

      // Add to location history
      setLocationHistory(prev => [...prev, location]);

      // Send location via WebSocket
      sendLocation({
        latitude: location.latitude,
        longitude: location.longitude,
        accuracy: location.accuracy || 10,
      });

      // Update distance (simplified)
      setDistance(prev => prev + 0.001);
    }
  }, [location, journeyActive]);

  const handleEndJourney = () => {
    Alert.alert(
      'End Journey?',
      'Are you sure you want to end this journey?',
      [
        {
          text: 'Cancel',
          style: 'cancel',
        },
        {
          text: 'End Journey',
          onPress: () => {
            setJourneyActive(false);
            // Save journey data
            navigation.navigate('Home');
          },
          style: 'destructive',
        },
      ]
    );
  };

  const formatDuration = (seconds: number) => {
    const hrs = Math.floor(seconds / 3600);
    const mins = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    return `${hrs.toString().padStart(2, '0')}:${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  const getRiskColor = (score: number) => {
    if (score < 0.3) return '#10b981';      // Green
    if (score < 0.5) return '#f59e0b';      // Amber
    if (score < 0.72) return '#ef6b3b';     // Orange
    return '#ef4444';                       // Red
  };

  return (
    <View style={styles.container}>
      {/* Map */}
      <MapView
        style={styles.map}
        region={mapRegion}
        onRegionChange={setMapRegion}
        showsUserLocation={true}
      >
        {locationHistory.length > 0 && (
          <>
            {/* Journey polyline */}
            <Polyline
              coordinates={locationHistory.map(loc => ({
                latitude: loc.latitude,
                longitude: loc.longitude,
              }))}
              strokeColor="#667eea"
              strokeWidth={3}
            />
            
            {/* Markers */}
            <Marker
              coordinate={locationHistory[0]}
              title="Start"
              pinColor="green"
            />
            <Marker
              coordinate={locationHistory[locationHistory.length - 1]}
              title="Current Location"
              pinColor="blue"
            />
          </>
        )}
      </MapView>

      {/* Status Bar */}
      <View style={styles.statusBar}>
        <View style={styles.statusItem}>
          <MaterialCommunityIcons name="clock" size={20} color="#667eea" />
          <Text style={styles.statusLabel}>Duration</Text>
          <Text style={styles.statusValue}>{formatDuration(duration)}</Text>
        </View>

        <View style={styles.statusItem}>
          <MaterialCommunityIcons name="map-distance" size={20} color="#667eea" />
          <Text style={styles.statusLabel}>Distance</Text>
          <Text style={styles.statusValue}>{distance.toFixed(2)} km</Text>
        </View>

        <View style={styles.statusItem}>
          <MaterialCommunityIcons name="alert" size={20} color={getRiskColor(riskScore)} />
          <Text style={styles.statusLabel}>Risk Score</Text>
          <Text style={[styles.statusValue, { color: getRiskColor(riskScore) }]}>
            {(riskScore * 100).toFixed(0)}
          </Text>
        </View>
      </View>

      {/* Connection Status */}
      {!wsConnected && (
        <View style={styles.connectionWarning}>
          <MaterialCommunityIcons name="wifi-off" size={16} color="#ef4444" />
          <Text style={styles.connectionText}>Connecting to server...</Text>
        </View>
      )}

      {/* Controls */}
      {journeyActive && (
        <View style={styles.controls}>
          <TouchableOpacity
            style={[styles.button, styles.pauseButton]}
            onPress={() => setJourneyActive(false)}
          >
            <MaterialCommunityIcons name="pause" size={20} color="white" />
            <Text style={styles.buttonText}>Pause</Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={[styles.button, styles.endButton]}
            onPress={handleEndJourney}
          >
            <MaterialCommunityIcons name="stop" size={20} color="white" />
            <Text style={styles.buttonText}>End</Text>
          </TouchableOpacity>
        </View>
      )}

      {!journeyActive && (
        <View style={styles.controls}>
          <TouchableOpacity
            style={[styles.button, styles.resumeButton]}
            onPress={() => setJourneyActive(true)}
          >
            <MaterialCommunityIcons name="play" size={20} color="white" />
            <Text style={styles.buttonText}>Resume</Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={[styles.button, styles.endButton]}
            onPress={handleEndJourney}
          >
            <MaterialCommunityIcons name="close" size={20} color="white" />
            <Text style={styles.buttonText}>Exit</Text>
          </TouchableOpacity>
        </View>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: 'white',
  },
  map: {
    flex: 1,
  },
  statusBar: {
    flexDirection: 'row',
    backgroundColor: 'white',
    paddingVertical: 12,
    paddingHorizontal: 10,
    borderTopWidth: 1,
    borderTopColor: '#e5e7eb',
  },
  statusItem: {
    flex: 1,
    alignItems: 'center',
  },
  statusLabel: {
    fontSize: 10,
    color: '#6b7280',
    marginTop: 3,
  },
  statusValue: {
    fontSize: 13,
    fontWeight: 'bold',
    color: '#1f2937',
    marginTop: 2,
  },
  connectionWarning: {
    flexDirection: 'row',
    backgroundColor: '#fef2f2',
    padding: 10,
    alignItems: 'center',
    justifyContent: 'center',
  },
  connectionText: {
    color: '#ef4444',
    marginLeft: 8,
    fontSize: 12,
  },
  controls: {
    flexDirection: 'row',
    padding: 15,
    gap: 10,
  },
  button: {
    flex: 1,
    flexDirection: 'row',
    paddingVertical: 12,
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
  },
  pauseButton: {
    backgroundColor: '#f59e0b',
  },
  resumeButton: {
    backgroundColor: '#10b981',
  },
  endButton: {
    backgroundColor: '#ef4444',
  },
  buttonText: {
    color: 'white',
    fontWeight: '600',
    marginLeft: 6,
    fontSize: 14,
  },
});
