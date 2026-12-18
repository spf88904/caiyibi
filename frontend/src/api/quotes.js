import { BASE_URL, request } from './request.js'

export function listQuotes() {
  return request({ url: '/api/quotes', method: 'GET' })
}

export function getQuote(id) {
  return request({ url: '/api/quotes/' + id, method: 'GET' })
}

export function updateQuoteItem(id, data) {
  return request({
    url: '/api/quote-items/' + id,
    method: 'PATCH',
    data,
  })
}

export function uploadQuote(file) {
  const token = uni.getStorageSync('caiyibi_token')
  const body = new FormData()
  body.append('file', file, file.name || 'quote.xlsx')
  return fetch(BASE_URL + '/api/quotes/upload', {
    method: 'POST',
    headers: token ? { Authorization: 'Bearer ' + token } : {},
    body,
  }).then(async (res) => {
    let data = null
    try {
      data = await res.json()
    } catch (error) {
      data = null
    }
    if (res.status === 401) {
      uni.removeStorageSync('caiyibi_token')
      uni.reLaunch({ url: '/pages/login/login' })
      return Promise.reject({ statusCode: 401, data })
    }
    if (res.status >= 200 && res.status < 300) {
      return data
    }
    return Promise.reject({ statusCode: res.status, data })
  })
}
