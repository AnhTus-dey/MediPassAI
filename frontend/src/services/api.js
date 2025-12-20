import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Auth API
export const authAPI = {
  login: (credentials) => api.post('/api/auth/login', credentials),
};

// eKYC API
export const ekycAPI = {
  verify: (data) => api.post('/api/ekyc/verify', data),
  ocrInsurance: (patientId, image) => 
    api.post('/api/ekyc/ocr/insurance', { patient_id: patientId, insurance_image: image }),
  getQRCode: (emrNumber) => api.get(`/api/ekyc/qr/${emrNumber}`),
};

// EMR API
export const emrAPI = {
  getPatients: (skip = 0, limit = 20) => 
    api.get(`/api/emr/patients?skip=${skip}&limit=${limit}`),
  getPatient: (patientId) => api.get(`/api/emr/patient/${patientId}`),
  getPatientByEMR: (emrNumber) => api.get(`/api/emr/patient/emr/${emrNumber}`),
  searchPatients: (searchData) => api.post('/api/emr/search', searchData),
  updatePatient: (patientId, data) => api.put(`/api/emr/patient/${patientId}`, data),
};

// Diagnosis API
export const diagnosisAPI = {
  analyze: (data) => api.post('/api/diagnosis/analyze', data),
  chatbot: (data) => api.post('/api/diagnosis/chatbot', data),
  getPatientDiagnoses: (patientId) => api.get(`/api/diagnosis/patient/${patientId}`),
  getDiagnosis: (diagnosisId) => api.get(`/api/diagnosis/${diagnosisId}`),
};

// Dashboard API
export const dashboardAPI = {
  getStats: () => api.get('/api/dashboard/stats'),
  getQueue: () => api.get('/api/dashboard/queue'),
  getRecentPatients: (limit = 10) => api.get(`/api/dashboard/recent-patients?limit=${limit}`),
};

// Health check
export const healthCheck = () => api.get('/health');

export default api;
