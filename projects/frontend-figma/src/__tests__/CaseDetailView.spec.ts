import { describe, it, expect, vi, beforeEach } from 'vitest';
import { mount, flushPromises } from '@vue/test-utils';
import { createPinia, setActivePinia } from 'pinia';
import { createRouter, createMemoryHistory } from 'vue-router';
import { createHead } from '@unhead/vue/client';
import CaseDetailView from '@/views/admin/CaseDetailView.vue';
import { clickOutsideDirective, currencyDirective, permissionDirective, statusBadgeDirective } from '@/directives';
import { useAuthStore } from '@/stores/auth';

describe('CaseDetailView commission phase guards', () => {
	beforeEach(() => {
		localStorage.clear();
		vi.restoreAllMocks();
	});

	it('displays active phase in French and disables approve, reject and comment actions outside review phase', async () => {
		const openingDossier = {
			id: 4,
			title: 'ERP System Upgrade',
			description: 'Upgrade core ERP modules.',
			objectives: ['Consolidate reporting'],
			budget: 85000,
			timeline: 'Q3 2027',
			status: 'Pending',
			submitted_at: '2026-12-10',
			campaign_status: 'Open',
			campaign_active_phase: 'opening',
			campaign: { id: 1, name: 'Digital Transformation 2027', total_budget: 500000, remaining_budget: 500000 },
			author: { id: 7, name: 'Jean Moreau', initials: 'JM', department: 'Operations' },
			attachments: [],
			decisions: []
		};

		vi.stubGlobal(
			'fetch',
			vi.fn().mockResolvedValue({
				ok: true,
				status: 200,
				json: async () => openingDossier
			})
		);

		const pinia = createPinia();
		setActivePinia(pinia);
		const authStore = useAuthStore();
		authStore.currentUser = {
			id: 2,
			name: 'Marie Leclerc',
			email: 'commission@delphes.fr',
			role: 'Commission Member',
			roleLabel: 'Membre de la Commission',
			department: 'Commission',
			initials: 'ML',
			managerId: null,
			totpEnabled: false,
			isActive: true
		};
		authStore.accessToken = 'commission-cwt';

		const router = createRouter({
			history: createMemoryHistory(),
			routes: [
				{ path: '/admin/dashboard', component: { template: '<div />' } },
				{ path: '/admin/dossiers', component: { template: '<div />' } },
				{ path: '/admin/dossiers/:id', component: CaseDetailView },
				{ path: '/login', component: { template: '<div />' } }
			]
		});
		await router.push('/admin/dossiers/4');
		await router.isReady();

		const wrapper = mount(CaseDetailView, {
			global: {
				plugins: [pinia, router, createHead()],
				directives: {
					'click-outside': clickOutsideDirective,
					currency: currencyDirective,
					permission: permissionDirective,
					'status-badge': statusBadgeDirective
				}
			}
		});
		await flushPromises();

		expect(wrapper.text()).toContain('Phase : Ouverture');
		expect(wrapper.text()).toContain('Instruction indisponible');

		const approveBtn = wrapper.findAll('button').find((b) => b.text().includes('Valider le dossier'));
		const rejectBtn = wrapper.findAll('button').find((b) => b.text().includes('Rejeter le dossier'));
		const commentBtn = wrapper.findAll('button').find((b) => b.text().includes('Ajouter un commentaire'));
		expect(approveBtn?.attributes('disabled')).toBeDefined();
		expect(rejectBtn?.attributes('disabled')).toBeDefined();
		expect(commentBtn?.attributes('disabled')).toBeDefined();
	});
});
