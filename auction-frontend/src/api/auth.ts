import request from '@/utils/request'
import type { LoginData, RegisterData, TokenResponse, User } from '@/types'

export const authApi = {
  login(data: LoginData) {
    const formData = new FormData()
    formData.append('username', data.username)
    formData.append('password', data.password)
    return request.post<TokenResponse>('/auth/login', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
  },

  register(data: RegisterData) {
    return request.post<TokenResponse>('/auth/register', data)
  },

  getCurrentUser() {
    return request.get<User>('/auth/me')
  },

  refreshToken() {
    return request.post<TokenResponse>('/auth/refresh')
  },
}
