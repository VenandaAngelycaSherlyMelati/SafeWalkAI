"""
Home Screen Component
Main dashboard for user
"""

import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  Alert,
} from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import MaterialCommunityIcons from 'react-native-vector-icons/MaterialCommunityIcons';
import { useLocation } from '../hooks/useLocation';
import AsyncStorage from '@react-native-async-storage/async-storage';


export const HomeScreen = ({ navigation }: any) => {
  const [user, setUser] = useState<any>(null);
  const [activeJourney, setActiveJourney] = useState<any>(null);
  const { location } = useLocation();

  useEffect(() => {
    loadUserData();
    checkActiveJourney();
  }, []);

  const loadUserData = async () => {
    try {
      const userData = await AsyncStorage.getItem('user');
      if (userData) {
        setUser(JSON.parse(userData));
      }
    } catch (error) {
      console.error('Failed to load user data:', error);
    }
  };

  const checkActiveJourney = async () => {
    try {
      const journeyData = await AsyncStorage.getItem('activeJourney');
      if (journeyData) {
        setActiveJourney(JSON.parse(journeyData));
      }
    } catch (error) {
      console.error('Failed to check active journey:', error);
    }
  };

  const handleStartJourney = () => {
    navigation.navigate('Journey');
  };

  const handleEmergency = () => {
    Alert.alert(
      'Confirm Emergency',
      'This will trigger emergency alerts to your family and emergency services',
      [
        {
          text: 'Cancel',
          onPress: () => {},
          style: 'cancel',
        },
        {
          text: 'CONFIRM',
          onPress: () => navigation.navigate('Emergency'),
          style: 'destructive',
        },
      ]
    );
  };

  return (
    <ScrollView style={styles.container}>
      {/* Header */}
      <LinearGradient
        colors={['#667eea', '#764ba2']}
        start={{ x: 0, y: 0 }}
        end={{ x: 1, y: 1 }}
        style={styles.header}
      >
        <Text style={styles.greeting}>
          👋 Welcome back, {user?.name || 'User'}!
        </Text>
        <Text style={styles.subHeading}>Stay Safe Tonight</Text>
      </LinearGradient>

      {/* Status Card */}
      <View style={styles.statusCard}>
        <View style={styles.statusRow}>
          <View style={styles.statusItem}>
            <MaterialCommunityIcons name="map-marker" size={24} color="#667eea" />
            <Text style={styles.statusLabel}>Current Location</Text>
            <Text style={styles.statusValue}>
              {location ? `${location.latitude.toFixed(4)}, ${location.longitude.toFixed(4)}` : 'Getting location...'}
            </Text>
          </View>
          <View style={styles.statusItem}>
            <MaterialCommunityIcons name="shield" size={24} color="#10b981" />
            <Text style={styles.statusLabel}>Safety Status</Text>
            <Text style={styles.statusValue}>SAFE</Text>
          </View>
        </View>
      </View>

      {/* Active Journey */}
      {activeJourney && (
        <View style={styles.journeyCard}>
          <View style={styles.journeyHeader}>
            <MaterialCommunityIcons name="route" size={20} color="#667eea" />
            <Text style={styles.journeyTitle}>Active Journey</Text>
          </View>
          <View style={styles.journeyContent}>
            <Text style={styles.journeyText}>Duration: {activeJourney.duration || '00:00'}</Text>
            <Text style={styles.journeyText}>Distance: {activeJourney.distance || '0'} km</Text>
            <TouchableOpacity
              style={styles.endButton}
              onPress={() => navigation.navigate('Journey', { endJourney: true })}
            >
              <Text style={styles.endButtonText}>End Journey</Text>
            </TouchableOpacity>
          </View>
        </View>
      )}

      {/* Quick Actions */}
      <View style={styles.actionsContainer}>
        <Text style={styles.sectionTitle}>Quick Actions</Text>

        <TouchableOpacity
          style={styles.primaryButton}
          onPress={handleStartJourney}
        >
          <MaterialCommunityIcons name="play-circle" size={24} color="white" />
          <Text style={styles.primaryButtonText}>
            {activeJourney ? 'View Journey' : 'Start Journey'}
          </Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={styles.secondaryButton}
          onPress={() => navigation.navigate('Profile')}
        >
          <MaterialCommunityIcons name="account" size={24} color="#667eea" />
          <Text style={styles.secondaryButtonText}>Edit Profile</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={styles.secondaryButton}
          onPress={() => navigation.navigate('Family')}
        >
          <MaterialCommunityIcons name="account-multiple" size={24} color="#667eea" />
          <Text style={styles.secondaryButtonText}>Manage Family</Text>
        </TouchableOpacity>
      </View>

      {/* Emergency Button */}
      <View style={styles.emergencyContainer}>
        <TouchableOpacity
          style={styles.emergencyButton}
          onPress={handleEmergency}
        >
          <MaterialCommunityIcons name="alert-circle" size={40} color="white" />
          <Text style={styles.emergencyButtonText}>EMERGENCY</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f9fafb',
  },
  header: {
    padding: 20,
    paddingTop: 40,
  },
  greeting: {
    fontSize: 24,
    fontWeight: 'bold',
    color: 'white',
  },
  subHeading: {
    fontSize: 14,
    color: 'rgba(255,255,255,0.9)',
    marginTop: 5,
  },
  statusCard: {
    margin: 15,
    backgroundColor: 'white',
    borderRadius: 12,
    padding: 15,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  statusRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  statusItem: {
    flex: 1,
    alignItems: 'center',
  },
  statusLabel: {
    fontSize: 12,
    color: '#6b7280',
    marginTop: 5,
  },
  statusValue: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#1f2937',
    marginTop: 3,
  },
  journeyCard: {
    margin: 15,
    backgroundColor: '#eff6ff',
    borderRadius: 12,
    padding: 15,
    borderLeftWidth: 4,
    borderLeftColor: '#667eea',
  },
  journeyHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 10,
  },
  journeyTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#667eea',
    marginLeft: 8,
  },
  journeyContent: {
    marginTop: 10,
  },
  journeyText: {
    fontSize: 14,
    color: '#4b5563',
    marginVertical: 3,
  },
  endButton: {
    marginTop: 10,
    backgroundColor: '#667eea',
    paddingVertical: 8,
    borderRadius: 6,
  },
  endButtonText: {
    color: 'white',
    textAlign: 'center',
    fontWeight: '600',
  },
  actionsContainer: {
    margin: 15,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 10,
  },
  primaryButton: {
    flexDirection: 'row',
    backgroundColor: '#667eea',
    padding: 16,
    borderRadius: 12,
    alignItems: 'center',
    marginBottom: 10,
  },
  primaryButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
    marginLeft: 10,
    flex: 1,
  },
  secondaryButton: {
    flexDirection: 'row',
    backgroundColor: 'white',
    padding: 16,
    borderRadius: 12,
    alignItems: 'center',
    marginBottom: 10,
    borderWidth: 1,
    borderColor: '#e5e7eb',
  },
  secondaryButtonText: {
    color: '#667eea',
    fontSize: 16,
    fontWeight: '600',
    marginLeft: 10,
    flex: 1,
  },
  emergencyContainer: {
    margin: 15,
    marginBottom: 30,
  },
  emergencyButton: {
    backgroundColor: '#ef4444',
    paddingVertical: 20,
    borderRadius: 12,
    alignItems: 'center',
  },
  emergencyButtonText: {
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
    marginTop: 8,
  },
});
