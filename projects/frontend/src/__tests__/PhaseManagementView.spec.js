import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import PhaseManagementView from '../views/admin/PhaseManagementView.vue'
import { useAuthStore } from '../stores/auth'

function createTestRouter() {
	return createRouter({
		history: createMemoryHistory(),
		routes: [
			{ path: '/admin', component: { template: '<div />' } },
			{ path: '/admin/dossiers', component: { template: '<div />' } },
			{ path: '/admin/phases', component: PhaseManagementView },
			{ path: '/admin/users', component: { template: '<div />' } },
		],
	})
}

describe('PhaseManagementView (/admin/phases)', () => {
	beforeEach(() => {
		localStorage.clear()
		vi.restoreAllMocks()
	})

	it('updates phase statuses, blocks two simultaneous Active phases, and creates a campaign', async () => {
		const campaigns = [
			{
				id: 1,
				name: 'Digital Transformation 2027',
				closes_at: '2027-02-15',
				status: 'Open',
				total_budget: 500000,
				remaining_budget: 500000,
			},
		]
		const phases = [
			{
				id: 1,
				type: 'opening',
				name: 'Opening phase',
				status: 'Active',
				start_date: '2026-12-01',
				end_date: '2027-02-15',
			},
			{
				id: 2,
				type: 'review',
				name: 'Review phase',
				status: 'Upcoming',
				start_date: '2027-02-16',
				end_date: '2027-03-01',
			},
			{
				id: 3,
				type: 'closure',
				name: 'Closure phase',
				status: 'Upcoming',
				start_date: '2027-03-02',
				end_date: '2027-03-15',
			},
		]

		const fetchMock = vi.fn().mockImplementation(async (url, opts = {}) => {
			if (url === '/api/campaigns' && opts.method === 'GET') {
				return { ok: true, status: 200, json: async () => campaigns }
			}
			if (url === '/api/campaigns/1/phases' && opts.method === 'GET') {
				return { ok: true, status: 200, json: async () => phases }
			}
			if (url === '/api/campaigns/1/phases' && opts.method === 'PUT') {
				const body = JSON.parse(opts.body)
				return {
					ok: true,
					status: 200,
					json: async () =>
						phases.map((p) => {
							const updated = body.phases.find((item) => item.type === p.type)
							return { ...p, ...updated }
						}),
				}
			}
			if (url === '/api/campaigns' && opts.method === 'POST') {
				const body = JSON.parse(opts.body)
				const created = {
					id: 2,
					name: body.name,
					closes_at: body.closes_at,
					status: 'Open',
					total_budget: body.total_budget,
					remaining_budget: body.total_budget,
				}
				campaigns.push(created)
				return { ok: true, status: 201, json: async () => created }
			}
			if (url === '/api/campaigns/2/phases' && opts.method === 'GET') {
				return { ok: true, status: 200, json: async () => phases }
			}
			return { ok: false, status: 404, json: async () => ({ detail: 'Not found' }) }
		})
		vi.stubGlobal('fetch', fetchMock)

		const pinia = createPinia()
		setActivePinia(pinia)
		const authStore = useAuthStore()
		authStore.user = { id: 1, name: 'Jean-François Moreau', role: 'Super Admin', initials: 'JM' }
		authStore.accessToken = 'admin-cwt'

		const router = createTestRouter()
		await router.push('/admin/phases')
		await router.isReady()

		const wrapper = mount(PhaseManagementView, {
			global: { plugins: [pinia, router] },
		})
		await flushPromises()

		const openingSelect = wrapper.find('select[aria-label="Opening phase status"]')
		const reviewSelect = wrapper.find('select[aria-label="Review phase status"]')

		// Garde UI : 2 phases actives simultanément bloque le bouton Save
		await reviewSelect.setValue('Active')
		expect(wrapper.text()).toContain('Only one phase can be Active at a time')
		const saveBtn = wrapper.findAll('button').find((b) => b.text().includes('Save phase settings'))
		expect(saveBtn.attributes('disabled')).toBeDefined()

		// Passage valide : Opening -> Completed, Review -> Active
		await openingSelect.setValue('Completed')
		expect(saveBtn.attributes('disabled')).toBeUndefined()
		await saveBtn.trigger('click')
		await flushPromises()

		expect(fetchMock).toHaveBeenCalledWith(
			'/api/campaigns/1/phases',
			expect.objectContaining({ method: 'PUT' }),
		)
		expect(wrapper.text()).toContain('Phase settings saved.')

		// Création de campagne via modale
		const newBtn = wrapper.findAll('button').find((b) => b.text().includes('+ New campaign'))
		await newBtn.trigger('click')

		const modalInputs = wrapper.findAll('form input')
		await modalInputs[0].setValue('Innovation Q3 2027')
		await modalInputs[1].setValue('2027-09-30')
		await modalInputs[2].setValue('400000')
		await wrapper.find('form').trigger('submit')
		await flushPromises()

		expect(fetchMock).toHaveBeenCalledWith(
			'/api/campaigns',
			expect.objectContaining({
				method: 'POST',
				body: JSON.stringify({
					name: 'Innovation Q3 2027',
					closes_at: '2027-09-30',
					total_budget: 400000,
				}),
			}),
		)
		expect(wrapper.text()).toContain('Innovation Q3 2027')
	})
})
