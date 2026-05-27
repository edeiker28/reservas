import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation } from '@tanstack/react-query'
import { useNavigate, Link } from 'react-router-dom'
import { registerSchema } from '@/schemas/auth'
import { apiAuth } from '@/api/auth'
import { useAuthStore } from '@/store/auth'
import Input from '@/components/ui/Input'
import Button from '@/components/ui/Button'

export default function RegisterPage() {
  const navigate = useNavigate()
  const { setAuth } = useAuthStore()

  const { register, handleSubmit, formState: { errors } } = useForm({
    resolver: zodResolver(registerSchema),
    defaultValues: { timezone: 'America/Bogota' },
  })

  const mutation = useMutation({
    mutationFn: apiAuth.register,
    onSuccess: (data) => {
      setAuth(data.access_token, { email: undefined })
      navigate('/admin')
    },
  })

  const onSubmit = (data) => mutation.mutate(data)

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 w-full max-w-md p-8">
        <div className="text-center mb-8">
          <span className="text-3xl">📅</span>
          <h1 className="mt-2 text-2xl font-bold text-gray-900">Registra tu negocio</h1>
          <p className="mt-1 text-sm text-gray-500">Crea tu sistema de reservas en minutos</p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <Input
            id="business_name"
            label="Nombre del negocio"
            placeholder="Mi Barbería"
            error={errors.business_name?.message}
            {...register('business_name')}
          />
          <div>
            <Input
              id="slug"
              label="URL de reservas"
              placeholder="mi-barberia"
              error={errors.slug?.message}
              {...register('slug')}
            />
            <p className="mt-1 text-xs text-gray-500">
              tureservas.com/b/<strong>mi-barberia</strong>
            </p>
          </div>
          <Input
            id="email"
            label="Tu email"
            type="email"
            placeholder="tu@negocio.com"
            error={errors.email?.message}
            {...register('email')}
          />
          <Input
            id="password"
            label="Contraseña"
            type="password"
            placeholder="Mínimo 8 caracteres"
            error={errors.password?.message}
            {...register('password')}
          />

          {mutation.isError && (
            <p className="text-sm text-red-600 text-center">
              {mutation.error?.response?.data?.detail || 'Error al registrar'}
            </p>
          )}

          <Button
            type="submit"
            loading={mutation.isPending}
            className="w-full justify-center"
          >
            Crear cuenta gratis
          </Button>
        </form>

        <p className="mt-6 text-center text-sm text-gray-500">
          ¿Ya tienes cuenta?{' '}
          <Link to="/login" className="text-primary-600 hover:underline font-medium">
            Inicia sesión
          </Link>
        </p>
      </div>
    </div>
  )
}
