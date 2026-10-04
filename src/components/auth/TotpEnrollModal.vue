<template>
  <div v-if="open" class="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
    <div class="bg-base-100 rounded-2xl border border-base-200 w-full max-w-md p-6">
      <div class="flex items-center justify-between mb-4">
        <h2 class="text-lg font-medium">Two-Factor Authentication (2FA)</h2>
        <button class="text-base-content/40 hover:text-base-content text-sm" @click="$emit('close')">
          ✕
        </button>
      </div>

      <div v-if="loading" class="text-sm text-base-content/50 py-6 text-center">
        Generating TOTP enrollment secret...
      </div>

      <div v-else-if="enabled" class="flex flex-col gap-4">
        <div class="rounded-xl p-4 text-sm" style="background: #d1fae5; color: #065f46">
          Two-factor authentication is now enabled on your account.
        </div>
        <AppButton :fullWidth="true" @click="$emit('close')">Done</AppButton>
      </div>

      <div v-else class="flex flex-col gap-4">
        <p class="text-sm text-base-content/60">
          Add this account to your authenticator app (Google Authenticator, FreeOTP, Bitwarden) using
          the secret key or URI below, then confirm with a 6-digit code.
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
          <AppButton @click="handleEnable">Enable 2FA</AppButton>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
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

const { setupTotp, enableTotp } = useAuth()

const loading = ref(false)
const enabled = ref(false)
const code = ref('')
const codeError = ref('')
const setupData = ref({ secret: '', otpauth_uri: '' })

watch(
  () => props.open,
  async (isOpen) => {
    if (!isOpen) return
    enabled.value = false
    code.value = ''
    codeError.value = ''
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
  try {
    await enableTotp(code.value.trim())
    enabled.value = true
  } catch (err) {
    codeError.value = err?.message || 'Invalid verification code'
  }
}
</script>
