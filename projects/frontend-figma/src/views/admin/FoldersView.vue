<template>
	<div class="min-h-[100dvh] bg-secondary-highlight flex flex-col">
		<AppHeader title="Tous les dossiers" />

		<div class="flex-1 flex">
			<AppSidebar />

			<main class="flex-1 p-4 sm:p-8 max-w-7xl mx-auto w-full mb-16 lg:mb-0">
				<div class="mb-6">
					<h2 class="text-title-lg sm:text-[32px] font-semibold text-primary tracking-tight">Tous les dossiers</h2>
					<p class="text-text-sm sm:text-text-md text-primary-lighter mt-1">
						{{ filteredDossiers.length }} dossier(s) trouvé(s)
					</p>
				</div>

				<div class="flex flex-col md:flex-row items-stretch md:items-center gap-3 mb-6">
					<div class="relative flex-1">
						<AppInput v-model="searchQuery" placeholder="Rechercher par titre, collaborateur..." icon-left="search" />
					</div>

					<div class="w-full md:w-80">
						<AppSelect v-model="selectedCampaignFilter" :options="campaignFilterOptions" placeholder="Toutes les campagnes" />
					</div>

					<div class="flex items-center gap-2 overflow-x-auto pb-1 md:pb-0 shrink-0">
						<button
							v-for="st in statusFilters"
							:key="st.value"
							type="button"
							:class="[
								'px-3 py-2 rounded-lg text-text-sm font-medium transition-all shrink-0 cursor-pointer',
								activeStatus === st.value
									? 'bg-blue text-white shadow-sm font-semibold'
									: 'bg-white text-primary border border-secondary-dark/30 hover:bg-secondary-lightest'
							]"
							@click="activeStatus = st.value"
						>
							{{ st.label }}
						</button>
					</div>
				</div>

				<div v-if="dossiersStore.loading" class="app-card p-8 text-center text-text-sm text-primary-lighter">
					Chargement des dossiers...
				</div>

				<div v-else class="app-card bg-white overflow-hidden shadow-md">
					<AppTable :columns="dossierColumns" :items="filteredDossiers" row-key="id">
						<template #submittedBy="{ item }">
							<div class="flex items-center gap-3">
								<AppAvatar :name="item.submittedBy.name" :initials="item.submittedBy.initials" size="sm" bg-color="#ACC7FF" />
								<div>
									<p class="font-semibold text-primary text-text-sm leading-tight">{{ item.submittedBy.name }}</p>
									<p class="text-label-sm text-primary-lighter">{{ item.submittedBy.department }}</p>
								</div>
							</div>
						</template>

						<template #campaignTitle="{ item }">
							<span class="text-primary-light text-text-sm">{{ item.campaignTitle }}</span>
						</template>

						<template #projectTitle="{ item }">
							<span class="font-semibold text-primary text-text-sm">{{ item.projectTitle }}</span>
						</template>

						<template #estimatedBudget="{ item }">
							<span class="font-semibold text-primary text-text-sm" v-currency="item.estimatedBudget" />
						</template>

						<template #status="{ item }">
							<AppBadge :variant="item.status" />
						</template>

						<template #actions="{ item }">
							<button
								type="button"
								class="inline-flex items-center gap-1 text-blue hover:text-blue-dark font-semibold text-text-sm transition-colors py-1 px-3 rounded-lg hover:bg-secondary-lightest cursor-pointer"
								@click="$router.push(`/admin/dossiers/${item.id}`)"
							>
								<AppIcon name="eye" :size="16" />
								<span>{{ authStore.isAdmin ? 'Consulter' : 'Instruire' }}</span>
							</button>
						</template>
					</AppTable>
				</div>
			</main>
		</div>

		<AppBottomNav />
	</div>
</template>

<script setup lang="ts">
	import { computed, onMounted, ref, watch } from 'vue';
	import { useRoute } from 'vue-router';
	import { useHead } from '@unhead/vue';
	import { useAuthStore } from '@/stores/auth';
	import { useDossiersStore } from '@/stores/dossiers';
	import { useCampaignsStore } from '@/stores/campaigns';
	import type { TableColumn } from '@/components/molecular/AppTable.vue';
	import AppHeader from '@/components/layout/AppHeader.vue';
	import AppSidebar from '@/components/layout/AppSidebar.vue';
	import AppBottomNav from '@/components/layout/AppBottomNav.vue';
	import AppInput from '@/components/atomic/AppInput.vue';
	import AppSelect from '@/components/atomic/AppSelect.vue';
	import AppAvatar from '@/components/atomic/AppAvatar.vue';
	import AppBadge from '@/components/atomic/AppBadge.vue';
	import AppTable from '@/components/molecular/AppTable.vue';
	import AppIcon from '@/components/atomic/AppIcon.vue';

	useHead({
		title: 'Tous les dossiers — Delphes',
		meta: [{ name: 'description', content: 'Filtrage et instruction des dossiers soumis par campagne et statut.' }]
	});

	const route = useRoute();
	const authStore = useAuthStore();
	const dossiersStore = useDossiersStore();
	const campaignsStore = useCampaignsStore();

	const searchQuery = ref('');
	const selectedCampaignFilter = ref<string>('all');
	const activeStatus = ref<string>('all');

	const statusFilters = [
		{ label: 'Tous', value: 'all' },
		{ label: 'En attente', value: 'Pending' },
		{ label: 'Validés', value: 'Approved' },
		{ label: 'Rejetés', value: 'Rejected' }
	];

	const campaignFilterOptions = computed(() => {
		const list = campaignsStore.campaigns.map((c) => ({
			label: c.title,
			value: String(c.id)
		}));
		return [{ label: 'Toutes les campagnes', value: 'all' }, ...list];
	});

	const syncFiltersFromQuery = () => {
		if (route.query.campaignId) {
			selectedCampaignFilter.value = String(route.query.campaignId);
		}
		if (route.query.status) {
			activeStatus.value = String(route.query.status);
		}
	};

	onMounted(async () => {
		syncFiltersFromQuery();
		await Promise.all([
			campaignsStore.fetchCampaigns().catch(() => {}),
			dossiersStore.fetchDossiers().catch(() => {})
		]);
	});

	watch(
		() => route.query,
		() => {
			syncFiltersFromQuery();
		}
	);

	const dossierColumns: TableColumn[] = [
		{ key: 'submittedBy', label: 'Collaborateur' },
		{ key: 'campaignTitle', label: 'Campagne' },
		{ key: 'projectTitle', label: 'Projet' },
		{ key: 'estimatedBudget', label: 'Budget' },
		{ key: 'status', label: 'Statut' },
		{ key: 'actions', label: '', align: 'right' }
	];

	const filteredDossiers = computed(() => {
		return dossiersStore.dossiers.filter((d) => {
			const q = searchQuery.value.toLowerCase();
			const matchSearch =
				d.projectTitle.toLowerCase().includes(q) ||
				d.submittedBy.name.toLowerCase().includes(q) ||
				d.campaignTitle.toLowerCase().includes(q);
			const matchStatus = activeStatus.value === 'all' || d.status === activeStatus.value;
			const matchCampaign =
				selectedCampaignFilter.value === 'all' || String(d.campaignId) === selectedCampaignFilter.value;
			return matchSearch && matchStatus && matchCampaign;
		});
	});
</script>
