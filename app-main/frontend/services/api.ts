import axios from 'axios';
import { useAuthStore } from '../store/authStore';

// Use your computer's IP address for mobile device connection
const backendUrl = 'http://10.30.216.208:8000';

console.log('Backend URL:', backendUrl);

const api = axios.create({
  baseURL: `${backendUrl}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle 401 errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      useAuthStore.getState().logout();
    }
    return Promise.reject(error);
  }
);

export default api;

// API functions
export const authAPI = {
  sendOTP: (mobile: string) => api.post('/auth/send-otp', null, { params: { mobile } }),
  verifyOTP: (mobile: string, otp: string) => api.post('/auth/verify-otp', { mobile, otp }),
  register: (data: any) => api.post('/auth/register', data),
};

export const retailerAPI = {
  getProfile: () => api.get('/retailer/profile'),
  updateProfile: (data: any) => api.put('/retailer/profile', data),
};

export const productAPI = {
  getAll: () => api.get('/products'),
  getOne: (id: string) => api.get(`/products/${id}`),
  create: (data: any) => api.post('/products', data),
  update: (id: string, data: any) => api.put(`/products/${id}`, data),
  delete: (id: string) => api.delete(`/products/${id}`),
};

export const orderAPI = {
  getAll: (status?: string) => api.get('/orders', { params: { status } }),
  getOne: (id: string) => api.get(`/orders/${id}`),
  updateStatus: (id: string, status: string, rejection_reason?: string) => 
    api.put(`/orders/${id}/status`, { status, rejection_reason }),
  createDemo: () => api.post('/orders/demo'),
};

export const dashboardAPI = {
  getStats: () => api.get('/dashboard/stats'),
};
