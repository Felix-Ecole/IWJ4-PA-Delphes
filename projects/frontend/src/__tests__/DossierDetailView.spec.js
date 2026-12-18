import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import DossierDetailView from '../views/commission/DossierDetailView.vue'
import { useAuthStore } from '../stores/auth'

const reviewableDossier = {
	id: 42,
	title: 'Customer Portal Redesign',
	description: 'Modernize the customer portal.',
	objectives: ['Improve CSAT'],
	budget: 55000,
	status: 'Pending',
	submitted_at: '2026-12-10',
	campaign_status: 'Closed',
	campaign_active_phase: 'review',
	author: { id: 6, name: 'Pierre Dubois', initials: 'PD', department: 'Marketing' },
	campaign: { id: 3, name: 'Green Initiative', total_budget: 300000, remaining_budget: 245000 },
	attachments: [],
}

function createTestRouter() {
	return createRouter({
		history: createMemoryHistory(),
		routes: [
			{ path: '/commission', component: { template: '<div />' } },
			{ path: '/commission/dossiers', component: { template: '<div />' } },
			{ path: '/commission/dossiers/:id', component: DossierDetailView },
			{ path: '/commission/approved', component: { template: '<div />' } },
			{ path: '/admin', component: { template: '<div />' } },
			{ path: '/admin/dossiers', component: { template: '<div />' } },
			{ path: '/admin/phases', component: { template: '<div />' } },
			{ path: '/admin/users', component: { template: '<div />' } },
		],
	})
}

describe('DossierDetailView comments & phase guards', () => {
	beforeEach(() => {
		localStorage.clear()
		vi.restoreAllMocks()
	})

	it('loads and posts commission comments on a dossier in review phase', async () => {
		const initialComments = [
			{
				id: 1,
				reviewer_id: 2,
				reviewer_name: 'Marie Leclerc',
				decision: null,
				comment: 'Initial review note',
				created_at: '2026-12-14T10:00:00Z',
			},
		]

		const fetchMock = vi.fn().mockImplementation(async (url, opts = {}) => {
			if (url === '/api/dossiers/42' && opts.method === 'GET') {
				return { ok: true, status: 200, json: async () => reviewableDossier }
			}
			if (url === '/api/dossiers/42/comments' && opts.method === 'GET') {
				return { ok: true, status: 200, json: async () => initialComments }
			}
			if (url === '/api/dossiers/42/comments' && opts.method === 'POST') {
				return {
					ok: true,
					status: 201,
					json: async () => ({
						id: 2,
						reviewer_id: 2,
						reviewer_name: 'Marie Leclerc',
						decision: null,
						comment: 'Budget breakdown looks solid.',
						created_at: '2026-12-15T12:00:00Z',
					}),
				}
			}
			return { ok: false, status: 404, json: async () => ({ detail: 'Not found' }) }
		})
		vi.stubGlobal('fetch', fetchMock)

		const pinia = createPinia()
		setActivePinia(pinia)
		const authStore = useAuthStore()
		authStore.user = { id: 2, name: 'Marie Leclerc', role: 'Commission Member', initials: 'ML' }
		authStore.accessToken = 'commission-cwt'

		const router = createTestRouter()
		await router.push('/commission/dossiers/42')
		await router.isReady()

		const wrapper = mount(DossierDetailView, {
			global: { plugins: [pinia, router] },
		})
		await flushPromises()

		expect(wrapper.text()).toContain('Phase: Review')
		expect(wrapper.text()).toContain('Initial review note')
		expect(wrapper.text()).toContain('Post comment')

		await wrapper.find('textarea').setValue('Budget breakdown looks solid.')
		const postBtn = wrapper.findAll('button').find((b) => b.text().includes('Post comment'))
		await postBtn.trigger('click')
		await flushPromises()

		expect(fetchMock).toHaveBeenCalledWith(
			'/api/dossiers/42/comments',
			expect.objectContaining({
				method: 'POST',
				body: JSON.stringify({ comment: 'Budget breakdown looks solid.' }),
			}),
		)
		expect(wrapper.text()).toContain('Budget breakdown looks solid.')
	})

	it('disables approve, reject and comment actions with a warning banner outside review phase', async () => {
		const openingDossier = {
			...reviewableDossier,
			campaign_status: 'Open',
			campaign_active_phase: 'opening',
		}
		vi.stubGlobal(
			'fetch',
			vi.fn().mockImplementation(async (url) => {
				if (url === '/api/dossiers/42') {
					return { ok: true, status: 200, json: async () => openingDossier }
				}
				return { ok: true, status: 200, json: async () => [] }
			}),
		)

		const pinia = createPinia()
		setActivePinia(pinia)
		const authStore = useAuthStore()
		authStore.user = { id: 2, name: 'Marie Leclerc', role: 'Commission Member', initials: 'ML' }
		authStore.accessToken = 'commission-cwt'

		const router = createTestRouter()
		await router.push('/commission/dossiers/42')
		await router.isReady()

		const wrapper = mount(DossierDetailView, {
			global: { plugins: [pinia, router] },
		})
		await flushPromises()

		expect(wrapper.text()).toContain('Phase: Opening')
		expect(wrapper.text()).toContain('Review actions unavailable')
		expect(wrapper.find('textarea').attributes('disabled')).toBeDefined()

		const approveBtn = wrapper.findAll('button').find((b) => b.text().includes('Approve dossier'))
		const rejectBtn = wrapper.findAll('button').find((b) => b.text().includes('Reject dossier'))
		const postBtn = wrapper.findAll('button').find((b) => b.text().includes('Post comment'))
		expect(approveBtn.attributes('disabled')).toBeDefined()
		expect(rejectBtn.attributes('disabled')).toBeDefined()
		expect(postBtn.attributes('disabled')).toBeDefined()
	})

	it('hides commission comment/decision actions for Super Admin', async () => {
		vi.stubGlobal(
			'fetch',
			vi.fn().mockImplementation(async (url) => {
				if (url === '/api/dossiers/42') {
					return { ok: true, status: 200, json: async () => reviewableDossier }
				}
				return { ok: true, status: 200, json: async () => [] }
			}),
		)

		const pinia = createPinia()
		setActivePinia(pinia)
		const authStore = useAuthStore()
		authStore.user = { id: 1, name: 'Jean-François Moreau', role: 'Super Admin', initials: 'JM' }
		authStore.accessToken = 'admin-cwt'

		const router = createTestRouter()
		await router.push('/commission/dossiers/42')
		await router.isReady()

		const wrapper = mount(DossierDetailView, {
			global: { plugins: [pinia, router] },
		})
		await flushPromises()

		expect(wrapper.text()).toContain('Customer Portal Redesign')
		expect(wrapper.find('textarea').exists()).toBe(false)
		expect(wrapper.text()).not.toContain('Approve dossier')
	})
})
