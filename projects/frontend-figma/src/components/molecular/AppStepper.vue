<template>
	<div class="w-full mb-6 sm:mb-8 select-none">
		<!-- En-tête : Titre étape courante et Étape X sur Y -->
		<div class="flex items-center justify-between mb-2">
			<h3 class="text-text-md sm:text-text-lg font-semibold text-primary">
				{{ currentStepTitle }}
			</h3>
			<span class="text-label-md sm:text-text-sm text-primary-lighter font-medium">Étape {{ currentStep }} sur {{ steps.length }}</span>
		</div>

		<!-- Barre de progression bleue -->
		<div class="w-full h-2 bg-secondary-light/60 rounded-full overflow-hidden mb-3">
			<div class="h-full bg-blue transition-all duration-300 ease-out rounded-full" :style="{ width: `${progressPercentage}%` }" />
		</div>

		<!-- Noms des étapes -->
		<div class="grid grid-cols-4 gap-2">
			<div v-for="(step, idx) in steps" :key="step" :class="['text-left transition-colors', idx + 1 === currentStep ? 'text-blue font-semibold text-text-sm' : idx + 1 < currentStep ? 'text-primary font-medium text-text-sm' : 'text-primary-lighter/70 text-text-sm']">
				<span class="truncate block text-xs sm:text-sm">{{ step }}</span>
			</div>
		</div>
	</div>
</template>

<script setup lang="ts">
	import { computed } from 'vue';

	interface Props {
		currentStep: number;
		steps?: string[];
	}

	const props = withDefaults(defineProps<Props>(), {
		currentStep: 1,
		steps: () => ['Campagne', 'Description', 'Budget & Pièces', 'Vérification']
	});

	const currentStepTitle = computed(() => {
		return props.steps[props.currentStep - 1] || '';
	});

	const progressPercentage = computed(() => {
		return Math.min(100, Math.max(0, (props.currentStep / props.steps.length) * 100));
	});
</script>
