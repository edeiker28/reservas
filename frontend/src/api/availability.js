import client from './client'

export const apiAvailability = {
  listRules: (staffId) =>
    client.get(`/api/v1/admin/availability/rules?staff_id=${staffId}`).then((r) => r.data),

  createRule: (data) =>
    client.post('/api/v1/admin/availability/rules', data).then((r) => r.data),

  deleteRule: (ruleId) =>
    client.delete(`/api/v1/admin/availability/rules/${ruleId}`),
}
