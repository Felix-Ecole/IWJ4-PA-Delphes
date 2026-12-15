import { describe, it, expect, vi, beforeEach } from 'vitest';
import { mount, flushPromises } from '@vue/test-utils';
import { createPinia, setActivePinia } from 'pinia';
import { createRouter, createMemoryHistory } from 'vue-router';
import { createHead } from '@unhead/vue/client';
import LoginView from '@/views/auth/LoginView.vue';

function createTestRouter() {
	return createRouter({
		history: createMemoryHistory(),
		routes: [
			{ path: '/login', component: LoginView },
			{ path: '/dashboard', component: { template: '<div />' } },
			{ path: '/admin/dashboard', component: { template: '<div />' } },
			{ path: '/design-system', component: { template: '<div />' } }
		]
	});
}

describe('LoginView (frontend-figma) password reset flow', () => {
	beforeEach(() => {
		localStorage.clear();
		vi.restoreAllMocks();
	});

	it('sends forgot-password request and confirms reset with token', async () => {
		const fetchMock = vi.fn().mockImplementation(async (url) => {
			if (url === '/api/auth/forgot-password') {
				return { ok: true, status: 200, json: async () => ({ message: 'Email envoyé.' }) };
			}
			if (url === '/api/auth/reset-password') {
				return { ok: true, status: 200, json: async () => ({ message: 'Mot de passe mis à jour.' }) };
			}
			return { ok: false, status: 404, json: async () => ({ detail: 'Not found' }) };
		});
		vi.stubGlobal('fetch', fetchMock);

		const pinia = createPinia();
		setActivePinia(pinia);
		const head = createHead();
		const router = createTestRouter();
		await router.push('/login');
		await router.isReady();

		const wrapper = mount(LoginView, {
			global: { plugins: [pinia, router, head] }
		});

		const forgotBtn = wrapper.findAll('button').find((b) => b.text().includes('Mot de passe oublié'));
		await forgotBtn!.trigger('click');
		await wrapper.find('input[type="email"]').setValue('sophie.martin@company.com');
		await wrapper.find('form').trigger('submit');
		await flushPromises();

		expect(fetchMock).toHaveBeenCalledWith(
			'/api/auth/forgot-password',
			expect.objectContaining({
				method: 'POST',
				body: JSON.stringify({ email: 'sophie.martin@company.com' })
			})
		);
		expect(wrapper.text()).toContain('Email envoyé.');

		const tokenBtn = wrapper.findAll('button').find((b) => b.text().includes('J’ai déjà un jeton'));
		await tokenBtn!.trigger('click');
		await wrapper.find('input[type="text"]').setValue('reset-token-figma-123');
		await wrapper.find('input[type="password"]').setValue('secret-new-456');
		await wrapper.find('form').trigger('submit');
		await flushPromises();

		expect(fetchMock).toHaveBeenCalledWith(
			'/api/auth/reset-password',
			expect.objectContaining({
				method: 'POST',
				body: JSON.stringify({ token: 'reset-token-figma-123', new_password: 'secret-new-456' })
			})
		);
		expect(wrapper.text()).toContain('Mot de passe mis à jour.');
	});
});
