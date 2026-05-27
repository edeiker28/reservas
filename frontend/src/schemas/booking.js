import { z } from 'zod'

export const bookingFormSchema = z.object({
  client_name: z.string().min(1, 'Nombre requerido').max(200),
  client_email: z.string().email('Email inválido'),
  client_phone: z.string().max(20).optional().or(z.literal('')),
  notes: z.string().max(2000).optional(),
})
