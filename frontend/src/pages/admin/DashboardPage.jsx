import { useQuery } from '@tanstack/react-query'
import { apiDashboard } from '@/api/dashboard'
import Spinner from '@/components/ui/Spinner'

function StatCard({ label, value, description, color = 'primary' }) {
  const colorMap = {
    primary: 'text-primary-600',
    green: 'text-green-600',
    orange: 'text-orange-600',
  }
  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6">
      <p className="text-sm font-medium text-gray-500">{label}</p>
      <p className={`mt-2 text-3xl font-bold ${colorMap[color]}`}>{value ?? '—'}</p>
      {description && <p className="mt-1 text-xs text-gray-400">{description}</p>}
    </div>
  )
}

export default function DashboardPage() {
  const { data, isLoading, error } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: apiDashboard.getStats,
  })

  if (isLoading) return <Spinner size="lg" className="mt-12" />
  if (error) return (
    <div className="text-center mt-12 text-red-600">
      Error al cargar estadísticas: {error.message}
    </div>
  )

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-lg font-semibold text-gray-900">
          Resumen — {data.month}
        </h2>
        <p className="text-sm text-gray-500">Estadísticas del mes actual</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <StatCard
          label="Reservas este mes"
          value={data.total_bookings_this_month}
          color="primary"
        />
        <StatCard
          label="Confirmadas"
          value={data.confirmed_this_month}
          color="green"
        />
        <StatCard
          label="Próximas"
          value={data.upcoming}
          description="Reservas confirmadas por venir"
          color="orange"
        />
      </div>
    </div>
  )
}
