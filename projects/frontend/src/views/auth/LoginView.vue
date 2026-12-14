<template>
  <div class="min-h-screen bg-base-200 flex flex-col items-center justify-center p-4">
    <h1 class="text-4xl font-medium mb-8" style="color: #6495ed">Delphes</h1>

    <div class="bg-base-100 rounded-2xl p-8 w-full max-w-sm border border-base-200">
      <div v-if="!requiresTotp" class="flex flex-col gap-5">
        <AppInput
          label="Email address"
          placeholder="you@company.com"
          type="email"
          :required="true"
          :error="errors.email"
          v-model="form.email"
        />
        <AppInput
          label="Password"
          placeholder="••••••••"
          type="password"
          :required="true"
          :error="errors.password"
          v-model="form.password"
        />
        <p v-if="errors.general" class="text-xs text-red-500 text-center">{{ errors.general }}</p>
        <AppButton :fullWidth="true" @click="handleLogin">
          {{ submitting ? 'Signing in...' : 'Sign in' }}
        </AppButton>
        <p class="text-center text-xs text-base-content/40">Two-factor authentication available</p>
      </div>

      <div v-else class="flex flex-col gap-5">
        <div>
          <h2 class="text-lg font-medium">Two-factor verification</h2>
          <p class="text-xs text-base-content/50 mt-1">
            Enter the 6-digit code from your authenticator app.
          </p>
        </div>

        <AppInput
          label="Authentication code"
          placeholder="123456"
          type="text"
          :required="true"
          :error="errors.totp"
          v-model="form.totpCode"
        />

        <p v-if="errors.general" class="text-xs text-red-500 text-center">{{ errors.general }}</p>

        <AppButton :fullWidth="true" @click="handleTotpVerify">
          {{ submitting ? 'Verifying...' : 'Verify code' }}
        </AppButton>

        <button
          type="button"
          class="text-xs text-base-content/50 hover:text-base-content text-center"
          @click="handleBackToLogin"
        >
          ← Back to sign in
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import AppInput from '../../components/ui/AppInput.vue'
import AppButton from '../../components/ui/AppButton.vue'
import { useAuth } from '../../composables/useAuth'

const { login, verifyTotp, cancelTotpStep, requiresTotp } = useAuth()

const submitting = ref(false)

const form = reactive({
  email: '',
  password: '',
  totpCode: '',
})

const errors = reactive({
  email: '',
  password: '',
  totp: '',
  general: '',
})

const handleLogin = async () => {
  errors.email = ''
  errors.password = ''
  errors.general = ''

  if (!form.email) {
    errors.email = 'Email is required'
    return
  }
  if (!form.email.includes('@')) {
    errors.email = 'Invalid email address'
    return
  }
  if (!form.password) {
    errors.password = 'Password is required'
    return
  }
  if (form.password.length < 6) {
    errors.password = 'Password must be at least 6 characters'
    return
  }

  submitting.value = true
  try {
    await login(form.email, form.password)
  } catch (err) {
    errors.general = err?.message || 'Sign in failed'
  } finally {
    submitting.value = false
  }
}

const handleTotpVerify = async () => {
  errors.totp = ''
  errors.general = ''

  if (!/^\d{6}$/.test(form.totpCode.trim())) {
    errors.totp = 'Code must be 6 digits'
    return
  }

  submitting.value = true
  try {
    await verifyTotp(form.totpCode.trim())
  } catch (err) {
    errors.general = err?.message || 'Invalid verification code'
  } finally {
    submitting.value = false
  }
}

const handleBackToLogin = () => {
  form.totpCode = ''
  errors.totp = ''
  errors.general = ''
  cancelTotpStep()
}
</script>
