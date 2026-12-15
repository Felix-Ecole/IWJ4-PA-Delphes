<template>
	<div class="min-h-[100dvh] w-full flex flex-col justify-center items-center p-4 bg-secondary-highlight">
		<div class="mb-8 text-center">
			<h1 class="text-[36px] font-bold text-blue tracking-tight">Delphes</h1>
			<p class="text-text-sm text-primary-lighter mt-1">Plateforme de gestion des appels à projets</p>
		</div>

		<div class="app-card w-full max-w-md p-6 sm:p-8 bg-white shadow-md">
			<form v-if="!authStore.pending2FA && mode === 'login'" class="flex flex-col gap-5" @submit.prevent="handleLogin">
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
				<p v-if="successMsg" class="text-label-md text-green-dark bg-green-lighter/50 p-3 rounded-lg">
					{{ successMsg }}
				</p>

				<AppButton type="submit" variant="primary" label="Se connecter" :loading="isLoading" full-width class="mt-2" />

				<div class="flex items-center justify-between text-label-md text-primary-lighter mt-1">
					<span>Support 2FA TOTP</span>
					<button
						type="button"
						class="text-blue font-medium hover:underline cursor-pointer"
						@click="switchMode('forgot')"
					>
						Mot de passe oublié ?
					</button>
				</div>
			</form>

			<form v-else-if="!authStore.pending2FA && mode === 'forgot'" class="flex flex-col gap-5" @submit.prevent="handleForgot">
				<div>
					<h2 class="text-title-sm font-semibold text-primary">Réinitialiser le mot de passe</h2>
					<p class="text-text-sm text-primary-lighter mt-1">
						Saisissez votre email pour recevoir un lien et un jeton de réinitialisation.
					</p>
				</div>

				<AppInput
					v-model="forgotEmail"
					label="Adresse email"
					placeholder="vous@entreprise.fr"
					type="email"
					:error="forgotError"
					required
				/>

				<p v-if="serverError" class="text-label-md text-red bg-red-lighter/30 p-3 rounded-lg">
					{{ serverError }}
				</p>
				<p v-if="successMsg" class="text-label-md text-green-dark bg-green-lighter/50 p-3 rounded-lg">
					{{ successMsg }}
				</p>

				<AppButton type="submit" variant="primary" label="Envoyer le lien" :loading="isLoading" full-width />

				<div class="flex items-center justify-between text-label-md text-primary-lighter">
					<button type="button" class="hover:text-primary cursor-pointer" @click="switchMode('login')">
						← Retour
					</button>
					<button type="button" class="text-blue font-medium hover:underline cursor-pointer" @click="switchMode('reset')">
						J’ai déjà un jeton
					</button>
				</div>
			</form>

			<form v-else-if="!authStore.pending2FA && mode === 'reset'" class="flex flex-col gap-5" @submit.prevent="handleReset">
				<div>
					<h2 class="text-title-sm font-semibold text-primary">Nouveau mot de passe</h2>
					<p class="text-text-sm text-primary-lighter mt-1">
						Collez le jeton reçu par email puis choisissez votre nouveau mot de passe.
					</p>
				</div>

				<AppInput
					v-model="resetToken"
					label="Jeton de réinitialisation"
					placeholder="Collez le jeton..."
					type="text"
					required
				/>

				<AppInput
					v-model="newPassword"
					label="Nouveau mot de passe"
					placeholder="6 caractères minimum"
					type="password"
					required
				/>

				<p v-if="serverError" class="text-label-md text-red bg-red-lighter/30 p-3 rounded-lg">
					{{ serverError }}
				</p>

				<AppButton type="submit" variant="primary" label="Mettre à jour" :loading="isLoading" full-width />

				<button type="button" class="text-label-md text-primary-lighter hover:text-primary text-center cursor-pointer" @click="switchMode('login')">
					← Retour à la connexion
				</button>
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
	import { onMounted, ref } from 'vue';
	import { useRoute, useRouter } from 'vue-router';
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

	const route = useRoute();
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

	const mode = ref<'login' | 'forgot' | 'reset'>('login');
	const serverError = ref('');
	const successMsg = ref('');
	const isLoading = ref(false);
	const twoFactorCode = ref('');
	const twoFactorError = ref('');
	const forgotEmail = ref('');
	const forgotError = ref('');
	const resetToken = ref('');
	const newPassword = ref('');

	onMounted(() => {
		const tokenParam = route.query.reset_token;
		if (typeof tokenParam === 'string' && tokenParam.trim()) {
			resetToken.value = tokenParam.trim();
			mode.value = 'reset';
		}
	});

	const switchMode = (nextMode: 'login' | 'forgot' | 'reset') => {
		serverError.value = '';
		successMsg.value = '';
		forgotError.value = '';
		mode.value = nextMode;
	};

	const redirectAfterLogin = () => {
		router.push(authStore.isSubmitter ? '/dashboard' : '/admin/dashboard');
	};

	const handleLogin = async () => {
		serverError.value = '';
		successMsg.value = '';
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

	const handleForgot = async () => {
		serverError.value = '';
		successMsg.value = '';
		forgotError.value = '';
		if (!forgotEmail.value.trim() || !forgotEmail.value.includes('@')) {
			forgotError.value = 'Adresse email invalide';
			return;
		}
		isLoading.value = true;
		try {
			const res = await authStore.requestPasswordReset(forgotEmail.value.trim());
			successMsg.value = res.message;
		} catch (err) {
			serverError.value = err instanceof Error ? err.message : 'Erreur lors de l’envoi';
		} finally {
			isLoading.value = false;
		}
	};

	const handleReset = async () => {
		serverError.value = '';
		successMsg.value = '';
		if (!resetToken.value.trim() || newPassword.value.length < 6) {
			serverError.value = 'Jeton requis et mot de passe de 6 caractères minimum';
			return;
		}
		isLoading.value = true;
		try {
			const res = await authStore.confirmPasswordReset(resetToken.value.trim(), newPassword.value);
			resetToken.value = '';
			newPassword.value = '';
			mode.value = 'login';
			successMsg.value = res.message;
		} catch (err) {
			serverError.value = err instanceof Error ? err.message : 'Jeton invalide ou expiré';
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
