<template>
	<div class="min-h-[100dvh] bg-secondary-highlight flex flex-col">
		<AppHeader title="Gestion des phases" />

		<div class="flex-1 flex">
			<AppSidebar />

			<main class="flex-1 p-4 sm:p-8 max-w-5xl mx-auto w-full mb-16 lg:mb-0">
				<div class="mb-8">
					<h2 class="text-title-lg sm:text-[32px] font-semibold text-primary tracking-tight">Gestion des phases</h2>
					<p class="text-text-sm sm:text-text-md text-primary-lighter mt-1">
						Configurez les fenêtres temporelles et les statuts des campagnes.
					</p>
				</div>

				<div class="mb-8 max-w-md">
					<AppSelect v-model="selectedCampaignId" label="Campagne" :options="campaignOptions" placeholder="Sélectionner une campagne..." />
				</div>

				<div class="flex flex-col gap-6 mb-8">
					<div class="app-card p-6 bg-white border-2 border-green/80 shadow-md">
						<div class="flex items-start justify-between gap-4 mb-3">
							<h3 class="text-text-md font-semibold text-primary">Phase d’ouverture</h3>
							<AppBadge :variant="openingStatus" />
						</div>
						<div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
							<AppSelect v-model="openingStatus" label="Statut" :options="phaseStatusOptions" />
							<AppInput v-model="openingStart" label="Date de début" type="date" />
							<AppInput v-model="openingEnd" label="Date de clôture" type="date" />
						</div>
					</div>

					<div class="app-card p-6 bg-white border-2 border-yellow/80 shadow-md">
						<div class="flex items-start justify-between gap-4 mb-3">
							<h3 class="text-text-md font-semibold text-primary">Phase d’instruction</h3>
							<AppBadge :variant="reviewStatus" />
						</div>
						<div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
							<AppSelect v-model="reviewStatus" label="Statut" :options="phaseStatusOptions" />
							<AppInput v-model="reviewStart" label="Date de début" type="date" />
							<AppInput v-model="reviewEnd" label="Date de clôture" type="date" />
						</div>
					</div>

					<div class="app-card p-6 bg-white border-2 border-blue/80 shadow-md">
						<div class="flex items-start justify-between gap-4 mb-3">
							<h3 class="text-text-md font-semibold text-primary">Phase de clôture</h3>
							<AppBadge :variant="closureStatus" />
						</div>
						<div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
							<AppSelect v-model="closureStatus" label="Statut" :options="phaseStatusOptions" />
							<AppInput v-model="closureStart" label="Date de début" type="date" />
							<AppInput v-model="closureEnd" label="Date de clôture" type="date" />
						</div>
					</div>
				</div>

				<div class="flex items-center justify-between pt-2">
					<p v-if="saveError" class="text-text-sm text-red font-semibold">{{ saveError }}</p>
					<p v-else-if="savedSuccess" class="text-text-sm text-green font-semibold flex items-center gap-2">
						<AppIcon name="check-circle" :size="18" />
						<span>Paramètres de phase enregistrés avec succès !</span>
					</p>
					<div v-else />

					<AppButton variant="primary" label="Enregistrer les paramètres" :loading="isSaving" @click="handleSavePhases" />
				</div>
			</main>
		</div>

		<AppBottomNav />
	</div>
</template>

<script setup lang="ts">
	import { computed, onMounted, ref, watch } from 'vue';
	import { useHead } from '@unhead/vue';
	import { translateApiError } from '@/api/mappers';
	import { useCampaignsStore } from '@/stores/campaigns';
	import type { PhaseStatus } from '@/types';
	import AppHeader from '@/components/layout/AppHeader.vue';
	import AppSidebar from '@/components/layout/AppSidebar.vue';
	import AppBottomNav from '@/components/layout/AppBottomNav.vue';
	import AppSelect from '@/components/atomic/AppSelect.vue';
	import AppInput from '@/components/atomic/AppInput.vue';
	import AppBadge from '@/components/atomic/AppBadge.vue';
	import AppButton from '@/components/atomic/AppButton.vue';
	import AppIcon from '@/components/atomic/AppIcon.vue';

	useHead({
		title: 'Gestion des phases — Delphes',
		meta: [{ name: 'description', content: 'Pilotez les phases opening, review et closure des campagnes.' }]
	});

	const campaignsStore = useCampaignsStore();

	const selectedCampaignId = ref<number>(0);
	const openingStatus = ref<PhaseStatus>('Active');
	const openingStart = ref('');
	const openingEnd = ref('');
	const reviewStatus = ref<PhaseStatus>('Upcoming');
	const reviewStart = ref('');
	const reviewEnd = ref('');
	const closureStatus = ref<PhaseStatus>('Upcoming');
	const closureStart = ref('');
	const closureEnd = ref('');

	const isSaving = ref(false);
	const savedSuccess = ref(false);
	const saveError = ref('');

	const phaseStatusOptions = [
		{ label: 'Active', value: 'Active' },
		{ label: 'À venir', value: 'Upcoming' },
		{ label: 'Terminée', value: 'Completed' }
	];

	const campaignOptions = computed(() =>
		campaignsStore.campaigns.map((c) => ({
			label: c.title,
			value: c.id
		}))
	);

	const loadCampaignPhases = (id: number) => {
		const camp = campaignsStore.getCampaignById(id);
		if (!camp) return;
		const byType = new Map(camp.phases.map((p) => [p.type, p]));
		const op = byType.get('opening');
		const rv = byType.get('review');
		const cl = byType.get('closure');
		if (op) {
			openingStatus.value = op.status;
			openingStart.value = op.startDate;
			openingEnd.value = op.endDate;
		}
		if (rv) {
			reviewStatus.value = rv.status;
			reviewStart.value = rv.startDate;
			reviewEnd.value = rv.endDate;
		}
		if (cl) {
			closureStatus.value = cl.status;
			closureStart.value = cl.startDate;
			closureEnd.value = cl.endDate;
		}
	};

	watch(selectedCampaignId, (newId) => {
		if (newId) loadCampaignPhases(Number(newId));
	});

	onMounted(async () => {
		if (campaignsStore.campaigns.length === 0) {
			await campaignsStore.fetchCampaigns().catch(() => {});
		}
		if (campaignsStore.campaigns.length > 0) {
			selectedCampaignId.value = campaignsStore.campaigns[0].id;
			loadCampaignPhases(selectedCampaignId.value);
		}
	});

	const handleSavePhases = async () => {
		if (!selectedCampaignId.value) return;
		isSaving.value = true;
		savedSuccess.value = false;
		saveError.value = '';
		try {
			await campaignsStore.updatePhases(Number(selectedCampaignId.value), [
				{
					type: 'opening',
					status: openingStatus.value,
					start_date: openingStart.value || null,
					end_date: openingEnd.value || null
				},
				{
					type: 'review',
					status: reviewStatus.value,
					start_date: reviewStart.value || null,
					end_date: reviewEnd.value || null
				},
				{
					type: 'closure',
					status: closureStatus.value,
					start_date: closureStart.value || null,
					end_date: closureEnd.value || null
				}
			]);
			await campaignsStore.fetchCampaigns().catch(() => {});
			savedSuccess.value = true;
		} catch (err) {
			saveError.value =
				err instanceof Error ? translateApiError(err.message) : 'Erreur mise à jour des phases';
		} finally {
			isSaving.value = false;
		}
	};
</script>
