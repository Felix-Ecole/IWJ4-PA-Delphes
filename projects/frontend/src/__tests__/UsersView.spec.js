import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import UsersView from '../views/admin/UsersView.vue'
import { useAuthStore } from '../stores/auth'

function createTestRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/admin', component: { template: '<div />' } },
      { path: '/admin/dossiers', component: { template: '<div />' } },
      { path: '/admin/phases', component: { template: '<div />' } },
      { path: '/admin/users', component: UsersView },
      { path: '/login', component: { template: '<div />' } },
    ],
  })
}

describe('UsersView (/admin/users)', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.restoreAllMocks()
  })

  it('lists users, creates a new account, and toggles active status via /api/users', async () => {
    const initialUsers = [
      {
        id: 1,
        name: 'Jean-François Morea',
        email: 'admin@delphes.fr',
        initials: 'JM',
        role: 'Super Admin',
        department: 'Administration',
        manager_id: null,
        is_active: true,
      },
      {
        id: 2,
        name: 'Marc Lefèvre',
        email: 'manager@delphes.fr',
        initials: 'ML',
        role: 'Manager',
        department: 'Technology',
        manager_id: null,
        is_active: true,
      },
    ]

    const createdUser = {
      id: 3,
      name: 'Alice Martin',
      email: 'alice@company.com',
      initials: 'AM',
      role: 'Employee',
      department: 'Engineering',
      manager_id: 2,
      is_active: true,
    }

    const fetchMock = vi.fn().mockImplementation(async (url, opts = {}) => {
      if (url === '/api/users' && opts.method === 'GET') {
        return { ok: true, status: 200, json: async () => initialUsers }
      }
      if (url === '/api/users' && opts.method === 'POST') {
        return { ok: true, status: 201, json: async () => createdUser }
      }
      if (url === '/api/users/3' && opts.method === 'PATCH') {
        return {
          ok: true,
          status: 200,
          json: async () => ({ ...createdUser, is_active: false }),
        }
      }
      return { ok: false, status: 404, json: async () => ({ detail: 'Not found' }) }
    })
    vi.stubGlobal('fetch', fetchMock)

    const pinia = createPinia()
    setActivePinia(pinia)
    const authStore = useAuthStore()
    authStore.user = initialUsers[0]
    authStore.accessToken = 'admin-cwt'

    const router = createTestRouter()
    await router.push('/admin/users')
    await router.isReady()

    const wrapper = mount(UsersView, {
      global: { plugins: [pinia, router] },
    })
    await flushPromises()

    expect(wrapper.text()).toContain('Jean-François Morea')
    expect(wrapper.text()).toContain('Marc Lefèvre')

    // Self-deactivation guard: Super Admin row must have Deactivate button disabled
    const initialRows = wrapper.findAll('tbody tr')
    const selfDeactivateBtn = initialRows[0]
      .findAll('button')
      .find((b) => b.text().includes('Deactivate'))
    expect(selfDeactivateBtn.attributes('disabled')).toBeDefined()

    // Open create modal
    const newBtn = wrapper.findAll('button').find((b) => b.text().includes('+ New user'))
    await newBtn.trigger('click')

    const inputs = wrapper.findAll('form input')
    await inputs[0].setValue('Alice Martin')
    await inputs[1].setValue('alice@company.com')
    await inputs[2].setValue('secret123')
    await inputs[3].setValue('Engineering')

    const selects = wrapper.findAll('form select')
    await selects[0].setValue('Employee')
    await selects[1].setValue('2')

    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(fetchMock).toHaveBeenCalledWith(
      '/api/users',
      expect.objectContaining({
        method: 'POST',
        body: JSON.stringify({
          name: 'Alice Martin',
          email: 'alice@company.com',
          password: 'secret123',
          role: 'Employee',
          department: 'Engineering',
          manager_id: 2,
        }),
      }),
    )
    expect(wrapper.text()).toContain('Alice Martin')

    // Toggle active on Alice Martin (row 3)
    const rows = wrapper.findAll('tbody tr')
    const aliceDeactivateBtn = rows[2].findAll('button').find((b) => b.text().includes('Deactivate'))
    await aliceDeactivateBtn.trigger('click')
    await flushPromises()

    expect(fetchMock).toHaveBeenCalledWith(
      '/api/users/3',
      expect.objectContaining({
        method: 'PATCH',
        body: JSON.stringify({ is_active: false }),
      }),
    )
    expect(rows[2].text()).toContain('Inactive')
  })
})
