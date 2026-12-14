<template>
	<div class="min-h-[100dvh] bg-white text-primary flex flex-col">
		<!-- En-tête standard cohérent avec l'application -->
		<AppHeader title="Système de Design" :show-search="true" />

		<div class="max-w-7xl mx-auto px-6 sm:px-10 py-10 w-full flex-1">
			<!-- Titre & Sous-titre -->
			<div class="mb-10 pb-6 border-b border-secondary-light/60">
				<h1 class="text-[32px] font-bold text-primary tracking-tight">Système de Design</h1>
				<p class="text-text-md text-primary-lighter mt-2">Guide des styles graphiques et bibliothèque de composants pour la plateforme Delphes.</p>
			</div>

			<!-- SECTION 1 : COULEURS -->
			<section class="mb-14">
				<h2 class="text-text-lg font-semibold text-primary mb-6">Palette de Couleurs</h2>

				<div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-4">
					<div v-for="color in colorPalette" :key="color.name" class="rounded-xl border border-secondary-light/60 overflow-hidden bg-white shadow-sm">
						<div class="h-20 w-full" :style="{ backgroundColor: color.hex }" />
						<div class="p-3">
							<p class="text-text-sm font-semibold text-primary">{{ color.name }}</p>
							<p class="text-label-sm text-primary-lighter font-mono mt-1">{{ color.hex }}</p>
						</div>
					</div>
				</div>
			</section>

			<!-- SECTION 2 : TYPOGRAPHIE (Ordre : H1, H2, H3, Body, Label, Small) -->
			<section class="mb-14">
				<h2 class="text-text-lg font-semibold text-primary mb-6">Typographie</h2>

				<div class="border border-secondary-light/60 rounded-xl overflow-hidden shadow-sm bg-white">
					<table class="w-full text-left">
						<thead>
							<tr class="bg-secondary-highlight border-b border-secondary-light/60 text-label-md font-semibold text-primary-lighter uppercase">
								<th class="px-5 py-4 w-28">Style</th>
								<th class="px-5 py-4 w-36">Taille / Graisse</th>
								<th class="px-5 py-4">Exemple de rendu</th>
							</tr>
						</thead>
						<tbody class="divide-y divide-secondary-light/40">
							<tr class="hover:bg-secondary-lightest/30">
								<td class="px-5 py-4 font-mono text-label-md text-primary-lighter">H1</td>
								<td class="px-5 py-4 text-text-sm text-primary-lighter">24px / 500</td>
								<td class="px-5 py-4 text-[24px] font-medium text-primary">Gestion des Demandes de Projet</td>
							</tr>
							<tr class="hover:bg-secondary-lightest/30">
								<td class="px-5 py-4 font-mono text-label-md text-primary-lighter">H2</td>
								<td class="px-5 py-4 text-text-sm text-primary-lighter">18px / 500</td>
								<td class="px-5 py-4 text-[18px] font-medium text-primary">Transformation Numérique 2025</td>
							</tr>
							<tr class="hover:bg-secondary-lightest/30">
								<td class="px-5 py-4 font-mono text-label-md text-primary-lighter">H3</td>
								<td class="px-5 py-4 text-text-sm text-primary-lighter">16px / 500</td>
								<td class="px-5 py-4 text-[16px] font-medium text-primary">Fonds d’Innovation Q1 — Campagne ouverte</td>
							</tr>
							<tr class="hover:bg-secondary-lightest/30">
								<td class="px-5 py-4 font-mono text-label-md text-primary-lighter">Body</td>
								<td class="px-5 py-4 text-text-sm text-primary-lighter">14px / 400</td>
								<td class="px-5 py-4 text-[14px] font-normal text-primary">Soumettez votre proposition de projet avant la date limite de clôture.</td>
							</tr>
							<!-- Inversion demandée : Label avant Small -->
							<tr class="hover:bg-secondary-lightest/30">
								<td class="px-5 py-4 font-mono text-label-md text-primary-lighter">Label</td>
								<td class="px-5 py-4 text-text-sm text-primary-lighter">12px / 500</td>
								<td class="px-5 py-4 text-[12px] font-medium uppercase tracking-wider text-primary-lighter">STATUT · CAMPAGNE · ENVELOPPE</td>
							</tr>
							<tr class="hover:bg-secondary-lightest/30">
								<td class="px-5 py-4 font-mono text-label-md text-primary-lighter">Small</td>
								<td class="px-5 py-4 text-text-sm text-primary-lighter">12px / 400</td>
								<td class="px-5 py-4 text-[12px] font-normal text-primary-lighter">Date de dépôt · 08 janv. 2025 · 3 pièces jointes</td>
							</tr>
						</tbody>
					</table>
				</div>
			</section>

			<!-- SECTION 3 : COMPOSANTS -->
			<section class="mb-14">
				<h2 class="text-text-lg font-semibold text-primary mb-6">Composants d’Interface</h2>

				<!-- BOUTONS AVEC HAUTEURS ET LARGEURS HARMONISÉES -->
				<div class="mb-10">
					<h3 class="text-label-md font-bold uppercase text-primary-lighter tracking-wider mb-4">Boutons (Cohérence de dimensions et animation clic)</h3>
					<div class="border border-secondary-light/60 rounded-xl overflow-hidden shadow-sm bg-white">
						<table class="w-full text-left">
							<thead>
								<tr class="bg-secondary-highlight border-b border-secondary-light/60 text-label-md font-semibold text-primary-lighter uppercase">
									<th class="px-5 py-4 w-40">Variante</th>
									<th class="px-5 py-4">Par défaut</th>
									<th class="px-5 py-4">Survol (Hover)</th>
									<th class="px-5 py-4">Désactivé</th>
								</tr>
							</thead>
							<tbody class="divide-y divide-secondary-light/40">
								<tr>
									<td class="px-5 py-4 font-medium text-text-sm">Primaire (Primary)</td>
									<td class="px-5 py-4"><AppButton variant="primary" label="Connexion" class="w-32" /></td>
									<td class="px-5 py-4"><AppButton variant="primary" label="Connexion" class="w-32 bg-blue-dark" /></td>
									<td class="px-5 py-4"><AppButton variant="primary" label="Connexion" class="w-32" :disabled="true" /></td>
								</tr>
								<tr>
									<td class="px-5 py-4 font-medium text-text-sm">Secondaire (Secondary)</td>
									<td class="px-5 py-4"><AppButton variant="secondary" label="Annuler" class="w-32" /></td>
									<td class="px-5 py-4"><AppButton variant="secondary" label="Annuler" class="w-32 bg-secondary-lightest" /></td>
									<td class="px-5 py-4"><AppButton variant="secondary" label="Annuler" class="w-32" :disabled="true" /></td>
								</tr>
								<tr>
									<td class="px-5 py-4 font-medium text-text-sm">Danger</td>
									<td class="px-5 py-4"><AppButton variant="danger" label="Rejeter" class="w-32" /></td>
									<td class="px-5 py-4"><AppButton variant="danger" label="Rejeter" class="w-32 bg-red-lighter/40" /></td>
									<td class="px-5 py-4"><AppButton variant="danger" label="Rejeter" class="w-32" :disabled="true" /></td>
								</tr>
								<tr>
									<td class="px-5 py-4 font-medium text-text-sm">Succès (Success)</td>
									<td class="px-5 py-4"><AppButton variant="success" label="Valider" class="w-32" /></td>
									<td class="px-5 py-4"><AppButton variant="success" label="Valider" class="w-32 bg-green-dark" /></td>
									<td class="px-5 py-4"><AppButton variant="success" label="Valider" class="w-32" :disabled="true" /></td>
								</tr>
							</tbody>
						</table>
					</div>
				</div>

				<!-- CHAMPS DE SAISIE -->
				<div class="mb-10">
					<h3 class="text-label-md font-bold uppercase text-primary-lighter tracking-wider mb-4">Champs de saisie</h3>
					<div class="grid grid-cols-1 md:grid-cols-3 gap-6">
						<AppInput v-model="inputEmpty" label="Vide" placeholder="vous@entreprise.fr" />
						<AppInput v-model="inputFilled" label="Renseigné" />
						<AppInput v-model="inputError" label="En erreur" error="Veuillez saisir une adresse email valide." />
					</div>
				</div>

				<!-- PASTILLES DE STATUT -->
				<div class="mb-10">
					<h3 class="text-label-md font-bold uppercase text-primary-lighter tracking-wider mb-4">Pastilles de Statut (Badges)</h3>
					<div class="flex flex-wrap items-center gap-3">
						<AppBadge variant="success" label="Ouvert" />
						<AppBadge variant="warning" label="En attente" />
						<AppBadge variant="error" label="Rejeté" />
						<AppBadge variant="info" label="Information" />
					</div>
				</div>

				<!-- CARTE D'EXEMPLE -->
				<div class="mb-10">
					<h3 class="text-label-md font-bold uppercase text-primary-lighter tracking-wider mb-4">Carte de Campagne (Démonstration)</h3>
					<div class="max-w-md">
						<div class="app-card p-6 bg-white shadow-md">
							<div class="flex items-center justify-between mb-4">
								<div class="w-10 h-10 rounded-xl bg-secondary-lightest text-blue flex items-center justify-center">
									<AppIcon name="briefcase" :size="20" />
								</div>
								<AppBadge variant="open" label="Ouvert" />
							</div>

							<h4 class="text-text-lg font-semibold text-primary">Transformation Numérique 2025</h4>
							<p class="text-label-md text-primary-lighter mt-1">Innovation & Technologie · Enveloppe 500 000 €</p>

							<p class="text-text-sm text-primary-light mt-3 leading-relaxed">Déposez votre demande de projet avant la clôture de la campagne le 31 mars 2025.</p>

							<div class="flex items-center justify-between pt-4 border-t border-secondary-light/60 mt-5">
								<span class="text-label-md text-primary-lighter">24 candidatures</span>
								<router-link to="/submit-request" class="text-text-sm font-semibold text-blue hover:text-blue-dark flex items-center gap-1">
									<span>Postuler</span>
									<AppIcon name="chevron-right" :size="16" />
								</router-link>
							</div>
						</div>
					</div>
				</div>
			</section>

			<!-- SECTION 4 : ICÔNES -->
			<section class="mb-14">
				<h2 class="text-text-lg font-semibold text-primary mb-6">Registre d'icônes</h2>

				<div class="grid grid-cols-4 sm:grid-cols-8 gap-4">
					<div v-for="icon in iconSet" :key="icon" class="app-card p-4 flex flex-col items-center justify-center gap-2 bg-white text-center">
						<AppIcon :name="icon" :size="22" class="text-primary-light" />
						<span class="text-label-sm text-primary-lighter font-mono">{{ icon }}</span>
					</div>
				</div>
			</section>
		</div>
	</div>
