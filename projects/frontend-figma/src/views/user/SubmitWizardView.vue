<template>
	<div class="min-h-[100dvh] bg-secondary-highlight flex flex-col">
		<AppHeader title="Nouvelle demande" />

		<div class="flex-1 flex">
			<AppSidebar />

			<main class="flex-1 p-4 sm:p-8 max-w-3xl mx-auto w-full mb-16 lg:mb-0">
				<AppStepper
					v-if="!isSubmitted"
					:current-step="currentStep"
					:steps="['Campagne', 'Description', 'Budget & Pièces', 'Vérification']"
				/>

				<div v-if="!isSubmitted" class="app-card p-6 sm:p-8 bg-white shadow-md">
					<div v-if="currentStep === 1" class="flex flex-col gap-6">
						<div>
							<h2 class="text-title-md font-semibold text-primary">Sélection de la campagne</h2>
							<p class="text-text-sm text-primary-lighter mt-1">
								Choisissez une campagne ouverte en phase de dépôt.
							</p>
						</div>

						<div class="flex flex-col gap-5">
							<AppSelect
								v-model="form.campaignId"
								label="Campagne d’appel à projets"
								:options="campaignOptions"
								placeholder="Sélectionner une campagne..."
								:error="errors.campaignId"
								required
							/>
							<p v-if="campaignOptions.length === 0" class="text-label-md text-yellow-dark bg-yellow-lighter/70 border border-yellow/40 p-3 rounded-xl">
								Aucune campagne n’est actuellement en phase d’ouverture. Les dépôts sont temporairement fermés.
							</p>

							<AppInput
								v-model="form.projectTitle"
								label="Titre du projet"
								placeholder="Ex. Migration vers l’infrastructure Cloud"
								:error="errors.projectTitle"
								required
							/>
						</div>

						<div class="flex items-center justify-between pt-4 border-t border-secondary-light/60 mt-2">
							<button
								type="button"
								class="flex items-center gap-2 text-text-sm font-medium text-primary-light hover:text-primary transition-colors cursor-pointer"
								@click="$router.push('/dashboard')"
							>
								<AppIcon name="arrow-left" :size="16" />
								<span>Annuler</span>
							</button>

							<AppButton variant="primary" label="Continuer" icon-right="chevron-right" @click="goToNextStep" />
						</div>
					</div>

					<div v-else-if="currentStep === 2" class="flex flex-col gap-6">
						<div>
							<h2 class="text-title-md font-semibold text-primary">Description du projet</h2>
							<p class="text-text-sm text-primary-lighter mt-1">
								Décrivez le périmètre et les objectifs stratégiques de votre projet.
							</p>
						</div>

						<div class="flex flex-col gap-5">
							<AppTextarea
								v-model="form.description"
								label="Description détaillée"
								placeholder="Décrivez l’objectif du projet, son périmètre et les résultats escomptés..."
								:rows="4"
								:error="errors.description"
								required
							/>

							<AppTextarea
								v-model="form.strategicObjectivesRaw"
								label="Objectifs stratégiques"
								placeholder="1 ligne par objectif"
								:rows="3"
								hint="Saisissez un objectif par ligne"
								:error="errors.strategicObjectivesRaw"
							/>
						</div>

						<div class="flex items-center justify-between pt-4 border-t border-secondary-light/60 mt-2">
							<button
								type="button"
								class="flex items-center gap-2 text-text-sm font-medium text-primary-light hover:text-primary transition-colors cursor-pointer"
								@click="goToPreviousStep"
							>
								<AppIcon name="arrow-left" :size="16" />
								<span>Retour</span>
							</button>

							<AppButton variant="primary" label="Continuer" icon-right="chevron-right" @click="goToNextStep" />
						</div>
					</div>

					<div v-else-if="currentStep === 3" class="flex flex-col gap-6">
						<div>
							<h2 class="text-title-md font-semibold text-primary">Budget & pièces justificatives</h2>
							<p class="text-text-sm text-primary-lighter mt-1">
								Indiquez l’enveloppe financière estimée et joignez vos pièces (.pdf, .docx, .xlsx, jusqu’à 10 Mo).
							</p>
						</div>

						<div class="flex flex-col gap-5">
							<div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
								<AppInput
									v-model.number="form.estimatedBudget"
									label="Budget estimé (€)"
									placeholder="0"
									type="number"
									:error="errors.estimatedBudget"
									required
								/>

								<AppInput
									v-model="form.timeline"
									label="Échéancier prévisionnel"
									placeholder="Ex. T2 2027"
									:error="errors.timeline"
									required
								/>
							</div>

							<AppFileUpload
								v-model="attachments"
								label="Pièces jointes"
								hint="PDF, DOCX, XLSX — jusqu’à 10 Mo"
							/>
						</div>

						<div class="flex items-center justify-between pt-4 border-t border-secondary-light/60 mt-2">
							<button
								type="button"
								class="flex items-center gap-2 text-text-sm font-medium text-primary-light hover:text-primary transition-colors cursor-pointer"
								@click="goToPreviousStep"
							>
								<AppIcon name="arrow-left" :size="16" />
								<span>Retour</span>
							</button>

							<AppButton variant="primary" label="Continuer" icon-right="chevron-right" @click="goToNextStep" />
						</div>
					</div>

					<div v-else-if="currentStep === 4" class="flex flex-col gap-6">
						<div>
							<h2 class="text-title-md font-semibold text-primary">Vérification & soumission</h2>
							<p class="text-text-sm text-primary-lighter mt-1">
								Relisez l’ensemble des informations avant d’envoyer votre dossier.
							</p>
						</div>

						<div class="divide-y divide-secondary-light/60 text-text-sm">
							<div class="py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-1">
								<span class="text-primary-lighter font-medium w-36 shrink-0">Campagne</span>
								<span class="text-primary font-semibold text-right sm:text-left">{{ selectedCampaign?.title }}</span>
							</div>

							<div class="py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-1">
								<span class="text-primary-lighter font-medium w-36 shrink-0">Titre du projet</span>
								<span class="text-primary font-semibold text-right sm:text-left">{{ form.projectTitle }}</span>
							</div>

							<div class="py-4 flex flex-col sm:flex-row sm:items-start justify-between gap-1">
								<span class="text-primary-lighter font-medium w-36 shrink-0">Description</span>
								<span class="text-primary text-right sm:text-left leading-relaxed max-w-md">{{ form.description }}</span>
							</div>

							<div class="py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-1">
								<span class="text-primary-lighter font-medium w-36 shrink-0">Budget estimé</span>
								<span class="text-primary font-semibold text-right sm:text-left" v-currency="form.estimatedBudget" />
							</div>

							<div class="py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-1">
								<span class="text-primary-lighter font-medium w-36 shrink-0">Échéancier</span>
								<span class="text-primary text-right sm:text-left">{{ form.timeline }}</span>
							</div>

							<div class="py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-1">
								<span class="text-primary-lighter font-medium w-36 shrink-0">Pièces jointes</span>
								<div class="flex flex-wrap gap-2 text-right sm:text-left">
									<span v-for="att in attachments" :key="att.id" class="text-label-md bg-secondary-lightest text-blue px-3 py-1 rounded-md">
										{{ att.name }}
									</span>
									<span v-if="attachments.length === 0" class="text-primary-lighter italic">Aucun document joint</span>
								</div>
							</div>
						</div>

						<p v-if="submitError" class="text-label-md text-red bg-red-lighter/30 p-3 rounded-lg">
							{{ submitError }}
						</p>

						<div class="flex items-center justify-between pt-4 border-t border-secondary-light/60 mt-2">
							<button
								type="button"
								class="flex items-center gap-2 text-text-sm font-medium text-primary-light hover:text-primary transition-colors cursor-pointer"
								@click="goToPreviousStep"
							>
								<AppIcon name="arrow-left" :size="16" />
								<span>Retour</span>
							</button>

							<AppButton variant="success" label="Soumettre la demande" icon-left="check" :loading="isSubmitting" @click="handleFinalSubmit" />
						</div>
					</div>
				</div>

				<AppStatusScreen
					v-else
					type="success"
					title="Demande transmise avec succès"
					description="Votre projet a bien été enregistré et transmis à la commission."
					primary-action-label="Consulter mes demandes"
					secondary-action-label="Nouvelle demande"
					@primary-action="$router.push('/requests')"
					@secondary-action="resetWizard"
				/>
			</main>
		</div>

		<AppBottomNav />
	</div>
