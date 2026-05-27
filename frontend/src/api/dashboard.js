import client from './client'

export const apiDashboard = {
  getStats: () =>
    client.get('/api/v1/admin/dashboard/stats').then((r) => r.data),
}
