import { z } from 'zod'

export const serviceSchema = z.object({
  name: z.string().min(1, 'Nombre requerido').max(200),
  duration_min: z.coerce.number().int().min(1, 'Mínimo 1 minuto').max(480, 'Máximo 8 horas'),
  price: z.coerce.string().default('0'),
})
