import axios from 'axios';
import Swal from 'sweetalert2';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API_URL = `${BACKEND_URL}/api`;

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Interceptor para agregar token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Interceptor para manejar errores
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Función helper para mostrar errores
export const handleApiError = (error) => {
  const message = error.response?.data?.detail || error.message || 'Error desconocido';
  Swal.fire({
    icon: 'error',
    title: 'Error',
    text: message,
    confirmButtonColor: '#1a73e8'
  });
};

// Función helper para mostrar éxito
export const showSuccess = (message) => {
  Swal.fire({
    icon: 'success',
    title: '¡Éxito!',
    text: message,
    confirmButtonColor: '#1a73e8',
    timer: 2000
  });
};

// Auth
export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials),
  getMe: () => api.get('/auth/me'),
  cambiarPassword: (data) => api.post('/auth/cambiar-password', data)
};

// Dashboard
export const dashboardAPI = {
  getEstadisticas: () => api.get('/dashboard/estadisticas'),
  getGraficoAsistencia: () => api.get('/dashboard/grafico-asistencia'),
  getGraficoMensual: () => api.get('/dashboard/grafico-asistencia-mes')
};

// Estudiantes
export const estudiantesAPI = {
  getAll: (skip = 0, limit = 100) => api.get(`/estudiantes/?skip=${skip}&limit=${limit}`),
  getById: (id) => api.get(`/estudiantes/${id}`),
  create: (data) => api.post('/estudiantes/', data),
  update: (id, data) => api.put(`/estudiantes/${id}`, data),
  delete: (id) => api.delete(`/estudiantes/${id}`),
  descargarPlantilla: () => api.get('/estudiantes/plantilla/descargar', { responseType: 'blob' }),
  importar: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/estudiantes/importar', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
  }
};

// Docentes
export const docentesAPI = {
  getAll: (skip = 0, limit = 100) => api.get(`/docentes/?skip=${skip}&limit=${limit}`),
  getById: (id) => api.get(`/docentes/${id}`),
  create: (data) => api.post('/docentes/', data),
  update: (id, data) => api.put(`/docentes/${id}`, data),
  delete: (id) => api.delete(`/docentes/${id}`)
};

// Cursos
export const cursosAPI = {
  getAll: () => api.get('/cursos/'),
  create: (data) => api.post('/cursos/', data),
  update: (id, data) => api.put(`/cursos/${id}`, data),
  delete: (id) => api.delete(`/cursos/${id}`)
};

// Grados
export const gradosAPI = {
  getAll: () => api.get('/grados/'),
  create: (data) => api.post('/grados/', data),
  delete: (id) => api.delete(`/grados/${id}`)
};

// Secciones
export const seccionesAPI = {
  getAll: () => api.get('/secciones/'),
  create: (data) => api.post('/secciones/', data),
  delete: (id) => api.delete(`/secciones/${id}`)
};

// Asignaciones
export const asignacionesAPI = {
  getAll: () => api.get('/asignaciones/'),
  create: (data) => api.post('/asignaciones/', data),
  delete: (id) => api.delete(`/asignaciones/${id}`)
};

// Asistencia
export const asistenciaAPI = {
  registrar: (data) => api.post('/asistencia/registrar', data),
  getEstudiantesPorAsignacion: (id) => api.get(`/asistencia/estudiantes/${id}`),
  getHistorial: (params) => api.get('/asistencia/historial', { params }),
  actualizar: (id, data) => api.put(`/asistencia/detalle/${id}`, data),
  getEstadisticasEstudiante: () => api.get('/asistencia/estudiante/estadisticas')
};

// Reportes
export const reportesAPI = {
  exportarAsistenciaExcel: (filtro) => api.post('/reportes/asistencia/excel', filtro, { responseType: 'blob' }),
  exportarAsistenciaPDF: (filtro) => api.post('/reportes/asistencia/pdf', filtro, { responseType: 'blob' }),
  exportarEstudiantesExcel: () => api.get('/reportes/estudiantes/excel', { responseType: 'blob' })
};

// Auditoría
export const auditoriaAPI = {
  getAll: (skip = 0, limit = 100) => api.get(`/auditoria/?skip=${skip}&limit=${limit}`)
};

export default api;