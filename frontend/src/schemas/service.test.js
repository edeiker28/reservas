import { describe, it, expect } from 'vitest'
import { serviceSchema } from './service'

describe('serviceSchema', () => {
  it('passes with valid data', () => {
    const result = serviceSchema.safeParse({ name: 'Corte', duration_min: 30, price: '15000' })
    expect(result.success).toBe(true)
  })
  it('fails with negative duration', () => {
    const result = serviceSchema.safeParse({ name: 'Corte', duration_min: -1, price: '0' })
    expect(result.success).toBe(false)
  })
  it('fails with empty name', () => {
    const result = serviceSchema.safeParse({ name: '', duration_min: 30, price: '0' })
    expect(result.success).toBe(false)
  })
})
