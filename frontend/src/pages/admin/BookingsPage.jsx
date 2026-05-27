import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiBookings } from '@/api/bookings'
import Badge from '@/components/ui/Badge'
import Button from '@/components/ui/Button'
import Spinner from '@/components/ui/Spinner'

const STATUS_OPTIONS = [
  { value: '', label: 'Todas' },
  { value: 'confirmed', label: 'Confirmadas' },
  { value: 'cancelled', label: 'Canceladas' },
  { value: 'completed', label: 'Completadas' },
  { value: 'no_show', label: 'No asistió' },
]

const TRANSITION_STATUSES = ['confirmed', 'cancelled', 'no_show', 'completed']

function formatDate(isoStr) {
  const d = new Date(isoStr)
  return d.toLocaleString('es-CO', {
    day: '2-digit', month: 'short', year: 'numeric',
    hour: '2-digit', minute: '2-digit', hour12: true,
  })
}

export default function BookingsPage() {
  const queryClient = useQueryClient()
  const [statusFilter, setStatusFilter] = useState('')

  const { data: bookings = [], isLoading } = useQuery({
    queryKey: ['bookings', statusFilter],
    queryFn: () => apiBookings.list(statusFilter || null),
  })

  const updateStatus = useMutation({
    mutationFn: ({ id, status }) => apiBookings.updateStatus(id, { status }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['bookings'] }),
  })

  if (isLoading) return <Spinner size="lg" className="mt-12" />

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">Reservas</h2>
          <p className="text-sm text-gray-500">{bookings.length} reservas</p>
        </div>
        <div className="flex gap-2 flex-wrap">
          {STATUS_OPTIONS.map((opt) => (
            <button
              key={opt.value}
              onClick={() => setStatusFilter(opt.value)}
              className={`px-3 py-1.5 text-sm rounded-lg border transition-colors ${
                statusFilter === opt.value
                  ? 'bg-primary-600 text-white border-primary-600'
                  : 'bg-white text-gray-600 border-gray-300 hover:bg-gray-50'
              }`}
            >
              {opt.label}
            </button>
          ))}
        </div>
      </div>

      {bookings.length === 0 ? (
        <div className="text-center py-12 text-gray-400">No hay reservas con este filtro.</div>
      ) : (
        <div className="bg-white rounded-xl border border-gray-200 divide-y divide-gray-100">
          {bookings.map((booking) => (
            <div key={booking.id} className="px-4 py-4">
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap">
                    <p className="font-medium text-gray-900">{booking.client_name}</p>
                    <Badge status={booking.status} />
                  </div>
                  <p className="text-sm text-gray-500 mt-0.5">{booking.client_email}</p>
                  <p className="text-sm text-gray-500">{formatDate(booking.starts_at)}</p>
                  {booking.notes && (
                    <p className="text-xs text-gray-400 mt-1 italic">"{booking.notes}"</p>
                  )}
                </div>
                <div className="flex gap-1 flex-wrap justify-end">
                  {TRANSITION_STATUSES.filter((s) => s !== booking.status).map((s) => (
                    <Button
                      key={s}
                      variant="secondary"
                      size="sm"
                      loading={updateStatus.isPending}
                      onClick={() => updateStatus.mutate({ id: booking.id, status: s })}
                    >
                      {s === 'confirmed' ? 'Confirmar' :
                       s === 'cancelled' ? 'Cancelar' :
                       s === 'no_show' ? 'No asistió' : 'Completar'}
                    </Button>
                  ))}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
