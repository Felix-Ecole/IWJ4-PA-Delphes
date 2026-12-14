<template>
	<div class="min-h-[100dvh] w-full flex flex-col justify-center items-center p-4 bg-secondary-highlight">
		<div class="mb-8 text-center">
			<h1 class="text-[36px] font-bold text-blue tracking-tight">Delphes</h1>
			<p class="text-text-sm text-primary-lighter mt-1">Plateforme de gestion des appels à projets</p>
		</div>

		<div class="app-card w-full max-w-md p-6 sm:p-8 bg-white shadow-md">
			<form v-if="!authStore.pending2FA" class="flex flex-col gap-5" @submit.prevent="handleLogin">
				<AppInput
					v-model="form.email"
					label="Adresse email"
					placeholder="vous@entreprise.fr"
					type="email"
					:error="errors.email"
					required
				/>

				<AppInput
					v-model="form.password"
					label="Mot de passe"
					placeholder="••••••••"
					type="password"
					:error="errors.password"
					required
				/>

				<p v-if="serverError" class="text-label-md text-red bg-red-lighter/30 p-3 rounded-lg">
					{{ serverError }}
				</p>

				<AppButton type="submit" variant="primary" label="Se connecter" :loading="isLoading" full-width class="mt-2" />

				<p class="text-label-md text-center text-primary-lighter font-normal mt-1">
					Authentification sécurisée avec support 2FA TOTP
				</p>
			</form>

			<form v-else class="flex flex-col gap-5" @submit.prevent="handleVerify2FA">
				<div class="text-center mb-2">
					<div class="w-12 h-12 rounded-full bg-secondary-lightest text-blue flex items-center justify-center mx-auto mb-3">
						<AppIcon name="shield" :size="24" />
					</div>
					<h2 class="text-title-sm font-semibold text-primary">Authentification à deux facteurs</h2>
					<p class="text-text-sm text-primary-lighter mt-1">
						Saisissez le code à 6 chiffres généré par votre application d’authentification.
					</p>
				</div>

				<AppInput
					v-model="twoFactorCode"
					placeholder="123456"
					type="text"
					:error="twoFactorError"
					required
					class="text-center text-lg tracking-widest"
				/>

				<div class="flex flex-col gap-2 mt-2">
					<AppButton type="submit" variant="primary" label="Valider le code" :loading="isLoading" full-width />
					<AppButton type="button" variant="secondary" label="Retour" full-width @click="handleCancel2FA" />
				</div>
			</form>
		</div>

		<div class="mt-8">
			<router-link to="/design-system" class="text-label-sm text-primary-lighter hover:text-blue transition-colors flex items-center gap-2 font-medium">
				<AppIcon name="layers" :size="14" />
				<span>Consulter le Système de Design Delphes</span>
			</router-link>
		</div>
	</div>
</template>

<script setup lang="ts">
	import { ref } from 'vue';
	import { useRouter } from 'vue-router';
	import { useHead } from '@unhead/vue';
	import { useAuthStore } from '@/stores/auth';
	import { isEmail, required, useFormValidation } from '@/composables/useFormValidation';
	import AppInput from '@/components/atomic/AppInput.vue';
	import AppButton from '@/components/atomic/AppButton.vue';
	import AppIcon from '@/components/atomic/AppIcon.vue';

	useHead({
		title: 'Connexion — Delphes',
		meta: [{ name: 'description', content: 'Connexion sécurisée avec double authentification TOTP à la plateforme Delphes.' }]
	});

	const router = useRouter();
	const authStore = useAuthStore();

	const { form, errors, setRules, validateAll } = useFormValidation({
		email: '',
		password: ''
	});

	setRules({
		email: [required('Veuillez saisir votre email'), isEmail()],
		password: [
			required('Veuillez saisir votre mot de passe'),
			(val: string) => (val && val.length >= 6 ? null : '6 caractères minimum requis')
		]
	});

	const serverError = ref('');
	const isLoading = ref(false);
	const twoFactorCode = ref('');
	const twoFactorError = ref('');

	const redirectAfterLogin = () => {
		router.push(authStore.isSubmitter ? '/dashboard' : '/admin/dashboard');
	};

	const handleLogin = async () => {
		serverError.value = '';
		if (!validateAll()) return;

		isLoading.value = true;
		try {
			const res = await authStore.login(form.email, form.password);
			if (!res.requires2FA) {
				redirectAfterLogin();
			}
		} catch (err) {
			serverError.value = err instanceof Error ? err.message : 'Identifiants invalides';
		} finally {
			isLoading.value = false;
		}
	};

	const handleVerify2FA = async () => {
		twoFactorError.value = '';
		if (!/^\d{6}$/.test(twoFactorCode.value.trim())) {
			twoFactorError.value = 'Code à 6 chiffres requis';
			return;
		}

		isLoading.value = true;
		try {
			const ok = await authStore.verify2FA(twoFactorCode.value);
			if (ok) {
				redirectAfterLogin();
			} else {
				twoFactorError.value = 'Code de sécurité invalide';
			}
		} catch (err) {
			twoFactorError.value = err instanceof Error ? err.message : 'Code TOTP invalide ou expiré';
		} finally {
			isLoading.value = false;
		}
	};

	const handleCancel2FA = () => {
		authStore.cancel2FA();
		twoFactorCode.value = '';
		twoFactorError.value = '';
	};
</script>
