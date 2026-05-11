import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

const api = axios.create({
  baseURL: API_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor para agregar autenticación
api.interceptors.request.use(
  (config) => {
    const credentials = btoa('admin:admin123');
    config.headers.Authorization = `Basic ${credentials}`;
    return config;
  },
  (error) => Promise.reject(error)
);

// Interceptor para manejar errores
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      console.error('Error de autenticación');
    }
    return Promise.reject(error);
  }
);

export const DashboardService = {
  getOperacional: () => api.get('/api/dashboard/operacional'),
  getGestion: (params) => api.get('/api/dashboard/gestion', { params }),
};

export const PacientesService = {
  listar: (query = '') => api.get(`/api/pacientes?q=${query}`),
  getHistorial: (id) => api.get(`/api/pacientes/${id}/historial`),
};

export const ReportesService = {
  generar: (data) => api.post('/api/reportes/generar', data),
};

export default api;