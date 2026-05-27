import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { apiStaff } from '@/api/staff'
import { apiAvailability } from '@/api/availability'
import Button from '@/components/ui/Button'
import Spinner from '@/components/ui/Spinner'
import Modal from '@/components/ui/Modal'

const DAYS = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']

function RuleForm({ staffId, onSubmit, isLoading }) {
  const { register, handleSubmit, reset } = useForm({
    defaultValues: { day_of_week: 0, start_time: '09:00', end_time: '18:00' },
  })
  const submit = (data) => {
    onSubmit({ ...data, staff_id: staffId, day_of_week: Number(data.day_of_week) })
    reset()
  }
  return (
    <form onSubmit={handleSubmit(submit)} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Día de la semana</label>
        <select
          {...register('day_of_week')}
          className="block w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-600"
        >
          {DAYS.map((day, i) => (
            <option key={i} value={i}>{day}</option>
          ))}
        </select>
      </div>
      <div className="grid grid-cols-2 gap-3">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Desde</label>
          <input type="time" {...register('start_time')}
            className="block w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-600" />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Hasta</label>
          <input type="time" {...register('end_time')}
            className="block w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-600" />
        </div>
      </div>
      <div className="flex justify-end">
        <Button type="submit" loading={isLoading}>Agregar regla</Button>
      </div>
    </form>
  )
}

function StaffRules({ member }) {
  const queryClient = useQueryClient()
  const [showModal, setShowModal] = useState(false)

  const { data: rules = [], isLoading } = useQuery({
    queryKey: ['availability-rules', member.id],
    queryFn: () => apiAvailability.listRules(member.id),
  })

  const createRule = useMutation({
    mutationFn: apiAvailability.createRule,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['availability-rules', member.id] })
      setShowModal(false)
    },
  })

  const deleteRule = useMutation({
    mutationFn: apiAvailability.deleteRule,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['availability-rules', member.id] }),
  })

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-4">
      <div className="flex items-center justify-between mb-3">
        <h3 className="font-medium text-gray-900">{member.name}</h3>
        <Button size="sm" onClick={() => setShowModal(true)}>+ Regla</Button>
      </div>

      {isLoading ? (
        <Spinner size="sm" />
      ) : rules.length === 0 ? (
        <p className="text-sm text-gray-400">Sin horarios configurados</p>
      ) : (
        <div className="space-y-2">
          {rules.map((rule) => (
            <div key={rule.id} className="flex items-center justify-between bg-gray-50 rounded-lg px-3 py-2">
              <span className="text-sm">
                <span className="font-medium">{DAYS[rule.day_of_week]}</span>
                {' — '}
                {rule.start_time.slice(0, 5)} a {rule.end_time.slice(0, 5)}
              </span>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => confirm('¿Eliminar esta regla?') && deleteRule.mutate(rule.id)}
              >
                ✕
              </Button>
            </div>
          ))}
        </div>
      )}

      <Modal open={showModal} onClose={() => setShowModal(false)} title={`Horario — ${member.name}`}>
        <RuleForm
          staffId={member.id}
          onSubmit={(data) => createRule.mutate(data)}
          isLoading={createRule.isPending}
        />
      </Modal>
    </div>
  )
}

export default function AvailabilityPage() {
  const { data: staffList = [], isLoading } = useQuery({
    queryKey: ['staff'],
    queryFn: () => import('@/api/staff').then((m) => m.apiStaff.list()),
  })

  if (isLoading) return <Spinner size="lg" className="mt-12" />

  if (staffList.length === 0) {
    return (
      <div className="text-center py-12 text-gray-400">
        Primero agrega empleados en la sección Empleados.
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-lg font-semibold text-gray-900">Horarios de disponibilidad</h2>
        <p className="text-sm text-gray-500">Configura cuándo trabaja cada empleado</p>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {staffList.map((member) => (
          <StaffRules key={member.id} member={member} />
        ))}
      </div>
    </div>
  )
}
