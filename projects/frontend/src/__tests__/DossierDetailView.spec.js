import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import DossierDetailView from '../views/commission/DossierDetailView.vue'
import { useAuthStore } from '../stores/auth'

const sampleDossier = {
  id: 42,
  title: 'Customer Portal Redesign',
  description: 'Modernize the customer portal.',
  objectives: ['Improve CSAT'],
  budget: 55000,
  status: 'Pending',
  submitted_at: '2025-01-20',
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

describe('DossierDetailView comments (/api/dossiers/{id}/comments)', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.restoreAllMocks()
  })

  it('loads and posts commission comments on a dossier', async () => {
    const initialComments = [
      {
        id: 1,
        reviewer_id: 2,
        reviewer_name: 'Marie Leclerc',
        decision: null,
        comment: 'Initial review note',
        created_at: '2025-01-21T10:00:00Z',
      },
    ]

    const fetchMock = vi.fn().mockImplementation(async (url, opts = {}) => {
      if (url === '/api/dossiers/42' && opts.method === 'GET') {
        return { ok: true, status: 200, json: async () => sampleDossier }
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
            created_at: '2025-01-22T12:00:00Z',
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
    authStore.accessToken = 'commission-jwt'

    const router = createTestRouter()
    await router.push('/commission/dossiers/42')
    await router.isReady()

    const wrapper = mount(DossierDetailView, {
      global: { plugins: [pinia, router] },
    })
    await flushPromises()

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

  it('hides commission comment/decision actions for Super Admin', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockImplementation(async (url) => {
        if (url === '/api/dossiers/42') {
          return { ok: true, status: 200, json: async () => sampleDossier }
        }
        return { ok: true, status: 200, json: async () => [] }
      }),
    )

    const pinia = createPinia()
    setActivePinia(pinia)
    const authStore = useAuthStore()
    authStore.user = { id: 1, name: 'Jean-François Morea', role: 'Super Admin', initials: 'JM' }
    authStore.accessToken = 'admin-jwt'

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
