<template>
	<Teleport to="body">
		<div v-if="open" class="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
		<div class="bg-base-100 rounded-2xl border border-base-200 w-full max-w-md p-6 shadow-xl">
			<div class="flex items-center justify-between mb-4">
				<h2 class="text-lg font-medium">Two-Factor Authentication (2FA)</h2>
				<button
					type="button"
					class="text-base-content/40 hover:text-base-content text-sm cursor-pointer"
					@click="$emit('close')"
				>
					✕
				</button>
			</div>

			<div v-if="loading" class="text-sm text-base-content/50 py-6 text-center">
				Generating TOTP enrollment secret...
			</div>

			<div v-else-if="statusBanner" class="flex flex-col gap-4">
				<div class="rounded-xl p-4 text-sm" style="background: #d1fae5; color: #065f46">
					{{ statusBanner }}
				</div>
				<AppButton :fullWidth="true" @click="$emit('close')">Done</AppButton>
			</div>

			<!-- Flux désactivation 2FA lorsque déjà active -->
			<form v-else-if="isAlreadyEnabled" class="flex flex-col gap-4" @submit.prevent="handleDisable">
				<div class="rounded-xl p-4 text-sm" style="background: #d1fae5; color: #065f46">
					Two-factor authentication is currently enabled on your account.
				</div>
				<p class="text-sm text-base-content/60">
					Enter your current password to disable 2FA on this account.
				</p>
				<AppInput
					label="Current password"
					placeholder="••••••••"
					type="password"
					:required="true"
					:error="codeError"
					v-model="disablePassword"
				/>
				<div class="flex justify-end gap-2 mt-2">
					<AppButton type="button" variant="ghost" @click="$emit('close')">Cancel</AppButton>
					<button
						type="submit"
						class="btn rounded-xl text-white"
						style="background: #ef4444; border: none"
						:disabled="submitting"
					>
						{{ submitting ? 'Disabling...' : 'Disable 2FA' }}
					</button>
				</div>
			</form>

			<!-- Flux activation 2FA -->
			<div v-else class="flex flex-col gap-4">
				<p class="text-sm text-base-content/60">
					Add this account to your authenticator app (Google Authenticator, FreeOTP, Bitwarden)
					using the secret key or URI below, then confirm with a 6-digit code.
				</p>

				<div class="bg-base-200 rounded-xl p-4 border border-base-300 flex flex-col gap-2">
					<span class="text-xs font-medium text-base-content/40">SECRET KEY (BASE32)</span>
					<code class="text-sm font-mono tracking-wider select-all">{{ setupData.secret }}</code>
					<span class="text-xs font-medium text-base-content/40 mt-2">OTPAUTH URI</span>
					<code class="text-xs font-mono break-all text-base-content/70 select-all">
						{{ setupData.otpauth_uri }}
					</code>
				</div>

				<AppInput
					label="Verification code (6 digits)"
					placeholder="123456"
					:required="true"
					:error="codeError"
					v-model="code"
				/>

				<div class="flex justify-end gap-2 mt-2">
					<AppButton variant="ghost" @click="$emit('close')">Cancel</AppButton>
					<AppButton :disabled="submitting" @click="handleEnable">
						{{ submitting ? 'Enabling...' : 'Enable 2FA' }}
					</AppButton>
				</div>
			</div>
		</div>
		</div>
	</Teleport>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import AppButton from '../ui/AppButton.vue'
import AppInput from '../ui/AppInput.vue'
import { useAuth } from '../../composables/useAuth'

const props = defineProps({
	open: {
		type: Boolean,
		default: false,
	},
})

defineEmits(['close'])

const { user, setupTotp, enableTotp, disableTotp } = useAuth()

const loading = ref(false)
const submitting = ref(false)
const statusBanner = ref('')
const code = ref('')
const disablePassword = ref('')
const codeError = ref('')
const setupData = ref({ secret: '', otpauth_uri: '' })

const isAlreadyEnabled = computed(() => Boolean(user.value?.totp_enabled))

watch(
	() => props.open,
	async (isOpen) => {
		if (!isOpen) return
		statusBanner.value = ''
		code.value = ''
		disablePassword.value = ''
		codeError.value = ''
		if (isAlreadyEnabled.value) {
			return
		}
		loading.value = true
		try {
			setupData.value = await setupTotp()
		} catch (err) {
			codeError.value = err?.message || 'Unable to initialize 2FA setup'
		} finally {
			loading.value = false
		}
	},
)

const handleEnable = async () => {
	codeError.value = ''
	if (!/^\d{6}$/.test(code.value.trim())) {
		codeError.value = 'Enter a valid 6-digit code'
		return
	}
	submitting.value = true
	try {
		await enableTotp(code.value.trim())
		statusBanner.value = 'Two-factor authentication is now enabled on your account.'
	} catch (err) {
		codeError.value = err?.message || 'Invalid verification code'
	} finally {
		submitting.value = false
	}
}

const handleDisable = async () => {
	codeError.value = ''
	if (!disablePassword.value) {
		codeError.value = 'Current password is required'
		return
	}
	submitting.value = true
	try {
		await disableTotp(disablePassword.value)
		disablePassword.value = ''
		statusBanner.value = 'Two-factor authentication has been disabled.'
	} catch (err) {
		codeError.value = err?.message || 'Unable to disable 2FA'
	} finally {
		submitting.value = false
	}
}
</script>
