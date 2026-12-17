import { request } from './request.js'

export function register(email, password) {
  return request({
    url: '/api/auth/register',
    method: 'POST',
    data: { email, password },
  })
}

export function login(email, password) {
  return request({
    url: '/api/auth/login',
    method: 'POST',
    data: { email, password },
  })
}

export function getMe() {
  return request({
    url: '/api/auth/me',
    method: 'GET',
  })
}
