import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useApi } from '../composables/useApi'

const TOKEN_STORAGE_KEY = 'delphes_access_token'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const accessToken = ref(localStorage.getItem(TOKEN_STORAGE_KEY))
  const challengeToken = ref(null)
  const requiresTotp = ref(false)

  const isAuthenticated = computed(() => Boolean(user.value && accessToken.value))
  const isAdmin = computed(() => user.value?.role === 'Super Admin')
  const isCommission = computed(() => user.value?.role === 'Commission Member')
  const isManager = computed(() => user.value?.role === 'Manager')
  const isEmployee = computed(() => user.value?.role === 'Employee')

  const setSession = (token, userData) => {
    accessToken.value = token
    user.value = userData
    challengeToken.value = null
    requiresTotp.value = false
    if (token) {
      localStorage.setItem(TOKEN_STORAGE_KEY, token)
    }
  }

  const login = async (email, password) => {
    const api = useApi()
    const data = await api.post('/auth/login', { email, password }, { skipAuthRedirect: true })
    if (data?.requires_totp) {
      requiresTotp.value = true
      challengeToken.value = data.challenge_token
      return { success: true, requiresTotp: true }
    }
    setSession(data.access_token, data.user)
    return { success: true, requiresTotp: false, user: data.user }
  }

  const verifyTotp = async (code) => {
    const api = useApi()
    const data = await api.post(
      '/auth/totp/verify',
      { challenge_token: challengeToken.value, code },
      { skipAuthRedirect: true },
    )
    setSession(data.access_token, data.user)
    return { success: true, user: data.user }
  }

  const fetchMe = async () => {
    if (!accessToken.value) {
      return null
    }
    const api = useApi()
    try {
      const profile = await api.get('/auth/me')
      user.value = profile
      return profile
    } catch {
      await logout()
      return null
    }
  }

  const setupTotp = async () => {
    const api = useApi()
    return await api.post('/auth/totp/setup', {})
  }

  const enableTotp = async (code) => {
    const api = useApi()
    const updated = await api.post('/auth/totp/enable', { code })
    user.value = updated
    return updated
  }

  const disableTotp = async (password) => {
    const api = useApi()
    const res = await api.post('/auth/totp/disable', { password })
    if (user.value) {
      user.value = { ...user.value, totp_enabled: Boolean(res?.totp_enabled) }
    }
    return res
  }

  const cancelTotpStep = () => {
    requiresTotp.value = false
    challengeToken.value = null
  }

  const requestPasswordReset = async (email) => {
    const api = useApi()
    return await api.post('/auth/forgot-password', { email }, { skipAuthRedirect: true })
  }

  const confirmPasswordReset = async (token, newPassword) => {
    const api = useApi()
    return await api.post(
      '/auth/reset-password',
      { token, new_password: newPassword },
      { skipAuthRedirect: true },
    )
  }

  const logout = async () => {
    const api = useApi()
    try {
      if (accessToken.value) {
        await api.post('/auth/logout', {}, { skipAuthRedirect: true })
      }
    } catch {
      // Nettoyage local garanti même si le serveur ne répond pas
    } finally {
      user.value = null
      accessToken.value = null
      challengeToken.value = null
      requiresTotp.value = false
      localStorage.removeItem(TOKEN_STORAGE_KEY)
    }
  }

  return {
    user,
    accessToken,
    requiresTotp,
    isAuthenticated,
    isAdmin,
    isCommission,
    isManager,
    isEmployee,
    login,
    verifyTotp,
    fetchMe,
    setupTotp,
    enableTotp,
    disableTotp,
    cancelTotpStep,
    requestPasswordReset,
    confirmPasswordReset,
    logout,
  }
})
