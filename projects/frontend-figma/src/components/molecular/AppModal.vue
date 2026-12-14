<template>
	<Teleport to="body">
		<div v-if="modelValue" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-primary-dark/60 backdrop-blur-xs select-none" @click.self="handleBackdropClick">
			<div class="app-card w-full max-w-lg p-6 bg-white shadow-2xl animate-in fade-in zoom-in-95 duration-150">
				<!-- Header Modale -->
				<div class="flex items-center justify-between pb-4 border-b border-secondary-light/60 mb-4">
					<h3 class="text-title-sm font-semibold text-primary">
						{{ title }}
					</h3>
					<button type="button" class="text-primary-lighter hover:text-primary p-2 rounded-lg hover:bg-secondary-lightest transition-colors" @click="$emit('update:modelValue', false)">
						<AppIcon name="x" :size="20" />
					</button>
				</div>

				<!-- Contenu Modale -->
				<div class="mb-6 text-text-md text-primary leading-relaxed">
					<slot />
				</div>

				<!-- Actions Modale -->
				<div v-if="showFooter" class="flex items-center justify-end gap-3 pt-4 border-t border-secondary-light/60">
					<AppButton variant="secondary" :label="cancelLabel" @click="$emit('update:modelValue', false)" />
					<AppButton :variant="confirmVariant" :label="confirmLabel" :loading="loading" @click="$emit('confirm')" />
				</div>
			</div>
		</div>
	</Teleport>
</template>

<script setup lang="ts">
	import AppIcon from '../atomic/AppIcon.vue';
	import AppButton from '../atomic/AppButton.vue';

	interface Props {
		modelValue: boolean;
		title?: string;
		confirmLabel?: string;
		cancelLabel?: string;
		confirmVariant?: 'primary' | 'secondary' | 'danger' | 'success';
		closeOnBackdrop?: boolean;
		showFooter?: boolean;
		loading?: boolean;
	}

	const props = withDefaults(defineProps<Props>(), {
		title: 'Confirmation',
		confirmLabel: 'Confirmer',
		cancelLabel: 'Annuler',
		confirmVariant: 'primary',
		closeOnBackdrop: true,
		showFooter: true,
		loading: false
	});

	const emit = defineEmits<{
		(e: 'update:modelValue', val: boolean): void;
		(e: 'confirm'): void;
	}>();

	const handleBackdropClick = () => {
		if (props.closeOnBackdrop) {
			emit('update:modelValue', false);
		}
	};
</script>
