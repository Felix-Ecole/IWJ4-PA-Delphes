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

				<p v-if="feedbackMsg" class="app-card p-4 mb-4 text-text-sm text-green-dark bg-green-lighter/40">
					{{ feedbackMsg }}
				</p>

				<div v-if="dossiersStore.loading && dossiersStore.dossiers.length === 0" class="app-card p-8 text-center text-text-sm text-primary-lighter">
					Chargement des demandes...
				</div>

				<div v-else-if="dossiersStore.error" class="app-card p-6 text-text-sm text-red bg-red-lighter/30">
					{{ dossiersStore.error }}
				</div>

				<div v-else class="flex flex-col gap-4">
					<div
						v-for="dossier in dossiersStore.dossiers"
						:key="dossier.id"
						class="app-card p-4 sm:p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4 transition-all hover:border-blue/40 cursor-pointer"
						@click="openDossierDetail(dossier.id)"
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
							<AppBadge v-if="dossier.campaignActivePhase" variant="info" :label="`Phase : ${getPhaseLabel(dossier.campaignActivePhase)}`" size="sm" />
							<AppBadge :variant="dossier.status" />
							<button
								type="button"
								class="text-label-md font-semibold text-blue hover:text-blue-dark flex items-center gap-1 cursor-pointer"
								@click.stop="openDossierDetail(dossier.id)"
							>
								<AppIcon name="eye" :size="15" />
								<span>Consulter</span>
							</button>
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

		<!-- Modale consultation / édition / suppression de demande -->
		<AppModal
			v-model="showDetailModal"
			:title="editing ? 'Modifier la demande' : selectedDossier?.projectTitle || 'Détail de la demande'"
			:confirm-label="editing ? 'Enregistrer' : 'Fermer'"
			:show-cancel="editing"
			@confirm="editing ? saveEdit() : (showDetailModal = false)"
		>
			<div v-if="detailLoading" class="py-6 text-center text-text-sm text-primary-lighter">
				Chargement du dossier...
			</div>

			<div v-else-if="selectedDossier" class="flex flex-col gap-4 text-text-sm">
				<div class="flex flex-wrap items-center gap-2">
					<AppBadge :variant="selectedDossier.status" />
					<AppBadge
						v-if="selectedDossier.campaignActivePhase"
						variant="info"
						:label="`Phase : ${getPhaseLabel(selectedDossier.campaignActivePhase)}`"
						size="sm"
					/>
					<span class="text-label-md text-primary-lighter">
						{{ selectedDossier.campaignTitle }} · {{ selectedDossier.submittedBy.name }}
					</span>
				</div>

				<p v-if="modalError" class="text-label-md text-red bg-red-lighter/30 p-3 rounded-lg">
					{{ modalError }}
				</p>

				<div v-if="editing" class="flex flex-col gap-3">
					<AppInput v-model="editForm.title" label="Titre du projet" required />
					<AppTextarea v-model="editForm.description" label="Description" :rows="3" required />
					<AppTextarea v-model="editForm.objectivesRaw" label="Objectifs (1 par ligne)" :rows="2" />
					<div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
						<AppInput v-model.number="editForm.budget" label="Budget (€)" type="number" required />
						<AppInput v-model="editForm.timeline" label="Échéancier" placeholder="Ex. T2 2027" />
					</div>
				</div>

				<template v-else>
					<div class="p-4 rounded-xl bg-secondary-highlight border border-secondary-light/60">
						<p class="text-[11px] font-bold uppercase tracking-wider text-primary-lighter mb-1">Description</p>
						<p class="text-primary leading-relaxed">{{ selectedDossier.description }}</p>
						<div class="flex flex-wrap gap-4 mt-3 text-label-md text-primary-lighter">
							<span>Budget : <strong class="text-primary" v-currency="selectedDossier.estimatedBudget" /></span>
							<span>Échéancier : <strong class="text-primary">{{ selectedDossier.timeline }}</strong></span>
						</div>
					</div>

					<div v-if="selectedDossier.attachments.length > 0" class="p-4 rounded-xl bg-secondary-highlight border border-secondary-light/60">
						<p class="text-[11px] font-bold uppercase tracking-wider text-primary-lighter mb-2">Pièces jointes</p>
						<div class="flex flex-col gap-2">
							<div
								v-for="att in selectedDossier.attachments"
								:key="att.id"
								class="flex items-center justify-between bg-white px-3 py-2 rounded-lg text-label-md"
							>
								<span class="truncate">{{ att.name }}</span>
								<button
									type="button"
									class="text-blue font-semibold hover:underline cursor-pointer"
									@click="downloadAttachment(att)"
								>
									Télécharger
								</button>
							</div>
						</div>
					</div>

					<div class="p-4 rounded-xl bg-secondary-highlight border border-secondary-light/60">
						<p class="text-[11px] font-bold uppercase tracking-wider text-primary-lighter mb-2">
							Avis & décisions de la commission ({{ selectedDossier.decisions.length }})
						</p>
						<p v-if="selectedDossier.decisions.length === 0" class="text-label-md text-primary-lighter italic">
							Aucun commentaire de la commission pour le moment.
						</p>
						<div v-else class="flex flex-col gap-2">
							<div
								v-for="dec in selectedDossier.decisions"
								:key="dec.id"
								class="bg-white p-3 rounded-lg border border-secondary-light/60 text-label-md"
							>
								<div class="flex items-center justify-between mb-1">
									<span class="font-semibold text-primary">{{ dec.reviewerName }}</span>
									<AppBadge v-if="dec.decision" :variant="dec.decision" size="sm" />
								</div>
								<p v-if="dec.comment" class="text-primary-light">{{ dec.comment }}</p>
								<span class="text-[11px] text-primary-lighter mt-1 block">{{ dec.createdAt }}</span>
							</div>
						</div>
					</div>

					<div v-if="canEditOrDelete" class="flex flex-wrap gap-2 pt-2">
						<AppButton variant="secondary" size="sm" label="Modifier la demande" @click="startEdit" />
						<AppButton variant="danger" size="sm" label="Supprimer la demande" :loading="deleting" @click="handleDelete" />
					</div>
					<p v-else class="text-label-md text-yellow-dark bg-yellow-lighter/70 border border-yellow/40 p-3 rounded-xl">
						{{ editGuardReason }}
					</p>
				</template>
			</div>
		</AppModal>

		<AppBottomNav />
	</div>
