import React, { useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TextInput,
  TouchableOpacity,
  KeyboardAvoidingView,
  Platform,
  ScrollView,
  Alert,
} from 'react-native';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Picker } from '@react-native-picker/picker';
import { authAPI } from '../../services/api';
import { useAuthStore } from '../../store/authStore';

const CATEGORIES = [
  'Grocery',
  'Dairy',
  'Pharmacy',
  'Vegetables/Fruits',
  'Bakery',
  'Others',
];

export default function RegisterScreen() {
  const router = useRouter();
  const { mobile } = useLocalSearchParams();
  const [loading, setLoading] = useState(false);
  const { setToken, setRetailer } = useAuthStore();
  
  const [formData, setFormData] = useState({
    shop_name: '',
    category: 'Grocery',
    address: '',
    whatsapp: mobile as string,
    opening_time: '09:00',
    closing_time: '21:00',
  });

  const handleRegister = async () => {
    if (!formData.shop_name.trim()) {
      Alert.alert('Error', 'Please enter shop name');
      return;
    }
    if (!formData.address.trim()) {
      Alert.alert('Error', 'Please enter shop address');
      return;
    }

    setLoading(true);
    try {
      const response = await authAPI.register({
        ...formData,
        mobile: mobile as string,
      });
      
      await setToken(response.data.token);
      setRetailer(response.data.retailer);
      
      // Go to initial products setup
      router.replace('/onboarding/initial-products');
    } catch (error: any) {
      Alert.alert('Error', error.response?.data?.detail || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <KeyboardAvoidingView
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
        style={styles.keyboardView}
      >
        <ScrollView contentContainerStyle={styles.scrollContent}>
          <Text style={styles.title}>Setup Your Shop</Text>
          <Text style={styles.subtitle}>Tell us about your business</Text>

          <View style={styles.form}>
            <Text style={styles.label}>Shop Name *</Text>
            <TextInput
              style={styles.input}
              placeholder="Enter shop name"
              value={formData.shop_name}
              onChangeText={(text) => setFormData({ ...formData, shop_name: text })}
            />

            <Text style={styles.label}>Category *</Text>
            <View style={styles.pickerContainer}>
              <Picker
                selectedValue={formData.category}
                onValueChange={(value) => setFormData({ ...formData, category: value })}
                style={styles.picker}
              >
                {CATEGORIES.map((cat) => (
                  <Picker.Item key={cat} label={cat} value={cat} />
                ))}
              </Picker>
            </View>

            <Text style={styles.label}>Shop Address *</Text>
            <TextInput
              style={[styles.input, styles.textArea]}
              placeholder="Enter complete address"
              multiline
              numberOfLines={3}
              value={formData.address}
              onChangeText={(text) => setFormData({ ...formData, address: text })}
            />

            <Text style={styles.label}>WhatsApp Number</Text>
            <TextInput
              style={styles.input}
              placeholder="WhatsApp number"
              keyboardType="phone-pad"
              maxLength={10}
              value={formData.whatsapp}
              onChangeText={(text) => setFormData({ ...formData, whatsapp: text })}
            />

            <View style={styles.row}>
              <View style={styles.halfWidth}>
                <Text style={styles.label}>Opening Time</Text>
                <TextInput
                  style={styles.input}
                  placeholder="09:00"
                  value={formData.opening_time}
                  onChangeText={(text) => setFormData({ ...formData, opening_time: text })}
                />
              </View>
              <View style={styles.halfWidth}>
                <Text style={styles.label}>Closing Time</Text>
                <TextInput
                  style={styles.input}
                  placeholder="21:00"
                  value={formData.closing_time}
                  onChangeText={(text) => setFormData({ ...formData, closing_time: text })}
                />
              </View>
            </View>

            <TouchableOpacity
              style={[styles.button, loading && styles.buttonDisabled]}
              onPress={handleRegister}
              disabled={loading}
            >
              <Text style={styles.buttonText}>
                {loading ? 'Creating...' : 'Continue'}
              </Text>
            </TouchableOpacity>
          </View>
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  keyboardView: {
    flex: 1,
  },
  scrollContent: {
    padding: 24,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 8,
    marginTop: 20,
  },
  subtitle: {
    fontSize: 16,
    color: '#666',
    marginBottom: 32,
  },
  form: {
    flex: 1,
  },
  label: {
    fontSize: 16,
    fontWeight: '600',
    color: '#333',
    marginBottom: 8,
    marginTop: 8,
  },
  input: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 14,
    fontSize: 16,
    marginBottom: 16,
  },
  textArea: {
    height: 80,
    textAlignVertical: 'top',
  },
  pickerContainer: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    marginBottom: 16,
    overflow: 'hidden',
  },
  picker: {
    height: 50,
  },
  row: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  halfWidth: {
    width: '48%',
  },
  button: {
    backgroundColor: '#4CAF50',
    borderRadius: 12,
    padding: 18,
    alignItems: 'center',
    marginTop: 24,
    marginBottom: 32,
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  buttonText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: 'bold',
  },
});
