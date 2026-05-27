import client from './client'

export const apiBookings = {
  list: (status) => {
    const params = status ? `?booking_status=${status}` : ''
    return client.get(`/api/v1/admin/bookings${params}`).then((r) => r.data)
  },

  updateStatus: (id, data) =>
    client.patch(`/api/v1/admin/bookings/${id}/status`, data).then((r) => r.data),
}
