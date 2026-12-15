<template>
  <div class="min-h-screen bg-base-200 flex flex-col items-center justify-center p-4">
    <h1 class="text-4xl font-medium mb-8" style="color: #6495ed">Delphes</h1>

    <div class="bg-base-100 rounded-2xl p-8 w-full max-w-sm border border-base-200 shadow-sm">
      <form
        v-if="!requiresTotp && mode === 'login'"
        class="flex flex-col gap-5"
        @submit.prevent="handleLogin"
      >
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
        <p v-if="successMsg" class="text-xs text-emerald-600 text-center">{{ successMsg }}</p>
        <AppButton type="submit" :fullWidth="true">
          {{ submitting ? 'Signing in...' : 'Sign in' }}
        </AppButton>
        <div class="flex items-center justify-between text-xs text-base-content/50">
          <span>Two-factor authentication available</span>
          <button
            type="button"
            class="font-medium hover:underline cursor-pointer"
            style="color: #6495ed"
            @click="switchMode('forgot')"
          >
            Forgot password?
          </button>
        </div>
      </form>

      <form
        v-else-if="!requiresTotp && mode === 'forgot'"
        class="flex flex-col gap-5"
        @submit.prevent="handleForgot"
      >
        <div>
          <h2 class="text-lg font-medium">Reset password</h2>
          <p class="text-xs text-base-content/50 mt-1">
            Enter your account email to receive a reset link and token.
          </p>
        </div>
        <AppInput
          label="Email address"
          placeholder="you@company.com"
          type="email"
          :required="true"
          :error="errors.email"
          v-model="form.email"
        />
        <p v-if="errors.general" class="text-xs text-red-500 text-center">{{ errors.general }}</p>
        <p v-if="successMsg" class="text-xs text-emerald-600 text-center">{{ successMsg }}</p>
        <AppButton type="submit" :fullWidth="true">
          {{ submitting ? 'Sending...' : 'Send reset link' }}
        </AppButton>
        <div class="flex items-center justify-between text-xs text-base-content/50">
          <button type="button" class="hover:text-base-content" @click="switchMode('login')">
            ← Back to sign in
          </button>
          <button
            type="button"
            class="font-medium hover:underline"
            style="color: #6495ed"
            @click="switchMode('reset')"
          >
            I have a token
          </button>
        </div>
      </form>

      <form
        v-else-if="!requiresTotp && mode === 'reset'"
        class="flex flex-col gap-5"
        @submit.prevent="handleReset"
      >
        <div>
          <h2 class="text-lg font-medium">Set new password</h2>
          <p class="text-xs text-base-content/50 mt-1">
            Paste the reset token from your email and choose a new password.
          </p>
        </div>
        <AppInput
          label="Reset token"
          placeholder="Paste token..."
          type="text"
          :required="true"
          :error="errors.token"
          v-model="form.resetToken"
        />
        <AppInput
          label="New password"
          placeholder="At least 6 characters"
          type="password"
          :required="true"
          :error="errors.password"
          v-model="form.newPassword"
        />
        <p v-if="errors.general" class="text-xs text-red-500 text-center">{{ errors.general }}</p>
        <AppButton type="submit" :fullWidth="true">
          {{ submitting ? 'Updating...' : 'Update password' }}
        </AppButton>
        <button
          type="button"
          class="text-xs text-base-content/50 hover:text-base-content text-center"
          @click="switchMode('login')"
        >
          ← Back to sign in
        </button>
      </form>

      <form v-else class="flex flex-col gap-5" @submit.prevent="handleTotpVerify">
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

        <AppButton type="submit" :fullWidth="true">
          {{ submitting ? 'Verifying...' : 'Verify code' }}
        </AppButton>

        <button
          type="button"
          class="text-xs text-base-content/50 hover:text-base-content text-center"
          @click="handleBackToLogin"
        >
          ← Back to sign in
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import AppInput from '../../components/ui/AppInput.vue'
import AppButton from '../../components/ui/AppButton.vue'
import { useAuth } from '../../composables/useAuth'
import { useAuthStore } from '../../stores/auth'

const route = useRoute()
const authStore = useAuthStore()
const { login, verifyTotp, cancelTotpStep, requiresTotp } = useAuth()

const submitting = ref(false)
const mode = ref('login') // 'login' | 'forgot' | 'reset'
const successMsg = ref('')

const form = reactive({
  email: '',
  password: '',
  totpCode: '',
  resetToken: '',
  newPassword: '',
})

const errors = reactive({
  email: '',
  password: '',
  totp: '',
  token: '',
  general: '',
})

onMounted(() => {
  const tokenFromQuery = route.query?.reset_token
  if (typeof tokenFromQuery === 'string' && tokenFromQuery.trim()) {
    form.resetToken = tokenFromQuery.trim()
    mode.value = 'reset'
  }
})

const clearMessages = () => {
  errors.email = ''
  errors.password = ''
  errors.totp = ''
  errors.token = ''
  errors.general = ''
  successMsg.value = ''
}

const switchMode = (nextMode) => {
  clearMessages()
  mode.value = nextMode
}

const handleLogin = async () => {
  clearMessages()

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

const handleForgot = async () => {
  clearMessages()
  if (!form.email || !form.email.includes('@')) {
    errors.email = 'Valid email is required'
    return
  }
  submitting.value = true
  try {
    const res = await authStore.requestPasswordReset(form.email)
    successMsg.value = res?.message || 'Reset email sent if account exists.'
  } catch (err) {
    errors.general = err?.message || 'Unable to send reset request'
  } finally {
    submitting.value = false
  }
}

const handleReset = async () => {
  clearMessages()
  if (!form.resetToken.trim()) {
    errors.token = 'Reset token is required'
    return
  }
  if (!form.newPassword || form.newPassword.length < 6) {
    errors.password = 'Password must be at least 6 characters'
    return
  }
  submitting.value = true
  try {
    const res = await authStore.confirmPasswordReset(form.resetToken.trim(), form.newPassword)
    form.resetToken = ''
    form.newPassword = ''
    mode.value = 'login'
    successMsg.value = res?.message || 'Password updated. You can sign in now.'
  } catch (err) {
    errors.general = err?.message || 'Invalid or expired reset token'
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
  clearMessages()
  cancelTotpStep()
}
</script>
