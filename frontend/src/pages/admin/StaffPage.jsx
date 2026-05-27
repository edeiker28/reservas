import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { apiStaff } from '@/api/staff'
import { staffSchema } from '@/schemas/staff'
import Button from '@/components/ui/Button'
import Input from '@/components/ui/Input'
import Modal from '@/components/ui/Modal'
import Spinner from '@/components/ui/Spinner'

function StaffForm({ defaultValues, onSubmit, isLoading }) {
  const { register, handleSubmit, formState: { errors } } = useForm({
    resolver: zodResolver(staffSchema),
    defaultValues: defaultValues || { name: '', email: '' },
  })
  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <Input label="Nombre completo" error={errors.name?.message} {...register('name')} />
      <Input label="Email (opcional)" type="email" error={errors.email?.message} {...register('email')} />
      <div className="flex justify-end pt-2">
        <Button type="submit" loading={isLoading}>Guardar</Button>
      </div>
    </form>
  )
}

export default function StaffPage() {
  const queryClient = useQueryClient()
  const [modal, setModal] = useState(null)

  const { data: staffList = [], isLoading } = useQuery({
    queryKey: ['staff'],
    queryFn: apiStaff.list,
  })

  const createMutation = useMutation({
    mutationFn: apiStaff.create,
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['staff'] }); setModal(null) },
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, data }) => apiStaff.update(id, data),
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['staff'] }); setModal(null) },
  })

  const deleteMutation = useMutation({
    mutationFn: apiStaff.remove,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['staff'] }),
  })

  const handleSubmit = (data) => {
    const payload = { name: data.name, ...(data.email ? { email: data.email } : {}) }
    if (modal?.mode === 'create') createMutation.mutate(payload)
    else updateMutation.mutate({ id: modal.staff.id, data: payload })
  }

  if (isLoading) return <Spinner size="lg" className="mt-12" />

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">Empleados</h2>
          <p className="text-sm text-gray-500">{staffList.length} empleados registrados</p>
        </div>
        <Button onClick={() => setModal({ mode: 'create' })}>+ Agregar empleado</Button>
      </div>

      {staffList.length === 0 ? (
        <div className="text-center py-12 text-gray-400">No hay empleados. Agrega el primero.</div>
      ) : (
        <div className="bg-white rounded-xl border border-gray-200 divide-y divide-gray-100">
          {staffList.map((member) => (
            <div key={member.id} className="flex items-center justify-between px-4 py-3">
              <div>
                <p className="font-medium text-gray-900">{member.name}</p>
                {member.email && <p className="text-sm text-gray-500">{member.email}</p>}
              </div>
              <div className="flex gap-2">
                <Button variant="secondary" size="sm" onClick={() => setModal({ mode: 'edit', staff: member })}>
                  Editar
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  loading={deleteMutation.isPending}
                  onClick={() => confirm(`¿Eliminar a "${member.name}"?`) && deleteMutation.mutate(member.id)}
                >
                  Eliminar
                </Button>
              </div>
            </div>
          ))}
        </div>
      )}

      <Modal
        open={!!modal}
        onClose={() => setModal(null)}
        title={modal?.mode === 'create' ? 'Nuevo empleado' : 'Editar empleado'}
      >
        <StaffForm
          defaultValues={modal?.staff}
          onSubmit={handleSubmit}
          isLoading={createMutation.isPending || updateMutation.isPending}
        />
      </Modal>
    </div>
  )
}
