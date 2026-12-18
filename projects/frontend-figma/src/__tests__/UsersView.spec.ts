import { describe, it, expect, vi, beforeEach } from 'vitest';
import { mount, flushPromises } from '@vue/test-utils';
import { createPinia, setActivePinia } from 'pinia';
import { createRouter, createMemoryHistory } from 'vue-router';
import { createHead } from '@unhead/vue/client';
import UsersView from '@/views/admin/UsersView.vue';
import { clickOutsideDirective, permissionDirective, statusBadgeDirective } from '@/directives';
import { useAuthStore } from '@/stores/auth';

describe('UsersView self-deactivation guard', () => {
	beforeEach(() => {
		localStorage.clear();
		vi.restoreAllMocks();
	});

	it('disables the Désactiver button on the logged-in Super Admin row', async () => {
		const users = [
			{
				id: 1,
				email: 'admin@delphes.fr',
				name: 'Jean-François Moreau',
				initials: 'JM',
				role: 'Super Admin',
				department: 'Administration',
				manager_id: null,
				totp_enabled: false,
				is_active: true,
				created_at: '2026-12-01T00:00:00Z'
			},
			{
				id: 2,
				email: 'manager@delphes.fr',
				name: 'Marc Lefèvre',
				initials: 'ML',
				role: 'Manager',
				department: 'Technology',
				manager_id: null,
				totp_enabled: false,
				is_active: true,
				created_at: '2026-12-01T00:00:00Z'
			}
		];

		vi.stubGlobal(
			'fetch',
			vi.fn().mockResolvedValue({
				ok: true,
				status: 200,
				json: async () => users
			})
		);

		const pinia = createPinia();
		setActivePinia(pinia);
		const authStore = useAuthStore();
		authStore.currentUser = {
			id: 1,
			email: 'admin@delphes.fr',
			name: 'Jean-François Moreau',
			initials: 'JM',
			role: 'Super Admin',
			roleLabel: 'Super Administrateur',
			department: 'Administration',
			managerId: null,
			totpEnabled: false,
			isActive: true
		};
		authStore.accessToken = 'admin-cwt';

		const router = createRouter({
			history: createMemoryHistory(),
			routes: [
				{ path: '/', component: { template: '<div />' } },
				{ path: '/admin/dashboard', component: { template: '<div />' } },
				{ path: '/admin/dossiers', component: { template: '<div />' } },
				{ path: '/admin/phases', component: { template: '<div />' } },
				{ path: '/admin/users', component: UsersView },
				{ path: '/login', component: { template: '<div />' } }
			]
		});
		await router.push('/admin/users');
		await router.isReady();

		const wrapper = mount(UsersView, {
			global: {
				plugins: [pinia, router, createHead()],
				stubs: { teleport: true },
				directives: {
					'click-outside': clickOutsideDirective,
					permission: permissionDirective,
					'status-badge': statusBadgeDirective
				}
			}
		});
		await flushPromises();

		const rows = wrapper.findAll('tbody tr');
		const selfBtn = rows[0].findAll('button').find((b) => b.text().includes('Désactiver'));
		const otherBtn = rows[1].findAll('button').find((b) => b.text().includes('Désactiver'));
		expect(selfBtn?.attributes('disabled')).toBeDefined();
		expect(otherBtn?.attributes('disabled')).toBeUndefined();
	});
});
