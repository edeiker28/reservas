import { useLocation, useNavigate, useParams } from 'react-router-dom'
import Button from '@/components/ui/Button'

export default function ConfirmationPage() {
  const { state } = useLocation()
  const { slug } = useParams()
  const navigate = useNavigate()
  const booking = state?.booking

  if (!booking) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <p className="text-gray-500">No hay información de la reserva.</p>
          <Button className="mt-4" onClick={() => navigate(`/b/${slug}`)}>
            Volver a reservar
          </Button>
        </div>
      </div>
    )
  }

  function formatDate(isoStr) {
    const d = new Date(isoStr)
    return d.toLocaleString('es-CO', {
      weekday: 'long', day: 'numeric', month: 'long', year: 'numeric',
      hour: '2-digit', minute: '2-digit', hour12: true,
    })
  }

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-xl border border-gray-200 max-w-md w-full p-8 text-center">
        <div className="text-5xl mb-4">✅</div>
        <h1 className="text-2xl font-bold text-gray-900">¡Reserva confirmada!</h1>
        <p className="text-gray-500 mt-2">
          Te enviamos un correo de confirmación a <strong>{booking.client_email}</strong>
        </p>

        <div className="bg-gray-50 rounded-xl p-4 mt-6 text-left space-y-2">
          <div className="flex justify-between text-sm">
            <span className="text-gray-500">Nombre</span>
            <span className="font-medium text-gray-900">{booking.client_name}</span>
          </div>
          <div className="flex justify-between text-sm">
            <span className="text-gray-500">Fecha y hora</span>
            <span className="font-medium text-gray-900">{formatDate(booking.starts_at)}</span>
          </div>
          <div className="flex justify-between text-sm">
            <span className="text-gray-500">Estado</span>
            <span className="font-medium text-green-600">Confirmada</span>
          </div>
        </div>

        <Button
          className="mt-6 w-full justify-center"
          onClick={() => navigate(`/b/${slug}`)}
        >
          Hacer otra reserva
        </Button>
      </div>
    </div>
  )
}
