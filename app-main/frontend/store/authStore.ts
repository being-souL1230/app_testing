import { create } from 'zustand';
import AsyncStorage from '@react-native-async-storage/async-storage';

interface Retailer {
  _id: string;
  shop_name: string;
  category: string;
  mobile: string;
  address: string;
  whatsapp: string;
  opening_time: string;
  closing_time: string;
  shop_image?: string;
  bank_account?: string;
  ifsc_code?: string;
  upi_id?: string;
}

interface AuthState {
  token: string | null;
  retailer: Retailer | null;
  isLoading: boolean;
  setToken: (token: string) => Promise<void>;
  setRetailer: (retailer: Retailer) => void;
  logout: () => Promise<void>;
  loadToken: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  token: null,
  retailer: null,
  isLoading: true,
  
  setToken: async (token: string) => {
    await AsyncStorage.setItem('token', token);
    set({ token });
  },
  
  setRetailer: (retailer: Retailer) => {
    set({ retailer });
  },
  
  logout: async () => {
    await AsyncStorage.removeItem('token');
    set({ token: null, retailer: null });
  },
  
  loadToken: async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      set({ token, isLoading: false });
    } catch (error) {
      console.error('Error loading token:', error);
      set({ isLoading: false });
    }
  },
}));
