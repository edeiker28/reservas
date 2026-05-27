import { describe, it, expect } from 'vitest'
import { bookingFormSchema } from './booking'

describe('bookingFormSchema', () => {
  it('passes with valid data', () => {
    const result = bookingFormSchema.safeParse({
      client_name: 'Juan Pérez',
      client_email: 'juan@example.com',
      client_phone: '3001234567',
    })
    expect(result.success).toBe(true)
  })
  it('fails with empty name', () => {
    const result = bookingFormSchema.safeParse({ client_name: '', client_email: 'a@b.com' })
    expect(result.success).toBe(false)
  })
  it('fails with invalid email', () => {
    const result = bookingFormSchema.safeParse({ client_name: 'Juan', client_email: 'not-email' })
    expect(result.success).toBe(false)
  })
  it('passes without phone (optional)', () => {
    const result = bookingFormSchema.safeParse({ client_name: 'Juan', client_email: 'a@b.com' })
    expect(result.success).toBe(true)
  })
})
