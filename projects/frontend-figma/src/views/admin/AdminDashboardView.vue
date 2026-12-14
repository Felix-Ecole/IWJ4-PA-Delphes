<template>
	<div class="min-h-[100dvh] bg-secondary-highlight flex flex-col">
		<AppHeader title="Vue d’ensemble" />

		<div class="flex-1 flex">
			<AppSidebar />

			<main class="flex-1 p-4 sm:p-8 max-w-7xl mx-auto w-full mb-16 lg:mb-0">
				<div class="mb-8 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
					<div>
						<h2 class="text-title-lg sm:text-[32px] font-semibold text-primary tracking-tight">Vue d’ensemble</h2>
						<p class="text-text-sm sm:text-text-md text-primary-lighter mt-1">
							Indicateurs consolidés des campagnes d’appels à projets
						</p>
					</div>

					<div class="flex items-center gap-3 self-start sm:self-auto">
						<div class="flex items-center gap-2 bg-yellow-lighter/80 border border-yellow/30 px-4 py-2 rounded-xl text-yellow-dark font-medium text-text-sm shadow-sm">
							<AppIcon name="clock" :size="18" />
							<span>{{ pendingCount }} dossier(s) en attente</span>
						</div>
						<AppButton v-permission="'Super Admin'" variant="primary" label="Nouvelle campagne" icon-left="plus" @click="showCreateModal = true" />
					</div>
				</div>

				<div v-if="errorMsg" class="app-card p-4 mb-6 text-text-sm text-red bg-red-lighter/30">
					{{ errorMsg }}
				</div>

				<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-5 mb-8">
					<AppKpiCard label="Dossiers déposés" :value="totalSubmissions" icon="file-text" type="neutral" />
					<AppKpiCard label="Dossiers validés" :value="approvedCount" icon="check-circle" type="success" />
					<AppKpiCard label="Taux d’acceptation" :value="`${acceptanceRate}%`" icon="trending" type="warning" />
					<AppKpiCard label="Budget total demandé" :value="totalBudget" icon="dollar-sign" type="primary" :is-currency="true" />
				</div>

				<section>
					<div class="flex items-center justify-between mb-4">
						<h3 class="text-label-md font-bold uppercase text-primary-lighter tracking-wider">Ventilation par campagne</h3>
						<span class="text-label-sm text-primary-lighter">Cliquez sur un titre pour filtrer les dossiers en attente</span>
					</div>

					<div class="app-card bg-white overflow-hidden shadow-md">
						<AppTable :columns="campaignColumns" :items="campaigns" row-key="id">
							<template #title="{ item }">
								<router-link
									:to="{ path: '/admin/dossiers', query: { campaignId: String(item.id), status: 'Pending' } }"
									class="font-bold text-blue hover:text-blue-dark hover:underline flex items-center gap-2 cursor-pointer"
								>
									<span>{{ item.title }}</span>
									<AppIcon name="arrow-up-right" :size="14" />
								</router-link>
							</template>

							<template #closesAt="{ item }">
								<span class="text-primary-light">{{ item.closesAt }}</span>
							</template>

							<template #submissionsCount="{ item }">
								<span class="text-primary font-medium">{{ item.submissionsCount }}</span>
							</template>

							<template #remainingBudget="{ item }">
								<span :class="['font-semibold', item.remainingBudget < 0 ? 'text-red' : 'text-green']" v-currency="item.remainingBudget" />
							</template>

							<template #status="{ item }">
								<AppBadge :variant="item.status" />
							</template>
						</AppTable>
					</div>
				</section>
			</main>
		</div>

		<AppModal
			v-model="showCreateModal"
			title="Créer une campagne"
			confirm-label="Créer la campagne"
			@confirm="handleCreateCampaign"
		>
			<div class="flex flex-col gap-4">
				<AppInput v-model="newCamp.name" label="Nom de la campagne" placeholder="Ex. Innovation Q2 2026" required />
				<AppInput v-model="newCamp.closes_at" label="Date de clôture" type="date" required />
				<AppInput v-model.number="newCamp.total_budget" label="Enveloppe budgétaire (€)" type="number" required />
				<p v-if="createError" class="text-label-md text-red">{{ createError }}</p>
			</div>
		</AppModal>

		<AppBottomNav />
	</div>
