import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import TotpEnrollModal from '../components/auth/TotpEnrollModal.vue'
import { useAuthStore } from '../stores/auth'

describe('TotpEnrollModal disable 2FA flow', () => {
	beforeEach(() => {
		localStorage.clear()
		vi.restoreAllMocks()
	})

	it('calls POST /api/auth/totp/disable with password when 2FA is already enabled', async () => {
		const fetchMock = vi.fn().mockImplementation(async (url, opts = {}) => {
			if (url === '/api/auth/totp/disable' && opts.method === 'POST') {
				return { ok: true, status: 200, json: async () => ({ totp_enabled: false }) }
			}
			return { ok: false, status: 404, json: async () => ({ detail: 'Not found' }) }
		})
		vi.stubGlobal('fetch', fetchMock)

		const pinia = createPinia()
		setActivePinia(pinia)
		const authStore = useAuthStore()
		authStore.user = {
			id: 4,
			name: 'Sophie Martin',
			role: 'Employee',
			totp_enabled: true,
		}
		authStore.accessToken = 'emp-cwt'

		const router = createRouter({
			history: createMemoryHistory(),
			routes: [{ path: '/', component: { template: '<div />' } }],
		})

		const wrapper = mount(TotpEnrollModal, {
			props: { open: false },
			global: {
				plugins: [pinia, router],
				stubs: { Teleport: true },
			},
		})

		await wrapper.setProps({ open: true })
		await flushPromises()

		expect(wrapper.text()).toContain('currently enabled')
		await wrapper.find('input[type="password"]').setValue('delphes-dev-password')
		await wrapper.find('form').trigger('submit')
		await flushPromises()

		expect(fetchMock).toHaveBeenCalledWith(
			'/api/auth/totp/disable',
			expect.objectContaining({
				method: 'POST',
				body: JSON.stringify({ password: 'delphes-dev-password' }),
			}),
		)
		expect(authStore.user.totp_enabled).toBe(false)
		expect(wrapper.text()).toContain('has been disabled')
	})
})
