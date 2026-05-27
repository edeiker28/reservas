import client from './client'

export const apiStaff = {
  list: () =>
    client.get('/api/v1/admin/staff').then((r) => r.data),

  create: (data) =>
    client.post('/api/v1/admin/staff', data).then((r) => r.data),

  update: (id, data) =>
    client.patch(`/api/v1/admin/staff/${id}`, data).then((r) => r.data),

  remove: (id) =>
    client.delete(`/api/v1/admin/staff/${id}`),
}
