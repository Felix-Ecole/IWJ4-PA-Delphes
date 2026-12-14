<template>
	<AppModal
		v-model="isOpen"
		title="Authentification à deux facteurs (2FA)"
		:confirm-label="enabled ? 'Fermer' : 'Activer la 2FA'"
		:show-cancel="!enabled"
		:confirm-variant="enabled ? 'primary' : 'success'"
		@confirm="handleConfirm"
	>
		<div v-if="loading" class="py-6 text-center text-text-sm text-primary-lighter">
			Génération du secret TOTP...
		</div>

		<div v-else-if="enabled" class="p-4 rounded-xl bg-green-lighter/50 text-green-dark text-text-sm font-medium">
			L’authentification à deux facteurs (TOTP) est activée sur votre compte.
		</div>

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
	import { ref, watch } from 'vue';
	import QRCode from 'qrcode';
	import { useAuthStore } from '@/stores/auth';
	import AppModal from '@/components/molecular/AppModal.vue';
	import AppInput from '@/components/atomic/AppInput.vue';

	const isOpen = defineModel<boolean>({ default: false });

	const authStore = useAuthStore();

	const loading = ref(false);
	const enabled = ref(false);
	const secret = ref('');
	const qrDataUrl = ref('');
	const code = ref('');
	const errorMsg = ref('');

	watch(isOpen, async (open) => {
		if (!open) return;
		loading.value = true;
		enabled.value = false;
		code.value = '';
		errorMsg.value = '';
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
		if (enabled.value) {
			isOpen.value = false;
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
			enabled.value = true;
		} catch (err) {
			errorMsg.value = err instanceof Error ? err.message : 'Code invalide';
		} finally {
			loading.value = false;
		}
	};
</script>
