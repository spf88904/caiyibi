import { BASE_URL, request } from './request.js'

export function createCompare(data) {
  return request({ url: '/api/compare', method: 'POST', data })
}

export function listCompareSessions() {
  return request({ url: '/api/compare', method: 'GET' })
}

export function getCompareSession(id) {
  return request({ url: '/api/compare/' + id, method: 'GET' })
}

export function exportCompareUrl(id) {
  return BASE_URL + '/api/compare/' + id + '/export'
}

export function downloadCompareExport(id) {
  const token = uni.getStorageSync('caiyibi_token')
  return fetch(exportCompareUrl(id), {
    method: 'GET',
    headers: token ? { Authorization: 'Bearer ' + token } : {},
  }).then(async (res) => {
    if (res.status === 401) {
      uni.removeStorageSync('caiyibi_token')
      uni.reLaunch({ url: '/pages/login/login' })
      return Promise.reject({ statusCode: 401 })
    }
    if (!(res.status >= 200 && res.status < 300)) {
      return Promise.reject({ statusCode: res.status })
    }
    const blob = await res.blob()
    return blob
  })
}
