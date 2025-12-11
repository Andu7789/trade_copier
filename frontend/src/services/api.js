import axios from 'axios'
import toast from 'react-hot-toast'

const API_BASE_URL = 'http://localhost:8000/api'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
apiClient.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    const message = error.response?.data?.detail || error.message || 'An error occurred'
    toast.error(message)
    return Promise.reject(error)
  }
)

export const api = {
  // Accounts
  getAccounts: () => apiClient.get('/accounts/'),
  getAccount: (id) => apiClient.get(`/accounts/${id}`),
  createAccount: (data) => apiClient.post('/accounts/', data),
  updateAccount: (id, data) => apiClient.put(`/accounts/${id}`, data),
  deleteAccount: (id) => apiClient.delete(`/accounts/${id}`),
  connectAccount: (id) => apiClient.post(`/accounts/${id}/connect`),
  disconnectAccount: (id) => apiClient.post(`/accounts/${id}/disconnect`),
  pauseAccount: (id) => apiClient.post(`/accounts/${id}/pause`),
  resumeAccount: (id) => apiClient.post(`/accounts/${id}/resume`),
  stopAccount: (id, closePositions = false) =>
    apiClient.post(`/accounts/${id}/stop?close_positions=${closePositions}`),
  refreshAccount: (id) => apiClient.get(`/accounts/${id}/refresh`),

  // Trades
  getTrades: (limit = 100) => apiClient.get(`/trades/?limit=${limit}`),
  getAccountTrades: (accountId) => apiClient.get(`/trades/account/${accountId}`),
  getTradeByTicket: (accountId, ticket) =>
    apiClient.get(`/trades/account/${accountId}/ticket/${ticket}`),

  // Status
  getLogs: (limit = 100) => apiClient.get(`/status/logs?limit=${limit}`),
  getAccountLogs: (accountId, limit = 50) =>
    apiClient.get(`/status/logs/account/${accountId}?limit=${limit}`),
  getSystemStatus: () => apiClient.get('/status/system'),

  // Settings
  getSettings: () => apiClient.get('/settings/'),
  updateSettings: (data) => apiClient.put('/settings/', data),
}

export default api