</template>

<script setup lang="ts">
	import { computed, onMounted, reactive, ref } from 'vue';
	import { useHead } from '@unhead/vue';
	import { getPhaseLabel, translateApiError } from '@/api/mappers';
	import { useApi } from '@/composables/useApi';
	import { useAuthStore } from '@/stores/auth';
	import { useDossiersStore } from '@/stores/dossiers';
	import type { AttachmentFile, Dossier } from '@/types';
	import AppHeader from '@/components/layout/AppHeader.vue';
	import AppSidebar from '@/components/layout/AppSidebar.vue';
	import AppBottomNav from '@/components/layout/AppBottomNav.vue';
	import AppButton from '@/components/atomic/AppButton.vue';
	import AppBadge from '@/components/atomic/AppBadge.vue';
	import AppIcon from '@/components/atomic/AppIcon.vue';
	import AppInput from '@/components/atomic/AppInput.vue';
	import AppTextarea from '@/components/atomic/AppTextarea.vue';
	import AppModal from '@/components/molecular/AppModal.vue';

	useHead({
		title: 'Mes demandes — Delphes',
		meta: [{ name: 'description', content: 'Suivez l’avancement et les décisions sur vos dossiers de projets.' }]
	});

	const api = useApi();
	const authStore = useAuthStore();
	const dossiersStore = useDossiersStore();
	const scopeMine = ref(!authStore.isManager);
	const feedbackMsg = ref('');

	const showDetailModal = ref(false);
	const detailLoading = ref(false);
	const selectedDossier = ref<Dossier | null>(null);
	const editing = ref(false);
	const deleting = ref(false);
	const modalError = ref('');

	const editForm = reactive({
		title: '',
		description: '',
		objectivesRaw: '',
		budget: 0,
		timeline: ''
	});

	const isAuthor = computed(
		() =>
			Boolean(
				selectedDossier.value &&
					authStore.currentUser?.id &&
					selectedDossier.value.submittedBy.id === authStore.currentUser.id
			)
	);

	const canEditOrDelete = computed(
		() =>
			Boolean(selectedDossier.value) &&
			isAuthor.value &&
			selectedDossier.value?.status === 'Pending' &&
			selectedDossier.value?.campaignActivePhase === 'opening'
	);

	const editGuardReason = computed(() => {
		if (!isAuthor.value) {
			return 'Consultation seule : seul l’auteur du dossier peut le modifier ou le supprimer.';
		}
		if (selectedDossier.value?.status !== 'Pending') {
			return 'Ce dossier a déjà fait l’objet d’une décision et ne peut plus être modifié.';
		}
		return 'La modification et la suppression ne sont possibles que pendant la phase d’ouverture de la campagne.';
	});

	const loadDossiers = () => {
		dossiersStore.fetchDossiers({ mine: scopeMine.value }).catch(() => {});
	};

	const switchScope = (mine: boolean) => {
		scopeMine.value = mine;
		loadDossiers();
	};

	const openDossierDetail = async (id: number) => {
		showDetailModal.value = true;
		detailLoading.value = true;
		editing.value = false;
		modalError.value = '';
		selectedDossier.value = null;
		try {
			selectedDossier.value = await dossiersStore.fetchDossierById(id);
		} catch (err) {
			modalError.value =
				err instanceof Error ? translateApiError(err.message) : 'Impossible de charger le dossier.';
		} finally {
			detailLoading.value = false;
		}
	};

	const startEdit = () => {
		if (!selectedDossier.value || !canEditOrDelete.value) return;
		editForm.title = selectedDossier.value.projectTitle;
		editForm.description = selectedDossier.value.description;
		editForm.objectivesRaw = selectedDossier.value.strategicObjectives.join('\n');
		editForm.budget = selectedDossier.value.estimatedBudget;
		editForm.timeline = selectedDossier.value.timeline === '—' ? '' : selectedDossier.value.timeline;
		modalError.value = '';
		editing.value = true;
	};

	const saveEdit = async () => {
		if (!selectedDossier.value) return;
		modalError.value = '';
		if (!editForm.title.trim() || !editForm.description.trim() || Number(editForm.budget) <= 0) {
			modalError.value = 'Le titre, la description et un budget positif sont obligatoires.';
			return;
		}
		try {
			selectedDossier.value = await dossiersStore.updateDossier(selectedDossier.value.id, {
				title: editForm.title.trim(),
				description: editForm.description.trim(),
				objectives: editForm.objectivesRaw
					.split('\n')
					.map((s) => s.trim())
					.filter(Boolean),
				budget: Math.round(Number(editForm.budget)),
				timeline: editForm.timeline.trim()
			});
			editing.value = false;
			feedbackMsg.value = `Demande « ${selectedDossier.value.projectTitle} » mise à jour.`;
		} catch (err) {
			modalError.value =
				err instanceof Error ? translateApiError(err.message) : 'Erreur lors de la mise à jour.';
		}
	};

	const handleDelete = async () => {
		if (!selectedDossier.value || !canEditOrDelete.value) return;
		deleting.value = true;
		modalError.value = '';
		try {
			const title = selectedDossier.value.projectTitle;
			await dossiersStore.deleteDossier(selectedDossier.value.id);
			showDetailModal.value = false;
			selectedDossier.value = null;
			feedbackMsg.value = `Demande « ${title} » supprimée.`;
		} catch (err) {
			modalError.value =
				err instanceof Error ? translateApiError(err.message) : 'Erreur lors de la suppression.';
		} finally {
			deleting.value = false;
		}
	};

	const downloadAttachment = async (att: AttachmentFile) => {
		if (!att.downloadUrl) return;
		try {
			await api.downloadBlob(att.downloadUrl, att.name);
		} catch (err) {
			modalError.value =
				err instanceof Error ? translateApiError(err.message) : 'Erreur de téléchargement.';
		}
	};

	onMounted(loadDossiers);
</script>
