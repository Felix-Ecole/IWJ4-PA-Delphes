<template>
	<div class="flex flex-col items-center justify-center text-center py-12 sm:py-20 px-4 max-w-md mx-auto animate-in fade-in zoom-in-95 duration-200">
		<!-- Icône dans pastille colorée circulaire -->
		<div :class="['w-20 h-20 rounded-full flex items-center justify-center mb-6 shadow-sm', isSuccess ? 'bg-[#C6F6D5]/60 text-green' : 'bg-[#FFCCCC]/60 text-red']">
			<AppIcon :name="isSuccess ? 'check' : 'x'" :size="36" :stroke-width="2.5" />
		</div>

		<h2 class="text-title-md sm:text-title-lg font-semibold text-primary mb-2">
			{{ title }}
		</h2>

		<p class="text-text-sm sm:text-text-md text-primary-lighter mb-8 leading-relaxed">
			{{ description }}
		</p>

		<!-- Boutons d'actions -->
		<div class="flex flex-col sm:flex-row items-center gap-3 w-full justify-center">
			<slot name="actions">
				<AppButton v-if="primaryActionLabel" variant="primary" :label="primaryActionLabel" @click="$emit('primaryAction')" />
				<AppButton v-if="secondaryActionLabel" variant="secondary" :label="secondaryActionLabel" @click="$emit('secondaryAction')" />
			</slot>
		</div>
	</div>
</template>

<script setup lang="ts">
	import AppIcon from '../atomic/AppIcon.vue';
	import AppButton from '../atomic/AppButton.vue';

	interface Props {
		type?: 'success' | 'danger';
		title: string;
		description: string;
		primaryActionLabel?: string;
		secondaryActionLabel?: string;
	}

	const props = withDefaults(defineProps<Props>(), {
		type: 'success',
		primaryActionLabel: '',
		secondaryActionLabel: ''
	});

	defineEmits<{
		(e: 'primaryAction'): void;
		(e: 'secondaryAction'): void;
	}>();

	const isSuccess = props.type === 'success';
</script>
