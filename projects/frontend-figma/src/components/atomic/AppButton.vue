<template>
	<button :type="type" :disabled="disabled || loading" :class="['inline-flex items-center justify-center font-medium box-border m-0 select-none cursor-pointer leading-none transition-transform duration-100 active:scale-[0.97]', variantClasses, sizeClasses, fullWidth ? 'w-full' : '', disabled || loading ? 'opacity-50 cursor-not-allowed pointer-events-none' : '']" @click="$emit('click', $event)">
		<!-- Indicateur de chargement -->
		<svg v-if="loading" class="animate-spin h-3.5 w-3.5 text-current shrink-0" fill="none" viewBox="0 0 24 24">
			<circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" />
			<path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
		</svg>

		<!-- Icône gauche -->
		<span v-if="iconLeft && !loading" class="inline-flex items-center justify-center shrink-0 pointer-events-none">
			<AppIcon :name="iconLeft" :size="iconSize" />
		</span>

		<!-- Contenu texte -->
		<span class="inline-flex items-center justify-center leading-none pointer-events-none mb-0.5">
			<slot>{{ label }}</slot>
		</span>

		<!-- Icône droite -->
		<span v-if="iconRight && !loading" class="inline-flex items-center justify-center shrink-0 pointer-events-none">
			<AppIcon :name="iconRight" :size="iconSize" />
		</span>
	</button>
</template>

<script setup lang="ts">
	import { computed } from 'vue';
	import AppIcon from './AppIcon.vue';

	interface Props {
		variant?: 'primary' | 'secondary' | 'danger' | 'success';
		size?: 'sm' | 'md' | 'lg';
		type?: 'button' | 'submit' | 'reset';
		label?: string;
		disabled?: boolean;
		loading?: boolean;
		iconLeft?: string;
		iconRight?: string;
		fullWidth?: boolean;
	}

	const props = withDefaults(defineProps<Props>(), {
		variant: 'primary',
		size: 'md',
		type: 'button',
		label: '',
		disabled: false,
		loading: false,
		iconLeft: '',
		iconRight: '',
		fullWidth: false
	});

	defineEmits<{
		(e: 'click', event: MouseEvent): void;
	}>();

	const variantClasses = computed(() => {
		switch (props.variant) {
			case 'secondary':
				return 'border border-secondary-dark/40 bg-white text-primary hover:bg-secondary-lightest hover:border-secondary-dark active:bg-secondary-light active:border-secondary-dark shadow-sm';
			case 'danger':
				return 'border border-red bg-white text-red hover:bg-red-lighter/40 active:bg-red-lighter active:text-red-dark active:border-red-dark shadow-sm';
			case 'success':
				return 'border border-transparent bg-green text-white hover:bg-green-dark active:bg-green-dark active:brightness-95 shadow-sm';
			case 'primary':
			default:
				return 'border border-transparent bg-blue text-white hover:bg-blue-dark active:bg-blue-dark active:brightness-95 shadow-sm';
		}
	});

	const sizeClasses = computed(() => {
		const hasLeft = Boolean(props.iconLeft);
		const hasRight = Boolean(props.iconRight);

		switch (props.size) {
			case 'sm': {
				const px = hasLeft && hasRight ? 'px-2' : hasRight ? 'pl-3 pr-2' : hasLeft ? 'pl-2 pr-3' : 'px-3';
				return `h-8 ${px} text-label-md rounded-lg gap-1`;
			}
			case 'lg': {
				const px = hasLeft && hasRight ? 'px-4' : hasRight ? 'pl-6 pr-4' : hasLeft ? 'pl-4 pr-6' : 'px-6';
				return `h-12 ${px} text-text-md rounded-xl gap-2`;
			}
			case 'md':
			default: {
				const px = hasLeft && hasRight ? 'px-3' : hasRight ? 'pl-4 pr-3' : hasLeft ? 'pl-3 pr-4' : 'px-4';
				return `h-10 ${px} text-text-sm rounded-lg gap-1`;
			}
		}
	});

	const iconSize = computed(() => {
		return props.size === 'sm' ? 13 : props.size === 'lg' ? 18 : 15;
	});
</script>
