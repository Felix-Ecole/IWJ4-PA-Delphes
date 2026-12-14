<template>
  <div class="min-h-screen bg-base-200 flex flex-col items-center justify-center p-6 text-center">
    <p class="text-5xl font-medium mb-3" style="color: #6495ed">404</p>
    <h1 class="text-xl font-medium mb-2">Page not found</h1>
    <p class="text-sm text-base-content/50 mb-6">
      The requested route does not exist or you do not have access to it.
    </p>
    <AppButton @click="goHome">Return to workspace</AppButton>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import AppButton from '../components/ui/AppButton.vue'
import { useAuth, getHomeRouteForRole } from '../composables/useAuth'

const router = useRouter()
const { isAuthenticated, user } = useAuth()

const goHome = () => {
  if (isAuthenticated.value) {
    router.push(getHomeRouteForRole(user.value?.role))
  } else {
    router.push('/login')
  }
}
</script>
