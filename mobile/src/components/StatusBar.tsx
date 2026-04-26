"""
StatusBar Component
Display current safety status and metrics
"""

import React from 'react';
import {
  View,
  Text,
  StyleSheet,
} from 'react-native';
import MaterialCommunityIcons from 'react-native-vector-icons/MaterialCommunityIcons';


export const StatusBar = ({
  riskScore = 0.3,
  duration = 0,
  distance = 0,
}: any) => {
  const getRiskStatus = (score: number) => {
    if (score < 0.3) return { label: 'SAFE', color: '#10b981', icon: 'shield-check' };
    if (score < 0.5) return { label: 'CAUTION', color: '#f59e0b', icon: 'alert' };
    if (score < 0.72) return { label: 'WARNING', color: '#ef6b3b', icon: 'alert-circle' };
    return { label: 'DANGER', color: '#ef4444', icon: 'alert' };
  };

  const status = getRiskStatus(riskScore);
  const durationMinutes = Math.floor(duration / 60);
  const durationSeconds = duration % 60;

  return (
    <View style={styles.container}>
      {/* Risk Status */}
      <View style={styles.statusItem}>
        <View style={[styles.statusIcon, { backgroundColor: status.color }]}>
          <MaterialCommunityIcons
            name={status.icon}
            size={20}
            color="white"
          />
        </View>
        <View style={styles.statusContent}>
          <Text style={styles.statusLabel}>{status.label}</Text>
          <Text style={[styles.statusValue, { color: status.color }]}>
            {(riskScore * 100).toFixed(0)}%
          </Text>
        </View>
      </View>

      {/* Duration */}
      <View style={styles.statusItem}>
        <MaterialCommunityIcons name="clock" size={24} color="#667eea" />
        <View style={styles.statusContent}>
          <Text style={styles.statusLabel}>Duration</Text>
          <Text style={styles.statusValue}>
            {durationMinutes}:{durationSeconds.toString().padStart(2, '0')}
          </Text>
        </View>
      </View>

      {/* Distance */}
      <View style={styles.statusItem}>
        <MaterialCommunityIcons name="map-distance" size={24} color="#667eea" />
        <View style={styles.statusContent}>
          <Text style={styles.statusLabel}>Distance</Text>
          <Text style={styles.statusValue}>{distance.toFixed(2)} km</Text>
        </View>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    backgroundColor: 'white',
    paddingVertical: 12,
    paddingHorizontal: 10,
    justifyContent: 'space-around',
    borderTopWidth: 1,
    borderTopColor: '#e5e7eb',
  },
  statusItem: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  statusIcon: {
    width: 40,
    height: 40,
    borderRadius: 20,
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 10,
  },
  statusContent: {
    flex: 1,
  },
  statusLabel: {
    fontSize: 11,
    color: '#6b7280',
    marginBottom: 2,
  },
  statusValue: {
    fontSize: 13,
    fontWeight: 'bold',
    color: '#1f2937',
  },
});
