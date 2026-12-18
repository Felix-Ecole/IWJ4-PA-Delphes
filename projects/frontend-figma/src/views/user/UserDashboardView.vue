<template>
	<div class="min-h-[100dvh] bg-secondary-highlight flex flex-col">
		<AppHeader title="Tableau de bord" />

		<div class="flex-1 flex">
			<AppSidebar />

			<main class="flex-1 p-4 sm:p-8 max-w-5xl mx-auto w-full mb-16 lg:mb-0">
				<div class="mb-8">
					<h2 class="text-title-lg sm:text-[32px] font-semibold text-primary tracking-tight">
						Bonjour {{ authStore.currentUser?.name.split(' ')[0] || 'Collaborateur' }}
					</h2>
					<p class="text-text-sm sm:text-text-md text-primary-lighter mt-2">
						Voici les campagnes d’appels à projets actuellement disponibles.
					</p>

					<div class="mt-5">
						<AppButton variant="primary" label="Déposer une demande de projet" icon-left="plus" @click="$router.push('/submit-request')" />
					</div>
				</div>

				<section>
					<h3 class="text-label-md font-bold uppercase text-primary-lighter tracking-wider mb-4">
						Campagnes
					</h3>

					<div v-if="campaignsStore.loading" class="app-card p-8 text-center text-text-sm text-primary-lighter">
						Chargement des campagnes...
					</div>

					<div v-else-if="campaignsStore.error" class="app-card p-6 text-text-sm text-red bg-red-lighter/30">
						{{ campaignsStore.error }}
					</div>

					<div v-else class="flex flex-col gap-4">
						<AppCampaignCard
							v-for="camp in campaignsStore.campaigns"
							:key="camp.id"
							:campaign="camp"
							@select="handleSelectCampaign"
						/>
						<div v-if="campaignsStore.campaigns.length === 0" class="app-card p-8 text-center text-text-sm text-primary-lighter">
							Aucune campagne disponible pour le moment.
						</div>
					</div>
				</section>
			</main>
		</div>

		<!-- Modale d'information pour les campagnes clôturées ou archivées -->
		<AppModal
			v-model="showDetailModal"
			:title="inspectedCampaign?.title || 'Détails de la campagne'"
			confirm-label="Fermer"
			:show-cancel="false"
			@confirm="showDetailModal = false"
		>
			<div v-if="inspectedCampaign" class="flex flex-col gap-4 text-text-sm">
				<div class="flex flex-wrap items-center gap-2">
					<AppBadge :variant="inspectedCampaign.status" />
					<AppBadge v-if="inspectedActivePhase" variant="info" :label="`Phase : ${inspectedActivePhase}`" />
				</div>

				<div class="p-3 rounded-xl bg-yellow-lighter/70 border border-yellow/40 text-yellow-dark text-label-md">
					{{ inspectedPhaseNotice }}
				</div>

				<div class="divide-y divide-secondary-light/60">
					<div class="py-2 flex justify-between">
						<span class="text-primary-lighter">Date de clôture</span>
						<span class="font-semibold text-primary">{{ inspectedCampaign.closesAt }}</span>
					</div>
					<div class="py-2 flex justify-between">
						<span class="text-primary-lighter">Enveloppe totale</span>
						<span class="font-semibold text-primary" v-currency="inspectedCampaign.budgetEnvelope" />
					</div>
					<div class="py-2 flex justify-between">
						<span class="text-primary-lighter">Budget restant</span>
						<span class="font-semibold text-green" v-currency="inspectedCampaign.remainingBudget" />
					</div>
					<div class="py-2 flex justify-between">
						<span class="text-primary-lighter">Candidatures déposées</span>
						<span class="font-semibold text-primary">{{ inspectedCampaign.submissionsCount }}</span>
					</div>
				</div>
			</div>
		</AppModal>

		<AppBottomNav />
	</div>
</template>

<script setup lang="ts">
	import { computed, onMounted, ref } from 'vue';
	import { useRouter } from 'vue-router';
	import { useHead } from '@unhead/vue';
	import { getPhaseLabel } from '@/api/mappers';
	import { useAuthStore } from '@/stores/auth';
	import { useCampaignsStore } from '@/stores/campaigns';
	import type { Campaign } from '@/types';
	import AppHeader from '@/components/layout/AppHeader.vue';
	import AppSidebar from '@/components/layout/AppSidebar.vue';
	import AppBottomNav from '@/components/layout/AppBottomNav.vue';
	import AppButton from '@/components/atomic/AppButton.vue';
	import AppBadge from '@/components/atomic/AppBadge.vue';
	import AppCampaignCard from '@/components/molecular/AppCampaignCard.vue';
	import AppModal from '@/components/molecular/AppModal.vue';

	useHead({
		title: 'Tableau de bord — Delphes',
		meta: [{ name: 'description', content: 'Consultez les campagnes d’appels à projets ouvertes et déposez vos dossiers.' }]
	});

	const router = useRouter();
	const authStore = useAuthStore();
	const campaignsStore = useCampaignsStore();

	const showDetailModal = ref(false);
	const inspectedCampaign = ref<Campaign | null>(null);

	const inspectedActivePhase = computed(() => {
		const active = inspectedCampaign.value?.phases.find((p) => p.status === 'Active');
		return active ? getPhaseLabel(active.type) : '';
	});

	const inspectedPhaseNotice = computed(() => {
		const camp = inspectedCampaign.value;
		if (!camp) return '';
		const active = camp.phases.find((p) => p.status === 'Active');
		if (active?.type === 'review' || camp.status === 'Closed') {
			return 'Cette campagne est en phase d’instruction par la commission. Les nouveaux dépôts ne sont plus acceptés.';
		}
		return 'Cette campagne est terminée et archivée en lecture seule.';
	});

	onMounted(() => {
		campaignsStore.fetchCampaigns().catch(() => {});
	});

	const handleSelectCampaign = (campaign: Campaign) => {
		const active = campaign.phases.find((p) => p.status === 'Active');
		const isOpening = campaign.status === 'Open' && (!active || active.type === 'opening');
		if (isOpening) {
			router.push({ path: '/submit-request', query: { campaignId: String(campaign.id) } });
			return;
		}
		inspectedCampaign.value = campaign;
		showDetailModal.value = true;
	};
</script>
