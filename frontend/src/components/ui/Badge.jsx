const statusConfig = {
  confirmed: { label: 'Confirmada', class: 'bg-green-100 text-green-800' },
  cancelled: { label: 'Cancelada', class: 'bg-red-100 text-red-800' },
  no_show: { label: 'No asistió', class: 'bg-orange-100 text-orange-800' },
  completed: { label: 'Completada', class: 'bg-blue-100 text-blue-800' },
  pending: { label: 'Pendiente', class: 'bg-yellow-100 text-yellow-800' },
  free: { label: 'Gratis', class: 'bg-gray-100 text-gray-800' },
  basic: { label: 'Basic', class: 'bg-indigo-100 text-indigo-800' },
  premium: { label: 'Premium', class: 'bg-purple-100 text-purple-800' },
}

export default function Badge({ status, label }) {
  const config = statusConfig[status] || { label: label || status, class: 'bg-gray-100 text-gray-800' }
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${config.class}`}>
      {config.label}
    </span>
  )
}
