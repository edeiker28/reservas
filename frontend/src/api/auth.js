import client from './client'

export const apiAuth = {
  register: (data) =>
    client.post('/api/v1/auth/register', data).then((r) => r.data),

  login: (data) =>
    client.post('/api/v1/auth/login', data).then((r) => r.data),
}
