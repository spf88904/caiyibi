const raw = typeof import.meta !== 'undefined' && import.meta.env && import.meta.env.VITE_API_BASE_URL
export const BASE_URL = (raw && String(raw).trim()) || 'http://localhost:8000'

export function request({ url, method = 'GET', data }) {
  const token = uni.getStorageSync('caiyibi_token')
  return new Promise((resolve, reject) => {
    uni.request({
      url: BASE_URL + url,
      method,
      data,
      header: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      success(res) {
        if (res.statusCode === 401) {
          uni.removeStorageSync('caiyibi_token')
          uni.reLaunch({ url: '/pages/login/login' })
          reject(res)
          return
        }
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data)
          return
        }
        reject(res)
      },
      fail(err) {
        reject(err)
      },
    })
  })
}
