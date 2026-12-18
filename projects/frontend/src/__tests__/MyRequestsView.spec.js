import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import MyRequestsView from '../views/employee/MyRequestsView.vue'
import { useAuthStore } from '../stores/auth'

function createTestRouter() {
	return createRouter({
		history: createMemoryHistory(),
		routes: [
			{ path: '/dashboard', component: { template: '<div />' } },
			{ path: '/new-request', component: { template: '<div />' } },
			{ path: '/my-requests', component: MyRequestsView },
		],
	})
}

describe('MyRequestsView (/my-requests)', () => {
	beforeEach(() => {
		localStorage.clear()
		vi.restoreAllMocks()
	})

	it('displays author names for Manager and allows author to inspect, edit and delete Pending opening dossiers', async () => {
		const list = [
			{
				id: 10,
				title: 'Team Automation Tool',
				budget: 15000,
				status: 'Pending',
				submitted_at: '2026-12-12',
				campaign_id: 1,
				campaign_name: 'Digital Transformation 2027',
				campaign_status: 'Open',
				campaign_active_phase: 'opening',
				author: { id: 3, name: 'Marc Lefèvre', initials: 'ML', department: 'Technology' },
			},
			{
				id: 11,
				title: 'Cloud Migration Phase 2',
				budget: 45000,
				status: 'Approved',
				submitted_at: '2026-12-10',
				campaign_id: 3,
				campaign_name: 'Green Initiative Q4 2026',
				campaign_status: 'Closed',
				campaign_active_phase: 'review',
				author: { id: 4, name: 'Sophie Martin', initials: 'SM', department: 'Technology' },
			},
		]

		const detailOwn = {
			...list[0],
			description: 'Automate release workflows.',
			objectives: ['Save 5h per week'],
			timeline: 'Q2 2027',
			campaign: { id: 1, name: 'Digital Transformation 2027', total_budget: 500000, remaining_budget: 500000 },
			attachments: [],
			decisions: [{ id: 1, reviewer_name: 'Marie Leclerc', decision: null, comment: 'Looking promising', created_at: '2026-12-15' }],
		}

		const fetchMock = vi.fn().mockImplementation(async (url, opts = {}) => {
			if (url.startsWith('/api/dossiers') && !url.includes('/10') && opts.method === 'GET') {
				return { ok: true, status: 200, json: async () => list }
			}
			if (url === '/api/dossiers/10' && opts.method === 'GET') {
				return { ok: true, status: 200, json: async () => detailOwn }
			}
			if (url === '/api/dossiers/10' && opts.method === 'PATCH') {
				const body = JSON.parse(opts.body)
				return { ok: true, status: 200, json: async () => ({ ...detailOwn, ...body }) }
			}
			if (url === '/api/dossiers/10' && opts.method === 'DELETE') {
				return { ok: true, status: 204, json: async () => ({}) }
			}
			return { ok: false, status: 404, json: async () => ({ detail: 'Not found' }) }
		})
		vi.stubGlobal('fetch', fetchMock)

		const pinia = createPinia()
		setActivePinia(pinia)
		const authStore = useAuthStore()
		authStore.user = { id: 3, name: 'Marc Lefèvre', role: 'Manager', initials: 'ML' }
		authStore.accessToken = 'manager-cwt'

		const router = createTestRouter()
		await router.push('/my-requests')
		await router.isReady()

		const wrapper = mount(MyRequestsView, {
			global: { plugins: [pinia, router] },
		})
		await flushPromises()

		expect(wrapper.text()).toContain('Sophie Martin')
		expect(wrapper.text()).toContain('Marc Lefèvre')

		// Ouverture du détail du dossier propre (Pending + opening)
		const firstCard = wrapper.findAll('button').find((b) => b.text().includes('Team Automation Tool'))
		await firstCard.trigger('click')
		await flushPromises()

		expect(wrapper.text()).toContain('Looking promising')
		expect(wrapper.text()).toContain('Edit request')
		expect(wrapper.text()).toContain('Delete request')

		// Suppression
		const deleteBtn = wrapper.findAll('button').find((b) => b.text().includes('Delete request'))
		await deleteBtn.trigger('click')
		await flushPromises()

		expect(fetchMock).toHaveBeenCalledWith(
			'/api/dossiers/10',
			expect.objectContaining({ method: 'DELETE' }),
		)
	})
})
