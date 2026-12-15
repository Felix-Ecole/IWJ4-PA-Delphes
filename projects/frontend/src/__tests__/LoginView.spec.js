import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import LoginView from '../views/auth/LoginView.vue'

function createTestRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/login', component: LoginView },
      { path: '/dashboard', component: { template: '<div />' } },
    ],
  })
}

describe('LoginView password reset flow', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.restoreAllMocks()
  })

  it('requests forgot-password email and resets password with token', async () => {
    const fetchMock = vi.fn().mockImplementation(async (url) => {
      if (url === '/api/auth/forgot-password') {
        return {
          ok: true,
          status: 200,
          json: async () => ({ message: 'Reset link sent.' }),
        }
      }
      if (url === '/api/auth/reset-password') {
        return {
          ok: true,
          status: 200,
          json: async () => ({ message: 'Password updated.' }),
        }
      }
      return { ok: false, status: 404, json: async () => ({ detail: 'Not found' }) }
    })
    vi.stubGlobal('fetch', fetchMock)

    const pinia = createPinia()
    setActivePinia(pinia)
    const router = createTestRouter()
    await router.push('/login')
    await router.isReady()

    const wrapper = mount(LoginView, {
      global: { plugins: [pinia, router] },
    })

    const forgotBtn = wrapper.findAll('button').find((b) => b.text().includes('Forgot password?'))
    await forgotBtn.trigger('click')
    await wrapper.find('input[type="email"]').setValue('sophie.martin@company.com')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(fetchMock).toHaveBeenCalledWith(
      '/api/auth/forgot-password',
      expect.objectContaining({
        method: 'POST',
        body: JSON.stringify({ email: 'sophie.martin@company.com' }),
      }),
    )
    expect(wrapper.text()).toContain('Reset link sent.')

    const haveTokenBtn = wrapper.findAll('button').find((b) => b.text().includes('I have a token'))
    await haveTokenBtn.trigger('click')
    await wrapper.find('input[type="text"]').setValue('reset-jwt-token-123')
    await wrapper.find('input[type="password"]').setValue('new-secret-123')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(fetchMock).toHaveBeenCalledWith(
      '/api/auth/reset-password',
      expect.objectContaining({
        method: 'POST',
        body: JSON.stringify({ token: 'reset-jwt-token-123', new_password: 'new-secret-123' }),
      }),
    )
    expect(wrapper.text()).toContain('Password updated.')
  })
})
