<template>
	<div class="min-h-[100dvh] bg-secondary-highlight flex flex-col">
		<AppHeader title="Instruction du dossier" />

		<div class="flex-1 flex">
			<AppSidebar />

			<main class="flex-1 p-4 sm:p-8 max-w-7xl mx-auto w-full mb-16 lg:mb-0">
				<button
					v-if="!reviewFeedbackState"
					type="button"
					class="flex items-center gap-2 text-text-sm font-medium text-primary-light hover:text-blue mb-6 transition-colors cursor-pointer"
					@click="$router.push('/admin/dossiers')"
				>
					<AppIcon name="arrow-left" :size="16" />
					<span>Retour à la liste des dossiers</span>
				</button>

				<div v-if="dossiersStore.loading" class="app-card p-8 text-center text-text-sm text-primary-lighter">
					Chargement du dossier...
				</div>

				<div v-else-if="loadError" class="app-card p-6 text-text-sm text-red bg-red-lighter/30">
					{{ loadError }}
				</div>

				<div v-else-if="!reviewFeedbackState && currentDossier" class="grid grid-cols-1 lg:grid-cols-3 gap-6">
					<div class="lg:col-span-2 flex flex-col gap-6">
						<div class="app-card p-6 bg-white shadow-md">
							<div class="flex flex-wrap items-start justify-between gap-4 mb-2">
								<div>
									<h2 class="text-title-md font-semibold text-primary">{{ currentDossier.projectTitle }}</h2>
									<p class="text-text-sm text-primary-lighter mt-1">{{ currentDossier.campaignTitle }}</p>
								</div>
								<div class="flex flex-wrap items-center gap-2">
									<AppBadge v-if="currentDossier.campaignStatus" :variant="currentDossier.campaignStatus" size="sm" />
									<AppBadge v-if="activePhaseLabel" variant="info" :label="`Phase : ${activePhaseLabel}`" size="sm" />
									<AppBadge :variant="currentDossier.status" size="lg" />
								</div>
							</div>

							<div class="pt-4 border-t border-secondary-light/60 mt-4">
								<p class="text-[11px] font-bold uppercase tracking-wider text-primary-lighter mb-2">Déposé par</p>
								<div class="flex items-center gap-3">
									<AppAvatar :name="currentDossier.submittedBy.name" :initials="currentDossier.submittedBy.initials" bg-color="#ACC7FF" size="md" />
									<div>
										<p class="font-semibold text-primary text-text-md">{{ currentDossier.submittedBy.name }}</p>
										<p class="text-label-md text-primary-lighter">
											{{ currentDossier.submittedBy.department }} · Soumis le {{ currentDossier.submittedAt }}
										</p>
									</div>
								</div>
							</div>
						</div>

						<div class="app-card p-6 bg-white shadow-md flex flex-col gap-6">
							<div>
								<h3 class="text-[11px] font-bold uppercase tracking-wider text-primary-lighter mb-2">Description du projet</h3>
								<p class="text-text-md text-primary leading-relaxed">{{ currentDossier.description }}</p>
							</div>

							<div class="pt-4 border-t border-secondary-light/60">
								<h3 class="text-[11px] font-bold uppercase tracking-wider text-primary-lighter mb-3">Objectifs stratégiques</h3>
								<div class="flex flex-col gap-3">
									<div v-for="(obj, idx) in currentDossier.strategicObjectives" :key="idx" class="flex items-start gap-3">
										<div class="text-green mt-1 shrink-0">
											<AppIcon name="check" :size="16" :stroke-width="2.5" />
										</div>
										<span class="text-text-sm text-primary">{{ obj }}</span>
									</div>
								</div>
							</div>
						</div>

						<div class="app-card p-6 bg-white shadow-md">
							<h3 class="text-[11px] font-bold uppercase tracking-wider text-primary-lighter mb-3">Pièces jointes & Documents</h3>

							<div class="flex flex-col gap-3">
								<div
									v-for="att in currentDossier.attachments"
									:key="att.id"
									class="flex items-center justify-between p-3 rounded-lg border border-secondary-light/60 bg-secondary-highlight/40"
								>
									<div class="flex items-center gap-3 min-w-0">
										<div class="text-blue shrink-0">
											<AppIcon :name="att.name.endsWith('.xlsx') ? 'file-spreadsheet' : 'file-text'" :size="20" />
										</div>
										<span class="text-text-sm font-medium text-primary truncate">{{ att.name }}</span>
									</div>

									<button
										type="button"
										class="text-label-md font-semibold text-blue hover:text-blue-dark hover:underline shrink-0 cursor-pointer"
										@click="downloadAttachment(att)"
									>
										Télécharger
									</button>
								</div>

								<div v-if="currentDossier.attachments.length === 0" class="text-text-sm text-primary-lighter italic">
									Aucune pièce jointe transmise.
								</div>
							</div>
						</div>

						<div v-if="currentDossier.decisions.length > 0" class="app-card p-6 bg-white shadow-md">
							<h3 class="text-[11px] font-bold uppercase tracking-wider text-primary-lighter mb-3">Historique commission</h3>
							<div class="flex flex-col gap-3">
								<div
									v-for="dec in currentDossier.decisions"
									:key="dec.id"
									class="p-3 rounded-lg bg-secondary-highlight border border-secondary-light/60 text-text-sm"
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
					</div>

					<div class="flex flex-col gap-6">
						<div class="app-card p-6 bg-white shadow-md">
							<h3 class="text-[11px] font-bold uppercase tracking-wider text-primary-lighter mb-4">Synthèse budgétaire</h3>

							<div class="space-y-3 text-text-sm">
								<div class="flex items-center justify-between">
									<span class="text-primary-lighter">Montant demandé</span>
									<span class="text-text-md font-semibold text-primary" v-currency="currentDossier.estimatedBudget" />
								</div>

								<div class="flex items-center justify-between">
									<span class="text-primary-lighter">Enveloppe campagne</span>
									<span class="text-text-md font-semibold text-primary" v-currency="campaignEnvelope" />
								</div>

								<div class="flex items-center justify-between">
									<span class="text-primary-lighter">Budget restant</span>
									<span
										:class="['text-text-md font-semibold', remainingBudget < 0 ? 'text-red' : 'text-green']"
										v-currency="remainingBudget"
									/>
								</div>
							</div>

							<p v-if="remainingBudget < 0" class="mt-3 text-label-md text-red bg-red-lighter/30 p-2 rounded-lg">
								Dépassement budgétaire : la clôture sera bloquée tant que le solde reste négatif.
							</p>

							<div class="mt-4 pt-3 border-t border-secondary-light/60">
								<div class="w-full h-2 bg-secondary-light/60 rounded-full overflow-hidden mb-2">
									<div class="h-full bg-blue rounded-full transition-all" :style="{ width: `${Math.min(100, Number(budgetPercentage))}%` }" />
								</div>
								<p class="text-label-sm text-primary-lighter">{{ budgetPercentage }}% de l’enveloppe totale</p>
							</div>
						</div>

						<div v-permission="'Commission Member'" class="app-card p-6 bg-white shadow-md flex flex-col gap-4">
							<div
								v-if="!canReview"
								class="p-3 rounded-xl bg-yellow-lighter/70 border border-yellow/40 text-yellow-dark text-label-md leading-relaxed"
								role="status"
							>
								<p class="font-semibold mb-1">Instruction indisponible</p>
								<p>{{ phaseGuardMessage }}</p>
							</div>

							<div>
								<h3 class="text-[11px] font-bold uppercase tracking-wider text-primary-lighter mb-2">Avis de la Commission</h3>
								<AppTextarea
									v-model="commissionComment"
									placeholder="Ajoutez une motivation ou des observations sur votre décision..."
									:rows="4"
									:disabled="!canReview"
								/>
							</div>

							<p v-if="actionError" class="text-label-md text-red">{{ actionError }}</p>

							<div class="flex flex-col gap-3 pt-2">
								<AppButton
									v-if="currentDossier.status === 'Pending'"
									variant="success"
									label="Valider le dossier"
									icon-left="check-circle"
									:disabled="!canReview"
									full-width
									@click="openConfirmModal('Approved')"
								/>

								<AppButton
									v-if="currentDossier.status === 'Pending'"
									variant="danger"
									label="Rejeter le dossier"
									icon-left="x-circle"
									:disabled="!canReview"
									full-width
									@click="openConfirmModal('Rejected')"
								/>

								<AppButton
									variant="secondary"
									label="Ajouter un commentaire"
									icon-left="send"
									:disabled="!canReview || !commissionComment.trim()"
									full-width
									@click="submitSimpleComment"
								/>
							</div>
						</div>
					</div>
				</div>

				<AppStatusScreen
					v-else-if="reviewFeedbackState"
					:type="reviewFeedbackState === 'Approved' ? 'success' : 'danger'"
					:title="reviewFeedbackState === 'Approved' ? 'Dossier validé avec succès' : 'Dossier rejeté'"
					description="Votre décision a été enregistrée côté serveur."
					primary-action-label="Retour aux dossiers"
					@primary-action="$router.push('/admin/dossiers')"
				/>

				<AppModal
					v-model="showModal"
					:title="modalDecision === 'Approved' ? 'Valider le dossier ?' : 'Rejeter le dossier ?'"
					:confirm-label="modalDecision === 'Approved' ? 'Confirmer la validation' : 'Confirmer le rejet'"
					:confirm-variant="modalDecision === 'Approved' ? 'success' : 'danger'"
					@confirm="confirmDecision"
				>
					<p class="text-text-sm text-primary">
						Êtes-vous certain de vouloir
						<strong :class="modalDecision === 'Approved' ? 'text-green' : 'text-red'">
							{{ modalDecision === 'Approved' ? 'valider' : 'rejeter' }}
						</strong>
						le dossier « {{ currentDossier?.projectTitle }} » ?
					</p>
					<p v-if="commissionComment" class="mt-2 text-label-md text-primary-lighter bg-secondary-highlight p-3 rounded-lg border border-secondary-light/60 italic">
						Commentaire : « {{ commissionComment }} »
					</p>
				</AppModal>
			</main>
		</div>

		<AppBottomNav />
	</div>
