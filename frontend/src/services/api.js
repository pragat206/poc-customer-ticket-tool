import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (email, password) => 
    api.post('/auth/login', { email, password }).then(res => res.data),
  
  register: (userData) => 
    api.post('/auth/register', userData).then(res => res.data),
  
  getCurrentUser: () => 
    api.get('/users/me').then(res => res.data),
  
  updateProfile: (profileData) => 
    api.put('/users/me', profileData).then(res => res.data),
};

// Tickets API
export const ticketsAPI = {
  getTickets: (params = {}) => 
    api.get('/tickets', { params }).then(res => res.data),
  
  getTicket: (id) => 
    api.get(`/tickets/${id}`).then(res => res.data),
  
  createTicket: (ticketData) => 
    api.post('/tickets', ticketData).then(res => res.data),
  
  updateTicket: (id, ticketData) => 
    api.put(`/tickets/${id}`, ticketData).then(res => res.data),
  
  updateTicketStatus: (id, statusData) => 
    api.patch(`/tickets/${id}/status`, statusData).then(res => res.data),
  
  assignTicket: (ticketId, technicianId) => 
    api.post(`/tickets/${ticketId}/assign/${technicianId}`).then(res => res.data),
  
  getTicketStats: () => 
    api.get('/tickets/dashboard/stats').then(res => res.data),
};

// Users API
export const usersAPI = {
  getUsers: (params = {}) => 
    api.get('/users', { params }).then(res => res.data),
  
  getUser: (id) => 
    api.get(`/users/${id}`).then(res => res.data),
  
  updateUser: (id, userData) => 
    api.put(`/users/${id}`, userData).then(res => res.data),
  
  getTechnicians: () => 
    api.get('/users/technicians').then(res => res.data),
};

// Laptops API
export const laptopsAPI = {
  getLaptops: (params = {}) => 
    api.get('/laptops', { params }).then(res => res.data),
  
  getLaptop: (id) => 
    api.get(`/laptops/${id}`).then(res => res.data),
  
  createLaptop: (laptopData) => 
    api.post('/laptops', laptopData).then(res => res.data),
  
  updateLaptop: (id, laptopData) => 
    api.put(`/laptops/${id}`, laptopData).then(res => res.data),
  
  assignLaptop: (laptopId, customerId) => 
    api.post(`/laptops/${laptopId}/assign/${customerId}`).then(res => res.data),
  
  returnLaptop: (laptopId) => 
    api.post(`/laptops/${laptopId}/return`).then(res => res.data),
  
  getAvailableLaptops: () => 
    api.get('/laptops/available').then(res => res.data),
};

// Admin API
export const adminAPI = {
  getDashboard: () => 
    api.get('/admin/dashboard').then(res => res.data),
  
  getTicketAnalytics: (days = 30) => 
    api.get('/admin/analytics/tickets', { params: { days } }).then(res => res.data),
  
  getLaptopAnalytics: () => 
    api.get('/admin/analytics/laptops').then(res => res.data),
  
  getSystemHealth: () => 
    api.get('/admin/system/health').then(res => res.data),
};

export default api;