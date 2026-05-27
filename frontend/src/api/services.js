import client from './client'

export const apiServices = {
  list: () =>
    client.get('/api/v1/admin/services').then((r) => r.data),

  create: (data) =>
    client.post('/api/v1/admin/services', data).then((r) => r.data),

  update: (id, data) =>
    client.patch(`/api/v1/admin/services/${id}`, data).then((r) => r.data),

  remove: (id) =>
    client.delete(`/api/v1/admin/services/${id}`),
}
