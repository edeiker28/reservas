import client from './client'

export const apiPublic = {
  listServices: (slug) =>
    client.get(`/api/v1/public/${slug}/services`).then((r) => r.data),

  getSlots: ({ slug, serviceId, targetDate, staffId }) => {
    const params = new URLSearchParams({
      service_id: serviceId,
      target_date: targetDate,
      ...(staffId ? { staff_id: staffId } : {}),
    })
    return client.get(`/api/v1/public/${slug}/slots?${params}`).then((r) => r.data)
  },

  createBooking: ({ slug, data }) =>
    client.post(`/api/v1/public/${slug}/bookings`, data).then((r) => r.data),
}
