import { describe, it, expect, vi, beforeEach } from 'vitest';
import { mount, flushPromises } from '@vue/test-utils';
import { createPinia, setActivePinia } from 'pinia';
import { createRouter, createMemoryHistory } from 'vue-router';
import AppHeader from '@/components/layout/AppHeader.vue';
import { clickOutsideDirective, permissionDirective, statusBadgeDirective } from '@/directives';
import { useAuthStore } from '@/stores/auth';

vi.mock('qrcode', () => ({
	default: {
		toDataURL: vi.fn().mockResolvedValue('data:image/png;base64,MOCKQR')
	}
}));

describe('AppHeader dropdowns & 2FA modal', () => {
	beforeEach(() => {
		localStorage.clear();
		vi.restoreAllMocks();
	});

	it('opens notifications and profile dropdowns reliably without immediate click-outside closure and disables 2FA', async () => {
		const fetchMock = vi.fn().mockImplementation(async (url, opts = {}) => {
			if (url === '/api/auth/totp/disable' && opts.method === 'POST') {
				return { ok: true, status: 200, json: async () => ({ totp_enabled: false }) };
			}
			return { ok: false, status: 404, json: async () => ({ detail: 'Not found' }) };
		});
		vi.stubGlobal('fetch', fetchMock);

		const pinia = createPinia();
		setActivePinia(pinia);
		const authStore = useAuthStore();
		authStore.currentUser = {
			id: 4,
			name: 'Sophie Martin',
			email: 'sophie.martin@company.com',
			role: 'Employee',
			roleLabel: 'Collaborateur',
			department: 'Technology',
			initials: 'SM',
			managerId: 3,
			totpEnabled: true,
			isActive: true
		};
		authStore.accessToken = 'emp-cwt';

		const router = createRouter({
			history: createMemoryHistory(),
			routes: [
				{ path: '/', component: { template: '<div />' } },
				{ path: '/login', component: { template: '<div />' } },
				{ path: '/design-system', component: { template: '<div />' } }
			]
		});

		const wrapper = mount(AppHeader, {
			props: { title: 'Tableau de bord' },
			global: {
				plugins: [pinia, router],
				stubs: { teleport: true },
				directives: {
					'click-outside': clickOutsideDirective,
					permission: permissionDirective,
					'status-badge': statusBadgeDirective
				}
			},
			attachTo: document.body
		});

		// Clic Notifications : le menu reste ouvert
		await wrapper.find('button[title="Notifications"]').trigger('click');
		await flushPromises();
		expect(wrapper.text()).toContain('Aucune notification pour le moment.');

		// Clic Profil : ouvre le menu profil et affiche Sécurité 2FA
		await wrapper.find('button[aria-label="Menu profil"]').trigger('click');
		await flushPromises();
		expect(wrapper.text()).toContain('Sécurité 2FA');

		// Ouvre la modale 2FA (mode désactivation car totpEnabled=true)
		const totpBtn = wrapper.findAll('button').find((b) => b.text().includes('Sécurité 2FA'));
		await totpBtn!.trigger('click');
		await flushPromises();

		const pwdInput = document.body.querySelector('input[type="password"]') as HTMLInputElement;
		expect(pwdInput).toBeTruthy();

		// Désactive la 2FA via l'API
		const modalInput = wrapper.find('input[type="password"]');
		await modalInput.setValue('delphes-dev-password');
		const confirmBtn = wrapper.findAll('button').find((b) => b.text().includes('Désactiver la 2FA'));
		await confirmBtn!.trigger('click');
		await flushPromises();

		expect(fetchMock).toHaveBeenCalledWith(
			'/api/auth/totp/disable',
			expect.objectContaining({
				method: 'POST',
				body: JSON.stringify({ password: 'delphes-dev-password' })
			})
		);
		expect(authStore.currentUser?.totpEnabled).toBe(false);
		wrapper.unmount();
	});
});
