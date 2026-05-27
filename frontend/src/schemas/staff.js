import { z } from 'zod'

export const staffSchema = z.object({
  name: z.string().min(1, 'Nombre requerido').max(200),
  email: z.string().email('Email inválido').optional().or(z.literal('')),
})
