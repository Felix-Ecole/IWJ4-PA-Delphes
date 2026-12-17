import { storeToRefs } from 'pinia'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

export function getHomeRouteForRole(role) {
  if (role === 'Super Admin') return '/admin'
  if (role === 'Commission Member') return '/commission'
  return '/dashboard'
}

export function useAuth() {
  const authStore = useAuthStore()
  const router = useRouter()

  const {
    user,
    isAuthenticated,
    requiresTotp,
    isAdmin,
    isCommission,
    isManager,
    isEmployee,
  } = storeToRefs(authStore)

  const login = async (email, password) => {
    const result = await authStore.login(email, password)
    if (result?.success && !result.requiresTotp) {
      await router.push(getHomeRouteForRole(authStore.user?.role))
    }
    return result
  }

  const verifyTotp = async (code) => {
    const result = await authStore.verifyTotp(code)
    if (result?.success) {
      await router.push(getHomeRouteForRole(authStore.user?.role))
    }
    return result
  }

  const logout = async () => {
    await authStore.logout()
    await router.push('/login')
  }

  return {
    user,
    isAuthenticated,
    requiresTotp,
    isAdmin,
    isCommission,
    isManager,
    isEmployee,
    login,
    verifyTotp,
    setupTotp: authStore.setupTotp,
    enableTotp: authStore.enableTotp,
    disableTotp: authStore.disableTotp,
    cancelTotpStep: authStore.cancelTotpStep,
    logout,
  }
}
