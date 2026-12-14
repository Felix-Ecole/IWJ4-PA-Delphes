<template>
	<div class="relative inline-flex items-center justify-center select-none">
		<div :class="['rounded-full flex items-center justify-center font-semibold text-white transition-transform', sizeClasses]" :style="{ backgroundColor: bgColor || defaultBg }" :title="name">
			{{ initials || getInitials(name) }}
		</div>

		<!-- Pastille de statut/notification -->
		<span v-if="hasNotification" class="absolute top-0 right-0 block h-3 w-3 rounded-full ring-2 ring-white bg-[#FF0052]" />
	</div>
</template>

<script setup lang="ts">
	import { computed } from 'vue';

	interface Props {
		name?: string;
		initials?: string;
		size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl';
		bgColor?: string;
		hasNotification?: boolean;
	}

	const props = withDefaults(defineProps<Props>(), {
		name: 'User',
		initials: '',
		size: 'md',
		bgColor: '',
		hasNotification: false
	});

	const defaultBg = '#6495ED';

	function getInitials(fullName: string): string {
		if (!fullName) return 'U';
		const parts = fullName.trim().split(' ');
		if (parts.length === 1) return parts[0].substring(0, 2).toUpperCase();
		return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
	}

	const sizeClasses = computed(() => {
		switch (props.size) {
			case 'xs':
				return 'w-6 h-6 text-[10px]';
			case 'sm':
				return 'w-8 h-8 text-xs';
			case 'lg':
				return 'w-12 h-12 text-base';
			case 'xl':
				return 'w-16 h-16 text-xl';
			case 'md':
			default:
				return 'w-10 h-10 text-sm';
		}
	});
</script>
