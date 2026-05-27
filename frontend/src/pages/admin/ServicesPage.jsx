import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { apiServices } from '@/api/services'
import { serviceSchema } from '@/schemas/service'
import Button from '@/components/ui/Button'
import Input from '@/components/ui/Input'
import Modal from '@/components/ui/Modal'
import Spinner from '@/components/ui/Spinner'

function ServiceForm({ defaultValues, onSubmit, isLoading }) {
  const { register, handleSubmit, formState: { errors } } = useForm({
    resolver: zodResolver(serviceSchema),
    defaultValues: defaultValues || { name: '', duration_min: 30, price: '0' },
  })
  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <Input label="Nombre" error={errors.name?.message} {...register('name')} />
      <Input label="Duración (minutos)" type="number" error={errors.duration_min?.message} {...register('duration_min')} />
      <Input label="Precio (COP)" type="number" error={errors.price?.message} {...register('price')} />
      <div className="flex justify-end gap-2 pt-2">
        <Button type="submit" loading={isLoading}>Guardar</Button>
      </div>
    </form>
  )
}

export default function ServicesPage() {
  const queryClient = useQueryClient()
  const [modal, setModal] = useState(null) // null | { mode: 'create' | 'edit', service?: object }

  const { data: services = [], isLoading } = useQuery({
    queryKey: ['services'],
    queryFn: apiServices.list,
  })

  const createMutation = useMutation({
    mutationFn: apiServices.create,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['services'] })
      setModal(null)
    },
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, data }) => apiServices.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['services'] })
      setModal(null)
    },
  })

  const deleteMutation = useMutation({
    mutationFn: apiServices.remove,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['services'] }),
  })

  const handleSubmit = (data) => {
    if (modal?.mode === 'create') createMutation.mutate(data)
    else updateMutation.mutate({ id: modal.service.id, data })
  }

  const handleDelete = (service) => {
    if (confirm(`¿Eliminar "${service.name}"?`)) deleteMutation.mutate(service.id)
  }

  if (isLoading) return <Spinner size="lg" className="mt-12" />

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">Servicios</h2>
          <p className="text-sm text-gray-500">{services.length} servicios registrados</p>
        </div>
        <Button onClick={() => setModal({ mode: 'create' })}>+ Agregar servicio</Button>
      </div>

      {services.length === 0 ? (
        <div className="text-center py-12 text-gray-400">
          No hay servicios. Agrega el primero.
        </div>
      ) : (
        <div className="bg-white rounded-xl border border-gray-200 divide-y divide-gray-100">
          {services.map((service) => (
            <div key={service.id} className="flex items-center justify-between px-4 py-3">
              <div>
                <p className="font-medium text-gray-900">{service.name}</p>
                <p className="text-sm text-gray-500">
                  {service.duration_min} min · ${Number(service.price).toLocaleString('es-CO')} COP
                </p>
              </div>
              <div className="flex gap-2">
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={() => setModal({ mode: 'edit', service })}
                >
                  Editar
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  loading={deleteMutation.isPending}
                  onClick={() => handleDelete(service)}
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
        title={modal?.mode === 'create' ? 'Nuevo servicio' : 'Editar servicio'}
      >
        <ServiceForm
          defaultValues={modal?.service}
          onSubmit={handleSubmit}
          isLoading={createMutation.isPending || updateMutation.isPending}
        />
      </Modal>
    </div>
  )
}
