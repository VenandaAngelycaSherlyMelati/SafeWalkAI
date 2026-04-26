"""
SOS Button Component
Quick access emergency button
"""

import React from 'react';
import {
  TouchableOpacity,
  StyleSheet,
  Alert,
  Vibration,
} from 'react-native';
import MaterialCommunityIcons from 'react-native-vector-icons/MaterialCommunityIcons';


export const SOSButton = ({ onPress, disabled = false }: any) => {
  const handlePress = () => {
    Vibration.vibrate(100);
    Alert.alert(
      'Emergency SOS',
      'Tap CONFIRM to send emergency alert',
      [
        {
          text: 'Cancel',
          style: 'cancel',
        },
        {
          text: 'CONFIRM',
          onPress: () => {
            Vibration.vibrate([0, 200, 100, 200]);
            onPress?.();
          },
          style: 'destructive',
        },
      ]
    );
  };

  return (
    <TouchableOpacity
      style={[styles.sosButton, disabled && styles.disabled]}
      onPress={handlePress}
      disabled={disabled}
    >
      <MaterialCommunityIcons
        name="alert-circle"
        size={32}
        color="white"
      />
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  sosButton: {
    width: 70,
    height: 70,
    borderRadius: 35,
    backgroundColor: '#ef4444',
    alignItems: 'center',
    justifyContent: 'center',
    shadowColor: '#ef4444',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 8,
  },
  disabled: {
    backgroundColor: '#d1d5db',
    shadowOpacity: 0.1,
  },
});
