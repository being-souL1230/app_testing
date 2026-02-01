import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  TextInput,
  Alert,
  Image,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import * as ImagePicker from 'expo-image-picker';
import { useAuthStore } from '../../store/authStore';
import { retailerAPI } from '../../services/api';

export default function AccountScreen() {
  const router = useRouter();
  const { retailer, setRetailer, logout } = useAuthStore();
  const [editMode, setEditMode] = useState(false);
  const [formData, setFormData] = useState({
    shop_name: '',
    address: '',
    whatsapp: '',
    opening_time: '',
    closing_time: '',
    shop_image: '',
    bank_account: '',
    ifsc_code: '',
    upi_id: '',
  });

  useEffect(() => {
    if (retailer) {
      setFormData({
        shop_name: retailer.shop_name || '',
        address: retailer.address || '',
        whatsapp: retailer.whatsapp || '',
        opening_time: retailer.opening_time || '',
        closing_time: retailer.closing_time || '',
        shop_image: retailer.shop_image || '',
        bank_account: retailer.bank_account || '',
        ifsc_code: retailer.ifsc_code || '',
        upi_id: retailer.upi_id || '',
      });
    }
  }, [retailer]);

  const pickImage = async () => {
    const result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ImagePicker.MediaTypeOptions.Images,
      allowsEditing: true,
      aspect: [1, 1],
      quality: 0.5,
      base64: true,
    });

    if (!result.canceled && result.assets[0].base64) {
      const base64Image = `data:image/jpeg;base64,${result.assets[0].base64}`;
      setFormData({ ...formData, shop_image: base64Image });
    }
  };

  const handleSave = async () => {
    try {
      const response = await retailerAPI.updateProfile(formData);
      setRetailer(response.data.retailer);
      setEditMode(false);
      Alert.alert('Success', 'Profile updated successfully!');
    } catch (error: any) {
      Alert.alert('Error', error.response?.data?.detail || 'Failed to update profile');
    }
  };

  const handleLogout = () => {
    Alert.alert(
      'Logout',
      'Are you sure you want to logout?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Logout',
          style: 'destructive',
          onPress: async () => {
            await logout();
            router.replace('/onboarding');
          },
        },
      ]
    );
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Account</Text>
        {!editMode ? (
          <TouchableOpacity onPress={() => setEditMode(true)}>
            <Ionicons name="create-outline" size={24} color="#4CAF50" />
          </TouchableOpacity>
        ) : (
          <TouchableOpacity onPress={handleSave}>
            <Text style={styles.saveText}>Save</Text>
          </TouchableOpacity>
        )}
      </View>

      <ScrollView contentContainerStyle={styles.scrollContent}>
        {/* Shop Image */}
        <TouchableOpacity
          style={styles.imageContainer}
          onPress={editMode ? pickImage : undefined}
          disabled={!editMode}
        >
          {formData.shop_image ? (
            <Image source={{ uri: formData.shop_image }} style={styles.shopImage} />
          ) : (
            <View style={styles.imagePlaceholder}>
              <Ionicons name="storefront" size={48} color="#999" />
            </View>
          )}
          {editMode && (
            <View style={styles.editBadge}>
              <Ionicons name="camera" size={20} color="#fff" />
            </View>
          )}
        </TouchableOpacity>

        {/* Shop Information */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Shop Information</Text>
          
          <View style={styles.inputGroup}>
            <Text style={styles.label}>Shop Name</Text>
            <TextInput
              style={[styles.input, !editMode && styles.inputDisabled]}
              value={formData.shop_name}
              onChangeText={(text) => setFormData({ ...formData, shop_name: text })}
              editable={editMode}
            />
          </View>

          <View style={styles.inputGroup}>
            <Text style={styles.label}>Category</Text>
            <Text style={styles.value}>{retailer?.category}</Text>
          </View>

          <View style={styles.inputGroup}>
            <Text style={styles.label}>Mobile</Text>
            <Text style={styles.value}>{retailer?.mobile}</Text>
          </View>

          <View style={styles.inputGroup}>
            <Text style={styles.label}>Address</Text>
            <TextInput
              style={[styles.input, styles.textArea, !editMode && styles.inputDisabled]}
              value={formData.address}
              onChangeText={(text) => setFormData({ ...formData, address: text })}
              multiline
              numberOfLines={3}
              editable={editMode}
            />
          </View>

          <View style={styles.inputGroup}>
            <Text style={styles.label}>WhatsApp Number</Text>
            <TextInput
              style={[styles.input, !editMode && styles.inputDisabled]}
              value={formData.whatsapp}
              onChangeText={(text) => setFormData({ ...formData, whatsapp: text })}
              keyboardType="phone-pad"
              editable={editMode}
            />
          </View>

          <View style={styles.row}>
            <View style={styles.halfWidth}>
              <Text style={styles.label}>Opening Time</Text>
              <TextInput
                style={[styles.input, !editMode && styles.inputDisabled]}
                value={formData.opening_time}
                onChangeText={(text) => setFormData({ ...formData, opening_time: text })}
                editable={editMode}
              />
            </View>
            <View style={styles.halfWidth}>
              <Text style={styles.label}>Closing Time</Text>
              <TextInput
                style={[styles.input, !editMode && styles.inputDisabled]}
                value={formData.closing_time}
                onChangeText={(text) => setFormData({ ...formData, closing_time: text })}
                editable={editMode}
              />
            </View>
          </View>
        </View>

        {/* Payment Details */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Payment Details</Text>
          
          <View style={styles.inputGroup}>
            <Text style={styles.label}>Bank Account Number</Text>
            <TextInput
              style={[styles.input, !editMode && styles.inputDisabled]}
              value={formData.bank_account}
              onChangeText={(text) => setFormData({ ...formData, bank_account: text })}
              keyboardType="number-pad"
              editable={editMode}
              placeholder="Enter bank account number"
            />
          </View>

          <View style={styles.inputGroup}>
            <Text style={styles.label}>IFSC Code</Text>
            <TextInput
              style={[styles.input, !editMode && styles.inputDisabled]}
              value={formData.ifsc_code}
              onChangeText={(text) => setFormData({ ...formData, ifsc_code: text })}
              editable={editMode}
              placeholder="Enter IFSC code"
            />
          </View>

          <View style={styles.inputGroup}>
            <Text style={styles.label}>UPI ID</Text>
            <TextInput
              style={[styles.input, !editMode && styles.inputDisabled]}
              value={formData.upi_id}
              onChangeText={(text) => setFormData({ ...formData, upi_id: text })}
              editable={editMode}
              placeholder="yourname@upi"
            />
          </View>
        </View>

        {/* Actions */}
        <View style={styles.section}>
          <TouchableOpacity style={styles.actionItem}>
            <Ionicons name="notifications-outline" size={24} color="#333" />
            <Text style={styles.actionText}>Notification Settings</Text>
            <Ionicons name="chevron-forward" size={24} color="#ccc" />
          </TouchableOpacity>

          <TouchableOpacity style={styles.actionItem}>
            <Ionicons name="help-circle-outline" size={24} color="#333" />
            <Text style={styles.actionText}>Help & Support</Text>
            <Ionicons name="chevron-forward" size={24} color="#ccc" />
          </TouchableOpacity>

          <TouchableOpacity style={styles.actionItem} onPress={handleLogout}>
            <Ionicons name="log-out-outline" size={24} color="#f44336" />
            <Text style={[styles.actionText, { color: '#f44336' }]}>Logout</Text>
          </TouchableOpacity>
        </View>

        <Text style={styles.version}>Version 1.0.0</Text>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#eee',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#333',
  },
  saveText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#4CAF50',
  },
  scrollContent: {
    padding: 16,
  },
  imageContainer: {
    alignSelf: 'center',
    marginBottom: 24,
    position: 'relative',
  },
  shopImage: {
    width: 120,
    height: 120,
    borderRadius: 60,
  },
  imagePlaceholder: {
    width: 120,
    height: 120,
    borderRadius: 60,
    backgroundColor: '#f0f0f0',
    alignItems: 'center',
    justifyContent: 'center',
  },
  editBadge: {
    position: 'absolute',
    bottom: 0,
    right: 0,
    width: 36,
    height: 36,
    borderRadius: 18,
    backgroundColor: '#4CAF50',
    alignItems: 'center',
    justifyContent: 'center',
    borderWidth: 3,
    borderColor: '#fff',
  },
  section: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 16,
  },
  inputGroup: {
    marginBottom: 16,
  },
  label: {
    fontSize: 14,
    fontWeight: '600',
    color: '#666',
    marginBottom: 6,
  },
  value: {
    fontSize: 16,
    color: '#333',
  },
  input: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    color: '#333',
  },
  inputDisabled: {
    backgroundColor: '#f5f5f5',
    color: '#666',
  },
  textArea: {
    height: 80,
    textAlignVertical: 'top',
  },
  row: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  halfWidth: {
    width: '48%',
  },
  actionItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#f0f0f0',
  },
  actionText: {
    flex: 1,
    fontSize: 16,
    color: '#333',
    marginLeft: 12,
  },
  version: {
    textAlign: 'center',
    color: '#999',
    fontSize: 14,
    marginTop: 24,
    marginBottom: 32,
  },
});
