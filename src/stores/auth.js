import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { isBackendStubError, useApi } from '../composables/useApi'

const TOKEN_STORAGE_KEY = 'delphes_access_token'
const STUB_USER_STORAGE_KEY = 'delphes_stub_user'

function resolveStubUser(email) {
  const lower = email.toLowerCase()
  if (lower.includes('admin')) {
    return {
      id: 99,
      name: 'Jean-François Morea',
      role: 'Super Admin',
      email,
      initials: 'JM',
      department: 'Administration',
      totp_enabled: false,
    }
  }
  if (lower.includes('commission')) {
    return {
      id: 3,
      name: 'Marie Leclerc',
      role: 'Commission Member',
      email,
      initials: 'ML',
      department: 'Commission',
      totp_enabled: false,
    }
  }
  if (lower.includes('manager')) {
    return {
      id: 10,
      name: 'Marc Lefèvre',
      role: 'Manager',
      email,
      initials: 'ML',
      department: 'Technology',
      totp_enabled: false,
    }
  }
  return {
    id: 1,
    name: 'Sophie Martin',
    role: 'Employee',
    email,
    initials: 'SM',
    department: 'Technology',
    totp_enabled: false,
  }
}

export const useAuthStore = defineStore('auth', () => {
  const savedStub = localStorage.getItem(STUB_USER_STORAGE_KEY)
  const user = ref(savedStub ? JSON.parse(savedStub) : null)
  const accessToken = ref(localStorage.getItem(TOKEN_STORAGE_KEY))
  const challengeToken = ref(null)
  const requiresTotp = ref(false)
  const pendingStubEmail = ref('')

  const isAuthenticated = computed(() => Boolean(user.value && (accessToken.value || savedStub || user.value._stub)))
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
    try {
      // Point de branchement binôme : POST /api/auth/login
      const data = await api.post(
        '/auth/login',
        { email, password },
        { skipAuthRedirect: true },
      )
      if (data?.requires_totp) {
        requiresTotp.value = true
        challengeToken.value = data.challenge_token
        return { success: true, requiresTotp: true }
      }
      setSession(data.access_token, data.user)
      return { success: true, requiresTotp: false, user: data.user }
    } catch (err) {
      // Mode repli phase 1 uniquement si l'endpoint binôme retourne 501 ou backend absent
      if (isBackendStubError(err) && email && password) {
        if (email.toLowerCase().includes('2fa')) {
          requiresTotp.value = true
          challengeToken.value = 'stub-challenge-token'
          pendingStubEmail.value = email
          return { success: true, requiresTotp: true, stub: true }
        }
        const stubUser = { ...resolveStubUser(email), _stub: true }
        localStorage.setItem(STUB_USER_STORAGE_KEY, JSON.stringify(stubUser))
        setSession('stub-token', stubUser)
        return { success: true, requiresTotp: false, user: stubUser, stub: true }
      }
      throw err
    }
  }

  const verifyTotp = async (code) => {
    const api = useApi()
    try {
      // Point de branchement binôme : POST /api/auth/totp/verify
      const data = await api.post(
        '/auth/totp/verify',
        { challenge_token: challengeToken.value, code },
        { skipAuthRedirect: true },
      )
      setSession(data.access_token, data.user)
      return { success: true, user: data.user }
    } catch (err) {
      if (isBackendStubError(err) && challengeToken.value === 'stub-challenge-token') {
        const stubUser = { ...resolveStubUser(pendingStubEmail.value || 'sophie@company.com'), totp_enabled: true, _stub: true }
        localStorage.setItem(STUB_USER_STORAGE_KEY, JSON.stringify(stubUser))
        setSession('stub-token', stubUser)
        return { success: true, user: stubUser, stub: true }
      }
      throw err
    }
  }

  const fetchMe = async () => {
    if (!accessToken.value || accessToken.value === 'stub-token') {
      return user.value
    }
    const api = useApi()
    try {
      // Point de branchement binôme : GET /api/auth/me
      const profile = await api.get('/auth/me')
      user.value = profile
      return profile
    } catch (err) {
      if (!isBackendStubError(err)) {
        logout()
      }
      return null
    }
  }

  const setupTotp = async () => {
    const api = useApi()
    try {
      return await api.post('/auth/totp/setup', {})
    } catch (err) {
      if (isBackendStubError(err)) {
        const email = user.value?.email || 'user@company.com'
        const secret = 'JBSWY3DPEHPK3PXP'
        return {
          secret,
          otpauth_uri: `otpauth://totp/Delphes:${encodeURIComponent(email)}?secret=${secret}&issuer=Delphes`,
          stub: true,
        }
      }
      throw err
    }
  }

  const enableTotp = async (code) => {
    const api = useApi()
    try {
      const updated = await api.post('/auth/totp/enable', { code })
      user.value = updated
      return updated
    } catch (err) {
      if (isBackendStubError(err) && user.value) {
        user.value = { ...user.value, totp_enabled: true }
        if (user.value._stub) {
          localStorage.setItem(STUB_USER_STORAGE_KEY, JSON.stringify(user.value))
        }
        return user.value
      }
      throw err
    }
  }

  const cancelTotpStep = () => {
    requiresTotp.value = false
    challengeToken.value = null
    pendingStubEmail.value = ''
  }

  const logout = async () => {
    const api = useApi()
    try {
      if (accessToken.value && accessToken.value !== 'stub-token') {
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
      localStorage.removeItem(STUB_USER_STORAGE_KEY)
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
    cancelTotpStep,
    logout,
  }
})
