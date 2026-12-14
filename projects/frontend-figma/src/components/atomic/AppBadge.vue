<template>
	<span :class="['inline-flex items-center font-medium select-none', sizeClasses, badgeClasses]">
		<span v-if="dot" :class="['w-2 h-2 rounded-full mr-2', dotClasses]" />
		<slot>{{ translatedLabel }}</slot>
	</span>
</template>

<script setup lang="ts">
	import { computed } from 'vue';

	interface Props {
		variant?: string;
		label?: string;
		size?: 'sm' | 'md' | 'lg';
		dot?: boolean;
	}

	const props = withDefaults(defineProps<Props>(), {
		variant: 'done',
		label: '',
		size: 'md',
		dot: false
	});

	const labelTranslations: Record<string, string> = {
		open: 'Ouvert',
		closed: 'Clôturé',
		done: 'Terminé',
		approved: 'Validé',
		pending: 'En attente',
		rejected: 'Rejeté',
		active: 'Active',
		upcoming: 'À venir',
		success: 'Succès',
		warning: 'Attention',
		error: 'Erreur',
		info: 'Information'
	};

	const translatedLabel = computed(() => {
		if (props.label) return props.label;
		const key = props.variant.toLowerCase();
		return labelTranslations[key] || props.variant;
	});

	const badgeClasses = computed(() => {
		const v = props.variant.toLowerCase();
		if (['open', 'approved', 'active', 'success'].includes(v)) {
			return 'bg-[#C6F6D5] text-[#0F5533]';
		}
		if (['closed', 'pending', 'warning'].includes(v)) {
			return 'bg-[#FFDAA0] text-[#8F6700]';
		}
		if (['rejected', 'error', 'danger'].includes(v)) {
			return 'bg-[#FFCCCC] text-[#911313]';
		}
		if (['done', 'info', 'upcoming'].includes(v)) {
			return 'bg-[#DCE2F3] text-[#235CB1]';
		}
		return 'bg-[#E2E8F8] text-primary-light';
	});

	const dotClasses = computed(() => {
		const v = props.variant.toLowerCase();
		if (['open', 'approved', 'active', 'success'].includes(v)) return 'bg-green';
		if (['closed', 'pending', 'warning'].includes(v)) return 'bg-yellow';
		if (['rejected', 'error', 'danger'].includes(v)) return 'bg-red';
		return 'bg-blue';
	});

	const sizeClasses = computed(() => {
		switch (props.size) {
			case 'sm':
				return 'text-[11px] px-2 py-1 rounded-full';
			case 'lg':
				return 'text-text-sm px-4 py-1 rounded-full';
			case 'md':
			default:
				return 'text-label-md px-3 py-1 rounded-full';
		}
	});
</script>
