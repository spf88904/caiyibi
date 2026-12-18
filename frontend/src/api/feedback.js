import { request } from './request.js'

export function submitFeedback(data) {
  return request({ url: '/api/feedback', method: 'POST', data })
}
