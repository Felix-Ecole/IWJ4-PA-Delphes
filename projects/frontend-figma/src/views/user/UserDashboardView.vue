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

		<AppBottomNav />
	</div>
</template>

<script setup lang="ts">
	import { onMounted } from 'vue';
	import { useRouter } from 'vue-router';
	import { useHead } from '@unhead/vue';
	import { useAuthStore } from '@/stores/auth';
	import { useCampaignsStore } from '@/stores/campaigns';
	import type { Campaign } from '@/types';
	import AppHeader from '@/components/layout/AppHeader.vue';
	import AppSidebar from '@/components/layout/AppSidebar.vue';
	import AppBottomNav from '@/components/layout/AppBottomNav.vue';
	import AppButton from '@/components/atomic/AppButton.vue';
	import AppCampaignCard from '@/components/molecular/AppCampaignCard.vue';

	useHead({
		title: 'Tableau de bord — Delphes',
		meta: [{ name: 'description', content: 'Consultez les campagnes d’appels à projets ouvertes et déposez vos dossiers.' }]
	});

	const router = useRouter();
	const authStore = useAuthStore();
	const campaignsStore = useCampaignsStore();

	onMounted(() => {
		campaignsStore.fetchCampaigns().catch(() => {});
	});

	const handleSelectCampaign = (campaign: Campaign) => {
		if (campaign.status === 'Open') {
			router.push({ path: '/submit-request', query: { campaignId: String(campaign.id) } });
		}
	};
</script>
