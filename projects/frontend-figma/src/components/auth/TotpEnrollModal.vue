<template>
	<AppModal
		v-model="isOpen"
		title="Authentification à deux facteurs (2FA)"
		:confirm-label="confirmLabel"
		:show-cancel="!doneBanner"
		:confirm-variant="confirmVariant"
		@confirm="handleConfirm"
	>
		<div v-if="loading" class="py-6 text-center text-text-sm text-primary-lighter">
			Traitement en cours...
		</div>

		<div v-else-if="doneBanner" class="p-4 rounded-xl bg-green-lighter/50 text-green-dark text-text-sm font-medium">
			{{ doneBanner }}
		</div>

		<!-- Désactivation 2FA si déjà active -->
		<div v-else-if="isAlreadyEnabled" class="flex flex-col gap-4">
			<div class="p-4 rounded-xl bg-green-lighter/50 text-green-dark text-text-sm font-medium">
				L’authentification à deux facteurs (TOTP) est actuellement active sur votre compte.
			</div>
			<p class="text-text-sm text-primary-light">
				Saisissez votre mot de passe actuel pour désactiver la 2FA.
			</p>
			<AppInput
				v-model="disablePassword"
				label="Mot de passe actuel"
				placeholder="••••••••"
				type="password"
				:error="errorMsg"
				required
			/>
		</div>

		<!-- Activation 2FA avec QR Code -->
		<div v-else class="flex flex-col gap-4">
			<p class="text-text-sm text-primary-light">
				Scannez ce QR code avec votre application d’authentification (Google Authenticator, FreeOTP, Bitwarden), puis saisissez le code à 6 chiffres.
			</p>

			<div v-if="qrDataUrl" class="flex flex-col items-center gap-3 p-4 rounded-xl bg-secondary-highlight border border-secondary-light/60">
				<img :src="qrDataUrl" alt="QR Code 2FA TOTP" class="w-44 h-44 rounded-lg bg-white p-2 shadow-sm" />
				<div class="text-center">
					<span class="text-[11px] font-bold uppercase tracking-wider text-primary-lighter block">Clé secrète Base32</span>
					<code class="text-text-sm font-mono text-primary select-all">{{ secret }}</code>
				</div>
			</div>

			<AppInput
				v-model="code"
				label="Code de vérification (6 chiffres)"
				placeholder="123456"
				:error="errorMsg"
				required
			/>
		</div>
	</AppModal>
</template>

<script setup lang="ts">
	import { computed, ref, watch } from 'vue';
	import QRCode from 'qrcode';
	import { useAuthStore } from '@/stores/auth';
	import AppModal from '@/components/molecular/AppModal.vue';
	import AppInput from '@/components/atomic/AppInput.vue';

	const isOpen = defineModel<boolean>({ default: false });

	const authStore = useAuthStore();

	const loading = ref(false);
	const doneBanner = ref('');
	const secret = ref('');
	const qrDataUrl = ref('');
	const code = ref('');
	const disablePassword = ref('');
	const errorMsg = ref('');

	const isAlreadyEnabled = computed(() => Boolean(authStore.currentUser?.totpEnabled));

	const confirmLabel = computed(() => {
		if (doneBanner.value) return 'Fermer';
		return isAlreadyEnabled.value ? 'Désactiver la 2FA' : 'Activer la 2FA';
	});

	const confirmVariant = computed<'primary' | 'success' | 'danger'>(() => {
		if (doneBanner.value) return 'primary';
		return isAlreadyEnabled.value ? 'danger' : 'success';
	});

	watch(isOpen, async (open) => {
		if (!open) return;
		doneBanner.value = '';
		code.value = '';
		disablePassword.value = '';
		errorMsg.value = '';
		if (isAlreadyEnabled.value) {
			return;
		}
		loading.value = true;
		try {
			const res = await authStore.setupTotp();
			secret.value = res.secret;
			qrDataUrl.value = await QRCode.toDataURL(res.otpauth_uri, { width: 200, margin: 1 });
		} catch (err) {
			errorMsg.value = err instanceof Error ? err.message : 'Erreur d’initialisation 2FA';
		} finally {
			loading.value = false;
		}
	});

	const handleConfirm = async () => {
		if (doneBanner.value) {
			isOpen.value = false;
			return;
		}
		if (isAlreadyEnabled.value) {
			if (!disablePassword.value) {
				errorMsg.value = 'Veuillez saisir votre mot de passe actuel.';
				return;
			}
			loading.value = true;
			errorMsg.value = '';
			try {
				await authStore.disableTotp(disablePassword.value);
				disablePassword.value = '';
				doneBanner.value = 'L’authentification à deux facteurs (2FA) a été désactivée.';
			} catch (err) {
				errorMsg.value = err instanceof Error ? err.message : 'Mot de passe incorrect';
			} finally {
				loading.value = false;
			}
			return;
		}

		if (!/^\d{6}$/.test(code.value.trim())) {
			errorMsg.value = 'Veuillez saisir un code à 6 chiffres.';
			return;
		}
		loading.value = true;
		errorMsg.value = '';
		try {
			await authStore.enableTotp(code.value);
			doneBanner.value = 'L’authentification à deux facteurs (TOTP) est activée sur votre compte.';
		} catch (err) {
			errorMsg.value = err instanceof Error ? err.message : 'Code invalide';
		} finally {
			loading.value = false;
		}
	};
</script>