</template>

<script setup lang="ts">
	import { ref } from 'vue';
	import AppHeader from '@/components/layout/AppHeader.vue';
	import AppIcon from '@/components/atomic/AppIcon.vue';
	import AppButton from '@/components/atomic/AppButton.vue';
	import AppInput from '@/components/atomic/AppInput.vue';
	import AppBadge from '@/components/atomic/AppBadge.vue';

	const inputEmpty = ref('');
	const inputFilled = ref('sophie.martin@entreprise.fr');
	const inputError = ref('email.invalide');

	const colorPalette = [
		{ name: 'Primaire', hex: '#6495ed' },
		{ name: 'Sombre Principal', hex: '#141E2F' },
		{ name: 'Arrière-plan', hex: '#ffffff' },
		{ name: 'Surface', hex: '#f8f8f8' },
		{ name: 'Texte Principal', hex: '#141E2F' },
		{ name: 'Texte Secondaire', hex: '#6b7280' },
		{ name: 'Succès', hex: '#00C68D' },
		{ name: 'Erreur / Rejet', hex: '#FF0052' },
		{ name: 'Avertissement', hex: '#FFD400' }
	];

	const iconSet = ['home', 'folder', 'bell', 'user', 'settings', 'check', 'x', 'chart-bar'];
</script>
