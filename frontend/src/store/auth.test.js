import { describe, it, expect, beforeEach } from 'vitest'
import { act } from '@testing-library/react'

// Reset store between tests
beforeEach(() => {
  localStorage.clear()
})

describe('useAuthStore', () => {
  it('initial state has no token or user', async () => {
    const { useAuthStore } = await import('./auth')
    const state = useAuthStore.getState()
    expect(state.token).toBeNull()
    expect(state.user).toBeNull()
  })

  it('setAuth stores token and user', async () => {
    const { useAuthStore } = await import('./auth')
    act(() => {
      useAuthStore.getState().setAuth('my-token', { email: 'a@a.com' })
    })
    expect(useAuthStore.getState().token).toBe('my-token')
    expect(useAuthStore.getState().user).toEqual({ email: 'a@a.com' })
  })

  it('logout clears token and user', async () => {
    const { useAuthStore } = await import('./auth')
    act(() => {
      useAuthStore.getState().setAuth('my-token', { email: 'a@a.com' })
      useAuthStore.getState().logout()
    })
    expect(useAuthStore.getState().token).toBeNull()
    expect(useAuthStore.getState().user).toBeNull()
  })
})