</template>

<script setup lang="ts">
	import { computed, onMounted, reactive, ref } from 'vue';
	import { useHead } from '@unhead/vue';
	import { mapCampaign } from '@/api/mappers';
	import { useApi } from '@/composables/useApi';
	import { useAuthStore } from '@/stores/auth';
	import { useCampaignsStore } from '@/stores/campaigns';
	import { useDossiersStore } from '@/stores/dossiers';
	import type { ApiAdminStats, Campaign } from '@/types';
	import type { TableColumn } from '@/components/molecular/AppTable.vue';
	import AppHeader from '@/components/layout/AppHeader.vue';
	import AppSidebar from '@/components/layout/AppSidebar.vue';
	import AppBottomNav from '@/components/layout/AppBottomNav.vue';
	import AppKpiCard from '@/components/molecular/AppKpiCard.vue';
	import AppBadge from '@/components/atomic/AppBadge.vue';
	import AppButton from '@/components/atomic/AppButton.vue';
	import AppInput from '@/components/atomic/AppInput.vue';
	import AppModal from '@/components/molecular/AppModal.vue';
	import AppTable from '@/components/molecular/AppTable.vue';
	import AppIcon from '@/components/atomic/AppIcon.vue';

	useHead({
		title: 'Vue d’ensemble Admin — Delphes',
		meta: [{ name: 'description', content: 'Tableau de bord de pilotage des campagnes et budgets Delphes.' }]
	});

	const api = useApi();
	const authStore = useAuthStore();
	const campaignsStore = useCampaignsStore();
	const dossiersStore = useDossiersStore();

	const stats = ref<ApiAdminStats | null>(null);
	const errorMsg = ref('');
	const showCreateModal = ref(false);
	const createError = ref('');
	const newCamp = reactive({ name: '', closes_at: '', total_budget: 100000 });

	const loadDashboard = async () => {
		errorMsg.value = '';
		try {
			if (authStore.isAdmin) {
				stats.value = await api.get<ApiAdminStats>('/admin/stats');
			} else {
				await Promise.all([campaignsStore.fetchCampaigns(), dossiersStore.fetchDossiers()]);
			}
		} catch (err) {
			errorMsg.value = err instanceof Error ? err.message : 'Erreur chargement tableau de bord';
		}
	};

	onMounted(loadDashboard);

	const totalSubmissions = computed(() => stats.value?.total_submissions ?? dossiersStore.totalSubmissions);
	const approvedCount = computed(() => stats.value?.approved_count ?? dossiersStore.approvedDossiers.length);
	const pendingCount = computed(() => stats.value?.pending_count ?? dossiersStore.pendingDossiers.length);
	const acceptanceRate = computed(() => stats.value?.acceptance_rate ?? dossiersStore.acceptanceRate);
	const totalBudget = computed(() => stats.value?.total_budget ?? dossiersStore.totalBudgetRequested);
	const campaigns = computed<Campaign[]>(() =>
		stats.value ? stats.value.campaigns.map(mapCampaign) : campaignsStore.campaigns
	);

	const handleCreateCampaign = async () => {
		createError.value = '';
		if (!newCamp.name.trim() || !newCamp.closes_at || newCamp.total_budget <= 0) {
			createError.value = 'Tous les champs sont requis avec un budget > 0.';
			return;
		}
		try {
			await campaignsStore.createCampaign({
				name: newCamp.name.trim(),
				closes_at: newCamp.closes_at,
				total_budget: Number(newCamp.total_budget)
			});
			showCreateModal.value = false;
			newCamp.name = '';
			await loadDashboard();
		} catch (err) {
			createError.value = err instanceof Error ? err.message : 'Erreur création campagne';
		}
	};

	const campaignColumns: TableColumn[] = [
		{ key: 'title', label: 'Campagne' },
		{ key: 'closesAt', label: 'Clôture' },
		{ key: 'submissionsCount', label: 'Candidatures' },
		{ key: 'remainingBudget', label: 'Budget restant' },
		{ key: 'status', label: 'Statut', align: 'right' }
	];
</script>
