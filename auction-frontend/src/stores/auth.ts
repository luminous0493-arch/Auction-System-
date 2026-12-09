// src/stores/auth.ts
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(localStorage.getItem('auth_token'))
  const user = ref<any>(null)

  const isAuthenticated = computed(() => !!token.value)

  function login(tokenData: string, userData: any) {
    token.value = tokenData
    user.value = userData
    localStorage.setItem('auth_token', tokenData)
  }

  function logout() {
    token.value = null
    user.value = null
    localStorage.removeItem('auth_token')
  }

  return {
    token,
    user,
    isAuthenticated,
    login,
    logout
  }
})