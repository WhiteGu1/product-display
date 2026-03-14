import { defineStore } from 'pinia'
import request from '../utils/request'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('admin_token') || ''
  }),
  getters: {
    isLoggedIn: s => !!s.token
  },
  actions: {
    async login(username, password) {
      const res = await request.post('/api/auth/login', { username, password })
      this.token = res.access_token
      localStorage.setItem('admin_token', res.access_token)
    },
    logout() {
      this.token = ''
      localStorage.removeItem('admin_token')
    }
  }
})
