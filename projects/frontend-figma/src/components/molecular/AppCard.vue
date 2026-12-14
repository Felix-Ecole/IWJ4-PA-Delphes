<template>
	<div :class="['app-card', hoverable ? 'app-card-hover cursor-pointer' : '', paddingClasses, customClass]" @click="$emit('click', $event)">
		<!-- Header de carte optionnel -->
		<div v-if="$slots.header || title" class="flex items-center justify-between pb-3 border-b border-secondary-light/50 mb-3">
			<slot name="header">
				<h3 class="text-text-lg font-semibold text-primary">{{ title }}</h3>
				<p v-if="subtitle" class="text-label-md text-primary-lighter">{{ subtitle }}</p>
			</slot>
		</div>

		<!-- Corps principal -->
		<slot />

		<!-- Footer de carte optionnel -->
		<div v-if="$slots.footer" class="pt-3 border-t border-secondary-light/50 mt-4 flex items-center justify-between">
			<slot name="footer" />
		</div>
	</div>
</template>

<script setup lang="ts">
	import { computed } from 'vue';

	interface Props {
		title?: string;
		subtitle?: string;
		hoverable?: boolean;
		padding?: 'none' | 'sm' | 'md' | 'lg';
		customClass?: string;
	}

	const props = withDefaults(defineProps<Props>(), {
		title: '',
		subtitle: '',
		hoverable: false,
		padding: 'md',
		customClass: ''
	});

	defineEmits<{
		(e: 'click', event: MouseEvent): void;
	}>();

	const paddingClasses = computed(() => {
		switch (props.padding) {
			case 'none':
				return 'p-0';
			case 'sm':
				return 'p-3';
			case 'lg':
				return 'p-6';
			case 'md':
			default:
				return 'p-4 sm:p-5';
		}
	});
</script>
