import { z } from 'zod'

export const loginSchema = z.object({
  email: z.string().email('Email inválido'),
  password: z.string().min(8, 'Mínimo 8 caracteres').max(72),
})

export const registerSchema = z.object({
  business_name: z.string().min(1, 'Nombre requerido').max(200),
  slug: z
    .string()
    .min(3, 'Mínimo 3 caracteres')
    .max(63)
    .regex(/^[a-z0-9]+(-[a-z0-9]+)*$/, 'Solo minúsculas, números y guiones. No puede empezar ni terminar con guión.'),
  timezone: z.string().min(1).default('America/Bogota'),
  email: z.string().email('Email inválido'),
  password: z.string().min(8, 'Mínimo 8 caracteres').max(72),
})
