import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation } from '@tanstack/react-query'
import { useNavigate, Link } from 'react-router-dom'
import { loginSchema } from '@/schemas/auth'
import { apiAuth } from '@/api/auth'
import { useAuthStore } from '@/store/auth'
import Input from '@/components/ui/Input'
import Button from '@/components/ui/Button'

export default function LoginPage() {
  const navigate = useNavigate()
  const { setAuth } = useAuthStore()

  const { register, handleSubmit, formState: { errors } } = useForm({
    resolver: zodResolver(loginSchema),
  })

  const mutation = useMutation({
    mutationFn: apiAuth.login,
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
          <h1 className="mt-2 text-2xl font-bold text-gray-900">Iniciar sesión</h1>
          <p className="mt-1 text-sm text-gray-500">Accede a tu panel de reservas</p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <Input
            id="email"
            label="Email"
            type="email"
            placeholder="tu@negocio.com"
            error={errors.email?.message}
            {...register('email')}
          />
          <Input
            id="password"
            label="Contraseña"
            type="password"
            placeholder="••••••••"
            error={errors.password?.message}
            {...register('password')}
          />

          {mutation.isError && (
            <p className="text-sm text-red-600 text-center">
              {mutation.error?.response?.data?.detail || 'Credenciales incorrectas'}
            </p>
          )}

          <Button
            type="submit"
            loading={mutation.isPending}
            className="w-full justify-center"
          >
            Entrar
          </Button>
        </form>

        <p className="mt-6 text-center text-sm text-gray-500">
          ¿No tienes cuenta?{' '}
          <Link to="/register" className="text-primary-600 hover:underline font-medium">
            Registra tu negocio
          </Link>
        </p>
      </div>
    </div>
  )
}
