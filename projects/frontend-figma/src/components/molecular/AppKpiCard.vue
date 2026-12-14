<template>
	<div class="app-card p-5 flex items-center gap-4 bg-white">
		<div :class="['w-12 h-12 rounded-xl flex items-center justify-center shrink-0', iconBgClass]">
			<AppIcon :name="icon" :size="24" />
		</div>

		<div>
			<p class="text-label-md font-medium text-primary-lighter mb-1">{{ label }}</p>

			<div class="text-title-lg sm:text-[36px] font-semibold text-primary tracking-tight leading-none mb-2">
				<span v-if="isCurrency" v-currency="Number(value)" />
				<span v-else>{{ value }}</span>
			</div>

			<p v-if="changeLabel" :class="['text-label-sm font-medium flex items-center gap-1', changeType === 'positive' ? 'text-green' : changeType === 'negative' ? 'text-red' : 'text-primary-lighter']">
				<AppIcon :name="changeType === 'positive' ? 'trending-up' : 'trending-down'" :size="14" />
				<span>{{ changeLabel }}</span>
			</p>
		</div>
	</div>
</template>

<script setup lang="ts">
	import { computed } from 'vue';
	import AppIcon from '../atomic/AppIcon.vue';

	interface Props {
		label: string;
		value: string | number;
		icon?: string;
		type?: 'neutral' | 'success' | 'warning' | 'primary';
		isCurrency?: boolean;
		changeLabel?: string;
		changeType?: 'positive' | 'negative' | 'neutral';
	}

	const props = withDefaults(defineProps<Props>(), {
		icon: 'file-text',
		type: 'neutral',
		isCurrency: false,
		changeLabel: '',
		changeType: 'positive'
	});

	const iconBgClass = computed(() => {
		switch (props.type) {
			case 'success':
				return 'bg-[#C6F6D5] text-[#0F5533]';
			case 'warning':
				return 'bg-[#FFDAA0] text-[#8F6700]';
			case 'primary':
				return 'bg-secondary-lightest text-blue';
			case 'neutral':
			default:
				return 'bg-secondary-highlight text-primary-light';
		}
	});
</script>
