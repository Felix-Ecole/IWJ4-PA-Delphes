<template>
	<div class="min-h-[100dvh] bg-secondary-highlight flex flex-col items-center justify-center p-6 text-center">
		<div class="app-card max-w-md w-full p-8 bg-white shadow-md flex flex-col items-center gap-4">
			<div class="w-14 h-14 rounded-full bg-secondary-lightest text-blue flex items-center justify-center">
				<AppIcon name="alert-triangle" :size="28" />
			</div>
			<h1 class="text-title-lg font-bold text-primary">404 — Page introuvable</h1>
			<p class="text-text-sm text-primary-lighter">
				La page demandée n’existe pas ou vous ne disposez pas des droits nécessaires.
			</p>
			<AppButton variant="primary" label="Retour à l’accueil" @click="$router.push('/')" />
		</div>
	</div>
</template>

<script setup lang="ts">
	import { useHead } from '@unhead/vue';
	import AppButton from '@/components/atomic/AppButton.vue';
	import AppIcon from '@/components/atomic/AppIcon.vue';

	useHead({
		title: 'Page introuvable — Delphes',
		meta: [{ name: 'description', content: 'Erreur 404 sur la plateforme Delphes.' }]
	});
</script>
