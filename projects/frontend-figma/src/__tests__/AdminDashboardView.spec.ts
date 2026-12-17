import { describe, it, expect, vi, beforeEach } from 'vitest';
import { mount, flushPromises } from '@vue/test-utils';
import { createPinia, setActivePinia } from 'pinia';
import { createRouter, createMemoryHistory } from 'vue-router';
import { createHead } from '@unhead/vue/client';
import AdminDashboardView from '@/views/admin/AdminDashboardView.vue';
import { clickOutsideDirective, currencyDirective, permissionDirective, statusBadgeDirective } from '@/directives';
import { useAuthStore } from '@/stores/auth';

const sampleCampaigns = [
	{
		id: 1,
		name: 'Digital Transformation 2027',
		closes_at: '2027-02-15',
		status: 'Open',
		total_budget: 500000,
		allocated_budget: 45000,
		remaining_budget: 455000,
		submissions_count: 4,
		phases: []
	}
];

const sampleDossiers = [
	{
		id: 1,
		title: 'A',
		budget: 45000,
		timeline: 'Q2 2027',
		status: 'Approved',
		submitted_at: '2026-12-10',
		campaign_id: 1,
		campaign_name: 'Digital Transformation 2027',
		author: { id: 4, name: 'Sophie Martin', initials: 'SM', department: 'Tech' }
	},
	{
		id: 2,
		title: 'B',
		budget: 25000,
		timeline: 'Q2 2027',
		status: 'Rejected',
		submitted_at: '2026-12-11',
		campaign_id: 1,
		campaign_name: 'Digital Transformation 2027',
		author: { id: 5, name: 'Thomas Dupont', initials: 'TD', department: 'Data' }
	},
	{
		id: 3,
		title: 'C',
		budget: 30000,
		timeline: 'Q2 2027',
		status: 'Pending',
		submitted_at: '2026-12-12',
		campaign_id: 1,
		campaign_name: 'Digital Transformation 2027',
		author: { id: 6, name: 'Camille Laurent', initials: 'CL', department: 'Facilities' }
	},
	{
		id: 4,
		title: 'D',
		budget: 20000,
		timeline: 'Q2 2027',
		status: 'Pending',
		submitted_at: '2026-12-13',
		campaign_id: 1,
		campaign_name: 'Digital Transformation 2027',
		author: { id: 7, name: 'Jean Moreau', initials: 'JM', department: 'Ops' }
	}
];

describe('AdminDashboardView unified KPI metrics', () => {
	beforeEach(() => {
		localStorage.clear();
		vi.restoreAllMocks();
	});

	it('computes the exact same acceptance rate for Commission Member and Super Admin (25%)', async () => {
		vi.stubGlobal(
			'fetch',
			vi.fn().mockImplementation(async (url: string) => {
				if (url === '/api/admin/stats') {
					return {
						ok: true,
						status: 200,
						json: async () => ({
							total_submissions: 4,
							approved_count: 1,
							rejected_count: 1,
							pending_count: 2,
							acceptance_rate: 25,
							total_budget: 120000,
							campaigns: sampleCampaigns,
							pending_dossiers: sampleDossiers.slice(2)
						})
					};
				}
				if (url === '/api/campaigns') {
					return { ok: true, status: 200, json: async () => sampleCampaigns };
				}
				if (url.startsWith('/api/dossiers')) {
					return { ok: true, status: 200, json: async () => sampleDossiers };
				}
				return { ok: false, status: 404, json: async () => ({ detail: 'Not found' }) };
			})
		);

		const mountForRole = async (role: 'Super Admin' | 'Commission Member') => {
			const pinia = createPinia();
			setActivePinia(pinia);
			const authStore = useAuthStore();
			authStore.currentUser = {
				id: role === 'Super Admin' ? 1 : 2,
				name: role === 'Super Admin' ? 'Jean-François Moreau' : 'Marie Leclerc',
				email: role === 'Super Admin' ? 'admin@delphes.fr' : 'commission@delphes.fr',
				role,
				roleLabel: role,
				department: 'Direction',
				initials: 'JM',
				managerId: null,
				totpEnabled: false,
				isActive: true
			};
			authStore.accessToken = 'test-cwt';

			const router = createRouter({
				history: createMemoryHistory(),
				routes: [
					{ path: '/', component: { template: '<div />' } },
					{ path: '/admin/dashboard', component: AdminDashboardView },
					{ path: '/admin/dossiers', component: { template: '<div />' } },
					{ path: '/admin/phases', component: { template: '<div />' } },
					{ path: '/admin/users', component: { template: '<div />' } },
					{ path: '/login', component: { template: '<div />' } }
				]
			});
			await router.push('/admin/dashboard');
			await router.isReady();

			const wrapper = mount(AdminDashboardView, {
				global: {
					plugins: [pinia, router, createHead()],
					stubs: { teleport: true },
					directives: {
						'click-outside': clickOutsideDirective,
						currency: currencyDirective,
						permission: permissionDirective,
						'status-badge': statusBadgeDirective
					}
				}
			});
			await flushPromises();
			return wrapper;
		};

		const adminWrapper = await mountForRole('Super Admin');
		const commissionWrapper = await mountForRole('Commission Member');

		expect(adminWrapper.text()).toContain('25%');
		expect(commissionWrapper.text()).toContain('25%');
		expect(adminWrapper.text()).toContain('Comptes');
	});
});