</template>

<script setup lang="ts">
	import { computed, onMounted, ref } from 'vue';
	import { useRoute } from 'vue-router';
	import { useHead } from '@unhead/vue';
	import { useCampaignsStore } from '@/stores/campaigns';
	import { useDossiersStore } from '@/stores/dossiers';
	import { minNumber, required, useFormValidation } from '@/composables/useFormValidation';
	import type { AttachmentFile } from '@/types';
	import AppHeader from '@/components/layout/AppHeader.vue';
	import AppSidebar from '@/components/layout/AppSidebar.vue';
	import AppBottomNav from '@/components/layout/AppBottomNav.vue';
	import AppStepper from '@/components/molecular/AppStepper.vue';
	import AppStatusScreen from '@/components/layout/AppStatusScreen.vue';
	import AppInput from '@/components/atomic/AppInput.vue';
	import AppTextarea from '@/components/atomic/AppTextarea.vue';
	import AppSelect from '@/components/atomic/AppSelect.vue';
	import AppButton from '@/components/atomic/AppButton.vue';
	import AppFileUpload from '@/components/molecular/AppFileUpload.vue';
	import AppIcon from '@/components/atomic/AppIcon.vue';

	useHead({
		title: 'Nouvelle demande — Delphes',
		meta: [{ name: 'description', content: 'Soumettez une demande de projet et vos pièces justificatives.' }]
	});

	const route = useRoute();
	const campaignsStore = useCampaignsStore();
	const dossiersStore = useDossiersStore();

	const currentStep = ref(1);
	const isSubmitted = ref(false);
	const isSubmitting = ref(false);
	const submitError = ref('');
	const attachments = ref<AttachmentFile[]>([]);

	const { form, errors, setRules, validateField, reset } = useFormValidation({
		campaignId: '' as string | number,
		projectTitle: '',
		description: '',
		strategicObjectivesRaw: '',
		estimatedBudget: 0,
		timeline: ''
	});

	setRules({
		campaignId: [required('Veuillez sélectionner une campagne')],
		projectTitle: [required('Le titre du projet est obligatoire')],
		description: [required('La description détaillée est obligatoire')],
		estimatedBudget: [minNumber(1, 'Le budget estimé doit être supérieur à 0')],
		timeline: [required('L’échéancier prévisionnel est obligatoire')]
	});

	const campaignOptions = computed(() =>
		campaignsStore.openCampaigns.map((c) => ({
			label: `${c.title} (Clôture : ${c.closesAt})`,
			value: c.id
		}))
	);

	const selectedCampaign = computed(() =>
		campaignsStore.getCampaignById(Number(form.campaignId))
	);

	onMounted(async () => {
		if (campaignsStore.campaigns.length === 0) {
			await campaignsStore.fetchCampaigns().catch(() => {});
		}
		const queryCampId = Number(route.query.campaignId);
		if (queryCampId && campaignsStore.getCampaignById(queryCampId)) {
			form.campaignId = queryCampId;
		} else if (campaignsStore.openCampaigns.length > 0) {
			form.campaignId = campaignsStore.openCampaigns[0].id;
		}
	});

	const validateStep = (step: number): boolean => {
		if (step === 1) {
			const cOk = validateField('campaignId');
			const tOk = validateField('projectTitle');
			return cOk && tOk;
		}
		if (step === 2) {
			return validateField('description');
		}
		if (step === 3) {
			const bOk = validateField('estimatedBudget');
			const tlOk = validateField('timeline');
			return bOk && tlOk;
		}
		return true;
	};

	const goToNextStep = () => {
		if (validateStep(currentStep.value)) {
			currentStep.value++;
		}
	};

	const goToPreviousStep = () => {
		if (currentStep.value > 1) {
			currentStep.value--;
		}
	};

	const handleFinalSubmit = async () => {
		isSubmitting.value = true;
		submitError.value = '';
		try {
			const objectives = form.strategicObjectivesRaw
				.split('\n')
				.map((s) => s.trim())
				.filter(Boolean);

			const rawFiles = attachments.value
				.map((a) => a.rawFile)
				.filter((f): f is File => Boolean(f));

			await dossiersStore.submitDossier(
				{
					campaign_id: Number(form.campaignId),
					title: form.projectTitle.trim(),
					description: form.description.trim(),
					objectives,
					budget: Math.round(Number(form.estimatedBudget)),
					timeline: form.timeline.trim()
				},
				rawFiles
			);
			isSubmitted.value = true;
		} catch (err) {
			submitError.value = err instanceof Error ? err.message : 'Erreur lors de la soumission';
		} finally {
			isSubmitting.value = false;
		}
	};

	const resetWizard = () => {
		currentStep.value = 1;
		isSubmitted.value = false;
		submitError.value = '';
		attachments.value = [];
		reset();
	};
</script>
