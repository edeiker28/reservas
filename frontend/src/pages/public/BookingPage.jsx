import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { apiPublic } from '@/api/public'
import { bookingFormSchema } from '@/schemas/booking'
import Button from '@/components/ui/Button'
import Input from '@/components/ui/Input'
import Spinner from '@/components/ui/Spinner'

function toLocalDateString(date) {
  const d = date || new Date()
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

function StepService({ slug, onSelect }) {
  const { data: services = [], isLoading, error } = useQuery({
    queryKey: ['public-services', slug],
    queryFn: () => apiPublic.listServices(slug),
  })

  if (isLoading) return <Spinner size="lg" className="mt-8" />
  if (error) return <p className="text-gray-500 text-sm">No se pudieron cargar los servicios.</p>

  return (
    <div>
      <h2 className="text-xl font-semibold text-gray-900 mb-4">Elige un servicio</h2>
      {services.length === 0 ? (
        <p className="text-gray-500">Este negocio no tiene servicios disponibles.</p>
      ) : (
        <div className="grid gap-3">
          {services.map((service) => (
            <button
              key={service.id}
              onClick={() => onSelect(service)}
              className="text-left bg-white border border-gray-200 rounded-xl p-4 hover:border-primary-600 hover:shadow-sm transition-all"
            >
              <p className="font-medium text-gray-900">{service.name}</p>
              <p className="text-sm text-gray-500 mt-1">
                {service.duration_min} min · ${Number(service.price).toLocaleString('es-CO')} COP
              </p>
            </button>
          ))}
        </div>
      )}
    </div>
  )
}

function StepDateTime({ slug, service, onSelect, onBack }) {
  const today = toLocalDateString(new Date())
  const [date, setDate] = useState(today)

  const { data: slots = [], isLoading, error } = useQuery({
    queryKey: ['slots', slug, service.id, date],
    queryFn: () => apiPublic.getSlots({ slug, serviceId: service.id, targetDate: date }),
    enabled: !!date,
  })

  function formatSlot(isoStr) {
    const d = new Date(isoStr)
    return d.toLocaleTimeString('es-CO', { hour: '2-digit', minute: '2-digit', hour12: true })
  }

  function slotLocalTime(isoStr) {
    const d = new Date(isoStr)
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}T${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}:00`
  }

  return (
    <div>
      <button onClick={onBack} className="text-sm text-primary-600 hover:underline mb-4 flex items-center gap-1">
        ← Cambiar servicio
      </button>
      <h2 className="text-xl font-semibold text-gray-900 mb-1">Elige fecha y hora</h2>
      <p className="text-sm text-gray-500 mb-4">{service.name} · {service.duration_min} min</p>

      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-1">Fecha</label>
        <input
          type="date"
          value={date}
          min={today}
          onChange={(e) => setDate(e.target.value)}
          className="border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-600"
        />
      </div>

      {isLoading ? (
        <Spinner size="md" />
      ) : error ? (
        <p className="text-red-600 text-sm">Error al cargar horarios</p>
      ) : slots.length === 0 ? (
        <p className="text-gray-500 text-sm">No hay horarios disponibles para este día.</p>
      ) : (
        <div className="grid grid-cols-3 sm:grid-cols-4 gap-2">
          {slots.map((slot) => (
            <button
              key={slot.starts_at}
              onClick={() => onSelect({ slot, service, date, localStartsAt: slotLocalTime(slot.starts_at) })}
              className="bg-white border border-gray-200 rounded-lg py-2 text-sm font-medium text-gray-700 hover:border-primary-600 hover:text-primary-600 transition-colors"
            >
              {formatSlot(slot.starts_at)}
            </button>
          ))}
        </div>
      )}
    </div>
  )
}

function StepForm({ slug, selection, onBack, onSuccess }) {
  const { slot, service, localStartsAt } = selection

  const { register, handleSubmit, formState: { errors } } = useForm({
    resolver: zodResolver(bookingFormSchema),
  })

  const mutation = useMutation({
    mutationFn: (formData) =>
      apiPublic.createBooking({
        slug,
        data: {
          service_id: service.id,
          staff_id: slot.staff_id,
          starts_at: localStartsAt,
          ...formData,
        },
      }),
    onSuccess: (data) => onSuccess(data),
  })

  function formatSlot(isoStr) {
    const d = new Date(isoStr)
    return d.toLocaleString('es-CO', {
      weekday: 'long', day: 'numeric', month: 'long',
      hour: '2-digit', minute: '2-digit', hour12: true,
    })
  }

  return (
    <div>
      <button onClick={onBack} className="text-sm text-primary-600 hover:underline mb-4">
        ← Cambiar horario
      </button>
      <h2 className="text-xl font-semibold text-gray-900 mb-1">Tus datos</h2>
      <div className="bg-primary-50 border border-primary-100 rounded-lg px-4 py-3 mb-4 text-sm">
        <p className="font-medium text-primary-800">{service.name}</p>
        <p className="text-primary-600">{formatSlot(slot.starts_at)} · {slot.staff_name}</p>
      </div>

      <form onSubmit={handleSubmit((d) => mutation.mutate(d))} className="space-y-4">
        <Input label="Nombre completo" error={errors.client_name?.message} {...register('client_name')} />
        <Input label="Email" type="email" error={errors.client_email?.message} {...register('client_email')} />
        <Input label="Teléfono (opcional)" type="tel" error={errors.client_phone?.message} {...register('client_phone')} />
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Notas (opcional)</label>
          <textarea
            {...register('notes')}
            rows={3}
            className="block w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-600"
            placeholder="Alguna indicación especial..."
          />
        </div>

        {mutation.isError && (
          <p className="text-sm text-red-600">
            {mutation.error?.response?.data?.detail || 'Error al reservar. Intenta de nuevo.'}
          </p>
        )}

        <Button type="submit" loading={mutation.isPending} className="w-full justify-center">
          Confirmar reserva
        </Button>
      </form>
    </div>
  )
}

export default function BookingPage() {
  const { slug } = useParams()
  const navigate = useNavigate()
  const [step, setStep] = useState('service')
  const [service, setService] = useState(null)
  const [selection, setSelection] = useState(null)

  const handleServiceSelect = (svc) => { setService(svc); setStep('datetime') }
  const handleSlotSelect = (sel) => { setSelection(sel); setStep('form') }
  const handleSuccess = (booking) => navigate(`/b/${slug}/confirmation`, { state: { booking } })

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-lg mx-auto px-4 py-8">
        <div className="text-center mb-8">
          <span className="text-3xl">📅</span>
          <h1 className="mt-2 text-2xl font-bold text-gray-900">Reserva tu cita</h1>
        </div>

        <div className="bg-white rounded-xl border border-gray-200 p-6">
          {step === 'service' && (
            <StepService slug={slug} onSelect={handleServiceSelect} />
          )}
          {step === 'datetime' && (
            <StepDateTime
              slug={slug}
              service={service}
              onSelect={handleSlotSelect}
              onBack={() => setStep('service')}
            />
          )}
          {step === 'form' && (
            <StepForm
              slug={slug}
              selection={selection}
              onBack={() => setStep('datetime')}
              onSuccess={handleSuccess}
            />
          )}
        </div>
      </div>
    </div>
  )
}
