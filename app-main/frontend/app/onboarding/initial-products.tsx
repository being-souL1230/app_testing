import React, { useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TextInput,
  TouchableOpacity,
  ScrollView,
  Alert,
  Image,
} from 'react-native';
import { useRouter } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import * as ImagePicker from 'expo-image-picker';
import { Ionicons } from '@expo/vector-icons';
import { productAPI } from '../../services/api';

interface Product {
  name: string;
  price: string;
  unit: string;
  image?: string;
}

export default function InitialProductsScreen() {
  const router = useRouter();
  const [products, setProducts] = useState<Product[]>([
    { name: '', price: '', unit: 'kg' },
  ]);
  const [loading, setLoading] = useState(false);

  const addProduct = () => {
    setProducts([...products, { name: '', price: '', unit: 'kg' }]);
  };

  const removeProduct = (index: number) => {
    if (products.length > 1) {
      const newProducts = products.filter((_, i) => i !== index);
      setProducts(newProducts);
    }
  };

  const updateProduct = (index: number, field: string, value: string) => {
    const newProducts = [...products];
    newProducts[index] = { ...newProducts[index], [field]: value };
    setProducts(newProducts);
  };

  const pickImage = async (index: number) => {
    const result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ImagePicker.MediaTypeOptions.Images,
      allowsEditing: true,
      aspect: [1, 1],
      quality: 0.5,
      base64: true,
    });

    if (!result.canceled && result.assets[0].base64) {
      const base64Image = `data:image/jpeg;base64,${result.assets[0].base64}`;
      updateProduct(index, 'image', base64Image);
    }
  };

  const handleSaveProducts = async () => {
    // Validate at least 5 products
    const validProducts = products.filter(p => p.name.trim() && p.price.trim());
    if (validProducts.length < 5) {
      Alert.alert('Error', 'Please add at least 5 products to continue');
      return;
    }

    setLoading(true);
    try {
      // Save all products
      for (const product of validProducts) {
        await productAPI.create({
          name: product.name,
          price: parseFloat(product.price),
          unit: product.unit,
          image: product.image,
          in_stock: true,
        });
      }

      Alert.alert('Success', 'Products added successfully!', [
        { text: 'OK', onPress: () => router.replace('/(tabs)') },
      ]);
    } catch (error: any) {
      Alert.alert('Error', error.response?.data?.detail || 'Failed to add products');
    } finally {
      setLoading(false);
    }
  };

  const validCount = products.filter(p => p.name.trim() && p.price.trim()).length;

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Add Your Products</Text>
        <Text style={styles.subtitle}>Add at least 5 products to get started</Text>
        <View style={styles.badge}>
          <Text style={styles.badgeText}>{validCount} / 5</Text>
        </View>
      </View>

      <ScrollView style={styles.scrollView} contentContainerStyle={styles.scrollContent}>
        {products.map((product, index) => (
          <View key={index} style={styles.productCard}>
            <View style={styles.cardHeader}>
              <Text style={styles.productNumber}>Product {index + 1}</Text>
              {products.length > 1 && (
                <TouchableOpacity onPress={() => removeProduct(index)}>
                  <Ionicons name="trash-outline" size={24} color="#f44336" />
                </TouchableOpacity>
              )}
            </View>

            <TextInput
              style={styles.input}
              placeholder="Product name *"
              value={product.name}
              onChangeText={(text) => updateProduct(index, 'name', text)}
            />

            <View style={styles.row}>
              <TextInput
                style={[styles.input, styles.priceInput]}
                placeholder="Price *"
                keyboardType="decimal-pad"
                value={product.price}
                onChangeText={(text) => updateProduct(index, 'price', text)}
              />
              <TextInput
                style={[styles.input, styles.unitInput]}
                placeholder="Unit"
                value={product.unit}
                onChangeText={(text) => updateProduct(index, 'unit', text)}
              />
            </View>

            <TouchableOpacity
              style={styles.imageButton}
              onPress={() => pickImage(index)}
            >
              {product.image ? (
                <Image source={{ uri: product.image }} style={styles.productImage} />
              ) : (
                <View style={styles.imagePlaceholder}>
                  <Ionicons name="camera-outline" size={32} color="#999" />
                  <Text style={styles.imageText}>Add Photo (Optional)</Text>
                </View>
              )}
            </TouchableOpacity>
          </View>
        ))}

        <TouchableOpacity style={styles.addButton} onPress={addProduct}>
          <Ionicons name="add-circle-outline" size={24} color="#4CAF50" />
          <Text style={styles.addButtonText}>Add Another Product</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[
            styles.saveButton,
            (validCount < 5 || loading) && styles.saveButtonDisabled,
          ]}
          onPress={handleSaveProducts}
          disabled={validCount < 5 || loading}
        >
          <Text style={styles.saveButtonText}>
            {loading ? 'Saving...' : 'Save & Continue'}
          </Text>
        </TouchableOpacity>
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
    backgroundColor: '#fff',
    padding: 24,
    paddingTop: 16,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 4,
  },
  subtitle: {
    fontSize: 14,
    color: '#666',
    marginBottom: 12,
  },
  badge: {
    backgroundColor: '#4CAF50',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
    alignSelf: 'flex-start',
  },
  badgeText: {
    color: '#fff',
    fontWeight: 'bold',
    fontSize: 16,
  },
  scrollView: {
    flex: 1,
  },
  scrollContent: {
    padding: 16,
  },
  productCard: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
  },
  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  productNumber: {
    fontSize: 16,
    fontWeight: '600',
    color: '#333',
  },
  input: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    marginBottom: 12,
  },
  row: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  priceInput: {
    width: '48%',
  },
  unitInput: {
    width: '48%',
  },
  imageButton: {
    marginTop: 8,
  },
  imagePlaceholder: {
    height: 120,
    borderWidth: 2,
    borderColor: '#ddd',
    borderStyle: 'dashed',
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
  },
  imageText: {
    color: '#999',
    marginTop: 8,
  },
  productImage: {
    height: 120,
    borderRadius: 8,
    resizeMode: 'cover',
  },
  addButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 16,
    borderWidth: 2,
    borderColor: '#4CAF50',
    borderRadius: 12,
    marginBottom: 24,
  },
  addButtonText: {
    color: '#4CAF50',
    fontSize: 16,
    fontWeight: '600',
    marginLeft: 8,
  },
  saveButton: {
    backgroundColor: '#4CAF50',
    borderRadius: 12,
    padding: 18,
    alignItems: 'center',
    marginBottom: 32,
  },
  saveButtonDisabled: {
    opacity: 0.5,
  },
  saveButtonText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: 'bold',
  },
});
