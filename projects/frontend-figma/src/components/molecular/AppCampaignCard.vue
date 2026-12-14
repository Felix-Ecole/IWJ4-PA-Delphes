<template>
	<div class="app-card p-4 sm:p-5 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 transition-all">
		<div class="flex items-start sm:items-center gap-4">
			<div class="w-12 h-12 rounded-xl bg-secondary-lightest flex items-center justify-center text-blue shrink-0">
				<AppIcon name="briefcase" :size="22" />
			</div>

			<div>
				<h4 class="text-text-md sm:text-text-lg font-semibold text-primary">
					{{ campaign.title }}
				</h4>
				<div class="flex flex-wrap items-center gap-x-3 gap-y-1 mt-1 text-label-md text-primary-lighter">
					<span class="flex items-center gap-2">
						<AppIcon name="calendar" :size="14" />
						<span>Clôture le {{ campaign.closesAt }}</span>
					</span>
					<span class="text-secondary-dark">•</span>
					<span>{{ campaign.submissionsCount }} candidatures</span>
					<span class="hidden md:inline-block text-secondary-dark">•</span>
					<span class="hidden md:inline-block text-primary-light">
						Budget restant : <strong v-currency="campaign.remainingBudget" />
					</span>
				</div>
			</div>
		</div>

		<div class="flex items-center gap-3 self-end sm:self-center">
			<AppBadge :variant="campaign.status" />
			<AppButton
				v-if="campaign.status === 'Open'"
				variant="primary"
				size="sm"
				label="Postuler"
				icon-right="chevron-right"
				@click="$emit('select', campaign)"
			/>
			<AppButton
				v-else
				variant="secondary"
				size="sm"
				label="Détails"
				icon-right="chevron-right"
				@click="$emit('select', campaign)"
			/>
		</div>
	</div>
</template>

<script setup lang="ts">
	import type { Campaign } from '@/types';
	import AppIcon from '../atomic/AppIcon.vue';
	import AppBadge from '../atomic/AppBadge.vue';
	import AppButton from '../atomic/AppButton.vue';

	defineProps<{
		campaign: Campaign;
	}>();

	defineEmits<{
		(e: 'select', campaign: Campaign): void;
	}>();
</script>