</template>

<script setup lang="ts">
	import { computed, onMounted, ref } from 'vue';
	import { useRoute } from 'vue-router';
	import { useHead } from '@unhead/vue';
	import { getPhaseLabel, translateApiError } from '@/api/mappers';
	import { useApi } from '@/composables/useApi';
	import { useDossiersStore } from '@/stores/dossiers';
	import type { AttachmentFile } from '@/types';
	import AppHeader from '@/components/layout/AppHeader.vue';
	import AppSidebar from '@/components/layout/AppSidebar.vue';
	import AppBottomNav from '@/components/layout/AppBottomNav.vue';
	import AppAvatar from '@/components/atomic/AppAvatar.vue';
	import AppBadge from '@/components/atomic/AppBadge.vue';
	import AppButton from '@/components/atomic/AppButton.vue';
	import AppTextarea from '@/components/atomic/AppTextarea.vue';
	import AppModal from '@/components/molecular/AppModal.vue';
	import AppStatusScreen from '@/components/layout/AppStatusScreen.vue';
	import AppIcon from '@/components/atomic/AppIcon.vue';

	useHead({
		title: 'Instruction du dossier — Delphes',
		meta: [{ name: 'description', content: 'Analyse détaillée, pièces jointes et décision de la commission.' }]
	});

	const route = useRoute();
	const api = useApi();
	const dossiersStore = useDossiersStore();

	const commissionComment = ref('');
	const showModal = ref(false);
	const modalDecision = ref<'Approved' | 'Rejected'>('Approved');
	const reviewFeedbackState = ref<'Approved' | 'Rejected' | null>(null);
	const loadError = ref('');
	const actionError = ref('');

	const dossierId = computed(() => Number(route.params.id));
	const currentDossier = computed(() => dossiersStore.currentDossier);

	const activePhaseLabel = computed(() => getPhaseLabel(currentDossier.value?.campaignActivePhase));
	const canReview = computed(
		() =>
			currentDossier.value?.campaignActivePhase === 'review' &&
			currentDossier.value?.campaignStatus !== 'Done'
	);

	const phaseGuardMessage = computed(() => {
		const phase = currentDossier.value?.campaignActivePhase;
		if (currentDossier.value?.campaignStatus === 'Done' || phase === 'closure') {
			return 'Cette campagne est en phase de clôture (archivée en lecture seule). Les décisions et commentaires sont fermés.';
		}
		if (phase === 'opening') {
			return 'Cette campagne est actuellement en phase d’ouverture. Les décisions et commentaires seront activés lors de la phase d’instruction.';
		}
		return 'Les décisions et commentaires ne sont autorisés que pendant une phase d’instruction active.';
	});

	const campaignEnvelope = computed(() => currentDossier.value?.campaignTotalBudget || 0);
	const remainingBudget = computed(() => currentDossier.value?.campaignRemainingBudget ?? 0);

	const budgetPercentage = computed(() => {
		if (!campaignEnvelope.value) return '0.0';
		return (((currentDossier.value?.estimatedBudget || 0) / campaignEnvelope.value) * 100).toFixed(1);
	});

	onMounted(async () => {
		try {
			await dossiersStore.fetchDossierById(dossierId.value);
		} catch (err) {
			loadError.value = err instanceof Error ? err.message : 'Dossier introuvable';
		}
	});

	const openConfirmModal = (decision: 'Approved' | 'Rejected') => {
		if (!canReview.value) return;
		modalDecision.value = decision;
		actionError.value = '';
		showModal.value = true;
	};

	const confirmDecision = async () => {
		if (!currentDossier.value || !canReview.value) return;
		try {
			await dossiersStore.submitDecision(currentDossier.value.id, modalDecision.value, commissionComment.value);
			showModal.value = false;
			reviewFeedbackState.value = modalDecision.value;
		} catch (err) {
			showModal.value = false;
			actionError.value =
				err instanceof Error ? translateApiError(err.message) : 'Erreur lors de la décision';
		}
	};

	const submitSimpleComment = async () => {
		if (!canReview.value || !currentDossier.value || !commissionComment.value.trim()) return;
		actionError.value = '';
		try {
			await dossiersStore.addComment(currentDossier.value.id, commissionComment.value.trim());
			commissionComment.value = '';
		} catch (err) {
			actionError.value =
				err instanceof Error ? translateApiError(err.message) : 'Erreur ajout commentaire';
		}
	};

	const downloadAttachment = async (att: AttachmentFile) => {
		if (!att.downloadUrl) return;
		try {
			await api.downloadBlob(att.downloadUrl, att.name);
		} catch (err) {
			actionError.value = err instanceof Error ? err.message : 'Erreur téléchargement';
		}
	};
</script>
