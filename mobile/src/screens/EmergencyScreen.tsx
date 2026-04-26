"""
Emergency Screen Component
Quick emergency response interface
"""

import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  Alert,
  Vibration,
} from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import MaterialCommunityIcons from 'react-native-vector-icons/MaterialCommunityIcons';
import * as Location from 'expo-location';


export const EmergencyScreen = ({ navigation }: any) => {
  const [location, setLocation] = useState<any>(null);
  const [countdown, setCountdown] = useState(5);
  const [emergencyTriggered, setEmergencyTriggered] = useState(false);

  useEffect(() => {
    getLocation();
    // Haptic feedback
    Vibration.vibrate([0, 100, 100, 100], false);
  }, []);

  const getLocation = async () => {
    try {
      const loc = await Location.getCurrentPositionAsync({
        accuracy: Location.Accuracy.Highest,
      });
      setLocation(loc.coords);
    } catch (error) {
      console.error('Failed to get location:', error);
    }
  };

  useEffect(() => {
    if (emergencyTriggered && countdown > 0) {
      const timer = setTimeout(() => {
        setCountdown(countdown - 1);
      }, 1000);
      return () => clearTimeout(timer);
    }

    if (countdown === 0 && emergencyTriggered) {
      // Actually trigger emergency
      triggerEmergency();
    }
  }, [countdown, emergencyTriggered]);

  const handleEmergencyConfirm = () => {
    setEmergencyTriggered(true);
    Vibration.vibrate([0, 200, 100, 200], false);
  };

  const handleCancel = () => {
    Alert.alert(
      'Cancel Emergency?',
      'Are you sure you want to cancel the emergency alert?',
      [
        {
          text: 'No',
          style: 'cancel',
        },
        {
          text: 'Yes',
          onPress: () => {
            setEmergencyTriggered(false);
            setCountdown(5);
            navigation.navigate('Home');
          },
          style: 'destructive',
        },
      ]
    );
  };

  const triggerEmergency = async () => {
    try {
      // Send emergency alert to backend
      const response = await fetch('http://your-backend/api/emergency/trigger', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          user_id: 'user123',
          latitude: location?.latitude,
          longitude: location?.longitude,
          emergency_type: 'sos',
        }),
      });

      if (response.ok) {
        Alert.alert(
          '🚨 Emergency Alert Sent!',
          'Your family and emergency services have been notified.\n\n📞 Emergency services are on the way.\n📱 Stay on the phone if they call.',
          [
            {
              text: 'OK',
              onPress: () => navigation.navigate('Home'),
            },
          ]
        );
        Vibration.vibrate([0, 100, 100, 100, 100, 100], false);
      } else {
        Alert.alert('Error', 'Failed to send emergency alert');
      }
    } catch (error) {
      console.error('Emergency trigger failed:', error);
      Alert.alert('Error', 'Failed to send emergency alert');
    }
  };

  return (
    <View style={styles.container}>
      {!emergencyTriggered ? (
        <>
          {/* Warning Header */}
          <LinearGradient
            colors={['#ef4444', '#dc2626']}
            start={{ x: 0, y: 0 }}
            end={{ x: 1, y: 1 }}
            style={styles.warningHeader}
          >
            <MaterialCommunityIcons name="alert-circle" size={80} color="white" />
            <Text style={styles.warningTitle}>EMERGENCY MODE</Text>
            <Text style={styles.warningSubtitle}>
              This will send alerts to emergency services and your family
            </Text>
          </LinearGradient>

          {/* Location Info */}
          <View style={styles.locationCard}>
            <MaterialCommunityIcons name="map-marker" size={24} color="#667eea" />
            <Text style={styles.locationLabel}>Your Location</Text>
            {location ? (
              <Text style={styles.locationValue}>
                {location.latitude.toFixed(4)}, {location.longitude.toFixed(4)}
              </Text>
            ) : (
              <Text style={styles.locationValue}>Getting location...</Text>
            )}
          </View>

          {/* Alert Details */}
          <View style={styles.detailsCard}>
            <View style={styles.detailRow}>
              <MaterialCommunityIcons name="phone" size={20} color="#10b981" />
              <View style={styles.detailContent}>
                <Text style={styles.detailLabel}>Call to 112</Text>
                <Text style={styles.detailValue}>Auto-call emergency services</Text>
              </View>
            </View>

            <View style={styles.divider} />

            <View style={styles.detailRow}>
              <MaterialCommunityIcons name="email" size={20} color="#667eea" />
              <View style={styles.detailContent}>
                <Text style={styles.detailLabel}>SMS Alert</Text>
                <Text style={styles.detailValue}>Sent to emergency contacts</Text>
              </View>
            </View>

            <View style={styles.divider} />

            <View style={styles.detailRow}>
              <MaterialCommunityIcons name="bell" size={20} color="#f59e0b" />
              <View style={styles.detailContent}>
                <Text style={styles.detailLabel}>Family Notification</Text>
                <Text style={styles.detailValue}>Push notification to family</Text>
              </View>
            </View>
          </View>

          {/* Buttons */}
          <View style={styles.buttonsContainer}>
            <TouchableOpacity
              style={styles.cancelButton}
              onPress={handleCancel}
            >
              <MaterialCommunityIcons name="close" size={24} color="white" />
              <Text style={styles.cancelButtonText}>Cancel</Text>
            </TouchableOpacity>

            <TouchableOpacity
              style={styles.confirmButton}
              onPress={handleEmergencyConfirm}
            >
              <MaterialCommunityIcons name="alert-circle" size={24} color="white" />
              <Text style={styles.confirmButtonText}>TRIGGER EMERGENCY</Text>
            </TouchableOpacity>
          </View>
        </>
      ) : (
        <>
          {/* Triggered State */}
          <LinearGradient
            colors={['#ef4444', '#dc2626']}
            start={{ x: 0, y: 0 }}
            end={{ x: 1, y: 1 }}
            style={styles.triggeredContainer}
          >
            <MaterialCommunityIcons
              name="check-circle"
              size={100}
              color="white"
              style={styles.checkIcon}
            />
            <Text style={styles.triggeredTitle}>Emergency Alert Sent!</Text>
            <Text style={styles.triggeredSubtitle}>
              Sending alerts to emergency services...
            </Text>

            {/* Countdown */}
            <View style={styles.countdownContainer}>
              <Text style={styles.countdownText}>{countdown}s</Text>
            </View>

            {/* Status Messages */}
            <View style={styles.statusMessages}>
              <Text style={styles.statusMessage}>
                ✓ Family notified
              </Text>
              <Text style={styles.statusMessage}>
                ✓ Emergency services alerted
              </Text>
              <Text style={styles.statusMessage}>
                ✓ Location shared
              </Text>
            </View>
          </LinearGradient>

          {/* Cancel Emergency Button */}
          <View style={styles.triggeredButtonsContainer}>
            <TouchableOpacity
              style={styles.stopButton}
              onPress={handleCancel}
            >
              <MaterialCommunityIcons name="close" size={20} color="white" />
              <Text style={styles.stopButtonText}>Cancel Emergency</Text>
            </TouchableOpacity>
          </View>
        </>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f9fafb',
  },
  warningHeader: {
    alignItems: 'center',
    paddingVertical: 40,
    paddingHorizontal: 20,
  },
  warningTitle: {
    fontSize: 32,
    fontWeight: 'bold',
    color: 'white',
    marginTop: 20,
  },
  warningSubtitle: {
    fontSize: 16,
    color: 'rgba(255,255,255,0.9)',
    marginTop: 10,
    textAlign: 'center',
  },
  locationCard: {
    margin: 20,
    backgroundColor: 'white',
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
  },
  locationLabel: {
    fontSize: 12,
    color: '#6b7280',
    marginTop: 8,
  },
  locationValue: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1f2937',
    marginTop: 4,
  },
  detailsCard: {
    marginHorizontal: 20,
    marginVertical: 10,
    backgroundColor: 'white',
    borderRadius: 12,
    padding: 16,
  },
  detailRow: {
    flexDirection: 'row',
    alignItems: 'flex-start',
  },
  detailContent: {
    marginLeft: 12,
    flex: 1,
  },
  detailLabel: {
    fontSize: 14,
    fontWeight: '600',
    color: '#1f2937',
  },
  detailValue: {
    fontSize: 12,
    color: '#6b7280',
    marginTop: 2,
  },
  divider: {
    height: 1,
    backgroundColor: '#e5e7eb',
    marginVertical: 12,
  },
  buttonsContainer: {
    flexDirection: 'row',
    padding: 20,
    gap: 10,
  },
  cancelButton: {
    flex: 1,
    flexDirection: 'row',
    backgroundColor: '#6b7280',
    paddingVertical: 14,
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  cancelButtonText: {
    color: 'white',
    fontWeight: '600',
    fontSize: 14,
  },
  confirmButton: {
    flex: 1,
    flexDirection: 'row',
    backgroundColor: '#ef4444',
    paddingVertical: 14,
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  confirmButtonText: {
    color: 'white',
    fontWeight: 'bold',
    fontSize: 14,
  },
  triggeredContainer: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 20,
  },
  checkIcon: {
    marginBottom: 20,
  },
  triggeredTitle: {
    fontSize: 28,
    fontWeight: 'bold',
    color: 'white',
    marginBottom: 10,
  },
  triggeredSubtitle: {
    fontSize: 14,
    color: 'rgba(255,255,255,0.9)',
    marginBottom: 40,
  },
  countdownContainer: {
    width: 120,
    height: 120,
    borderRadius: 60,
    backgroundColor: 'rgba(255,255,255,0.3)',
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 40,
  },
  countdownText: {
    fontSize: 48,
    fontWeight: 'bold',
    color: 'white',
  },
  statusMessages: {
    alignItems: 'center',
  },
  statusMessage: {
    fontSize: 14,
    color: 'rgba(255,255,255,0.95)',
    marginVertical: 6,
  },
  triggeredButtonsContainer: {
    padding: 20,
  },
  stopButton: {
    flexDirection: 'row',
    backgroundColor: '#6b7280',
    paddingVertical: 14,
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  stopButtonText: {
    color: 'white',
    fontWeight: '600',
    fontSize: 14,
  },
});
