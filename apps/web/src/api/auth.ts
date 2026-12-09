import { apiRequest } from './client'

export type LoginCredentials = {
  email: string
  password: string
}

export type LoginResponse = {
  accessToken: string
  tokenType: string
  expiresIn: number
}

export type AuthUser = {
  userId: number
  email: string
}

export function login(credentials: LoginCredentials) {
  return apiRequest<LoginResponse>('/auth/login', {
    method: 'POST',
    body: JSON.stringify(credentials),
  })
}

export function getCurrentUser(token: string) {
  return apiRequest<AuthUser>('/auth/me', {
    token,
  })
}

export type RegisterResponse = {
  id: number
  email: string
  name: string | null
  createdAt: string
  updatedAt: string
}

export function register(credentials: LoginCredentials) {
  return apiRequest<RegisterResponse>('/auth/register', {
    method: 'POST',
    body: JSON.stringify(credentials),
  })
}