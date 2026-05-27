import { describe, it, expect } from 'vitest'
import { loginSchema, registerSchema } from './auth'

describe('loginSchema', () => {
  it('passes with valid email and password', () => {
    const result = loginSchema.safeParse({ email: 'a@b.com', password: 'pass1234' })
    expect(result.success).toBe(true)
  })

  it('fails with invalid email', () => {
    const result = loginSchema.safeParse({ email: 'not-email', password: 'pass1234' })
    expect(result.success).toBe(false)
  })

  it('fails with short password', () => {
    const result = loginSchema.safeParse({ email: 'a@b.com', password: 'short' })
    expect(result.success).toBe(false)
  })
})

describe('registerSchema', () => {
  it('passes with valid data', () => {
    const result = registerSchema.safeParse({
      business_name: 'Mi Barbería',
      slug: 'mi-barberia',
      email: 'a@b.com',
      password: 'securepass',
      timezone: 'America/Bogota',
    })
    expect(result.success).toBe(true)
  })

  it('fails with invalid slug (uppercase)', () => {
    const result = registerSchema.safeParse({
      business_name: 'Test',
      slug: 'Mi-Slug',
      email: 'a@b.com',
      password: 'securepass',
    })
    expect(result.success).toBe(false)
  })

  it('fails with slug too short', () => {
    const result = registerSchema.safeParse({
      business_name: 'Test',
      slug: 'ab',
      email: 'a@b.com',
      password: 'securepass',
    })
    expect(result.success).toBe(false)
  })
})
