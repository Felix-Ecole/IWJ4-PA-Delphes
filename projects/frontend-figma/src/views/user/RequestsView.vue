<template>
	<div class="min-h-[100dvh] bg-secondary-highlight flex flex-col">
		<AppHeader title="Mes demandes" />

		<div class="flex-1 flex">
			<AppSidebar />

			<main class="flex-1 p-4 sm:p-8 max-w-5xl mx-auto w-full mb-16 lg:mb-0">
				<div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
					<div>
						<h2 class="text-title-lg sm:text-[32px] font-semibold text-primary tracking-tight">
							{{ scopeMine ? 'Mes demandes' : 'Demandes de mon équipe' }}
						</h2>
						<p class="text-text-sm sm:text-text-md text-primary-lighter mt-1">
							{{ dossiersStore.dossiers.length }} dossier(s)
						</p>
					</div>

					<AppButton variant="primary" label="Nouvelle demande" icon-left="plus" @click="$router.push('/submit-request')" />
				</div>

				<div v-if="authStore.isManager" class="flex gap-2 mb-6">
					<button
						type="button"
						:class="['px-4 py-2 rounded-lg text-text-sm font-medium transition-all cursor-pointer', scopeMine ? 'bg-blue text-white' : 'bg-white text-primary-light border border-secondary-light/60']"
						@click="switchScope(true)"
					>
						Mes demandes
					</button>
					<button
						type="button"
						:class="['px-4 py-2 rounded-lg text-text-sm font-medium transition-all cursor-pointer', !scopeMine ? 'bg-blue text-white' : 'bg-white text-primary-light border border-secondary-light/60']"
						@click="switchScope(false)"
					>
						Équipe & mes demandes
					</button>
				</div>

				<div v-if="dossiersStore.loading" class="app-card p-8 text-center text-text-sm text-primary-lighter">
					Chargement des demandes...
				</div>

				<div v-else-if="dossiersStore.error" class="app-card p-6 text-text-sm text-red bg-red-lighter/30">
					{{ dossiersStore.error }}
				</div>

				<div v-else class="flex flex-col gap-4">
					<div
						v-for="dossier in dossiersStore.dossiers"
						:key="dossier.id"
						class="app-card p-4 sm:p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4 transition-all"
					>
						<div>
							<h4 class="text-text-md sm:text-text-lg font-semibold text-primary">
								{{ dossier.projectTitle }}
							</h4>
							<div class="flex flex-wrap items-center gap-x-3 gap-y-1 mt-1 text-label-md text-primary-lighter">
								<span>{{ dossier.campaignTitle }}</span>
								<span class="text-secondary-dark">•</span>
								<span>{{ dossier.submittedBy.name }}</span>
								<span class="text-secondary-dark">•</span>
								<span>Déposé le {{ dossier.submittedAt }}</span>
								<span class="text-secondary-dark">•</span>
								<span class="font-semibold text-primary" v-currency="dossier.estimatedBudget" />
							</div>
						</div>

						<div class="flex items-center gap-3 self-end sm:self-center">
							<AppBadge :variant="dossier.status" />
						</div>
					</div>

					<div v-if="dossiersStore.dossiers.length === 0" class="app-card p-12 text-center text-primary-lighter">
						<AppIcon name="inbox" :size="40" class="mx-auto mb-3 text-secondary-dark" />
						<h3 class="text-text-lg font-semibold text-primary mb-1">Aucune demande déposée</h3>
						<p class="text-text-sm mb-4">Vous n’avez pas encore déposé de projet pour les campagnes en cours.</p>
						<AppButton variant="primary" label="Déposer une demande" icon-left="plus" @click="$router.push('/submit-request')" />
					</div>
				</div>
			</main>
		</div>

		<AppBottomNav />
	</div>
</template>

<script setup lang="ts">
	import { onMounted, ref } from 'vue';
	import { useHead } from '@unhead/vue';
	import { useAuthStore } from '@/stores/auth';
	import { useDossiersStore } from '@/stores/dossiers';
	import AppHeader from '@/components/layout/AppHeader.vue';
	import AppSidebar from '@/components/layout/AppSidebar.vue';
	import AppBottomNav from '@/components/layout/AppBottomNav.vue';
	import AppButton from '@/components/atomic/AppButton.vue';
	import AppBadge from '@/components/atomic/AppBadge.vue';
	import AppIcon from '@/components/atomic/AppIcon.vue';

	useHead({
		title: 'Mes demandes — Delphes',
		meta: [{ name: 'description', content: 'Suivez l’avancement et les décisions sur vos dossiers de projets.' }]
	});

	const authStore = useAuthStore();
	const dossiersStore = useDossiersStore();
	const scopeMine = ref(!authStore.isManager);

	const loadDossiers = () => {
		dossiersStore.fetchDossiers({ mine: scopeMine.value }).catch(() => {});
	};

	const switchScope = (mine: boolean) => {
		scopeMine.value = mine;
		loadDossiers();
	};

	onMounted(loadDossiers);
</script>
