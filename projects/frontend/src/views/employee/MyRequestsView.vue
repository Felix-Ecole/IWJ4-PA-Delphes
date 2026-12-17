<template>
  <div class="min-h-screen bg-base-200 flex">
    <AppSidebar :links="links" :user="activeUser" @logout="logout" />
    <main class="flex-1 min-w-0 flex flex-col">
      <AppTopbar title="My Requests" :userName="activeUser.name" />
      <div class="flex-1 p-4 sm:p-8">
        <div class="flex flex-wrap justify-between items-start gap-3 mb-6">
          <div>
            <h1 class="text-2xl font-medium">
              {{ isManager ? 'My & Team Requests' : 'My Requests' }}
            </h1>
            <p class="text-sm text-base-content/50 mt-1">{{ requests.length }} total submissions</p>
          </div>
          <AppButton @click="$router.push('/new-request')">+ New request</AppButton>
        </div>

        <p v-if="errorMessage" class="alert alert-error text-sm mb-4">{{ errorMessage }}</p>
        <div v-if="loading" class="text-sm text-base-content/50">Loading requests...</div>
        <div v-else class="flex flex-col gap-3">
          <div
            v-for="request in requests"
            :key="request.id"
            class="bg-base-100 rounded-xl p-4 flex justify-between items-center border border-base-200"
          >
            <div>
              <p class="font-medium text-sm">{{ request.title }}</p>
              <p class="text-xs text-base-content/50 mt-1">
                {{ request.campaign_name }} · {{ formatDate(request.submitted_at) }} ·
                <strong>{{ formatCurrency(request.budget) }}</strong>
              </p>
            </div>
            <AppBadge :variant="request.status.toLowerCase()">{{ request.status }}</AppBadge>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import AppSidebar from '../../components/layout/AppSidebar.vue'
import AppTopbar from '../../components/layout/AppTopbar.vue'
import AppButton from '../../components/ui/AppButton.vue'
import AppBadge from '../../components/ui/AppBadge.vue'
import { useAuth } from '../../composables/useAuth'
import { useApi } from '../../composables/useApi'
import { formatCurrency, formatDate } from '../../utils/formatters'

const { user, isManager, logout } = useAuth()
const { get, loading } = useApi()
const errorMessage = ref('')

const activeUser = computed(() => user.value || { name: '', role: 'Employee', initials: 'EM' })

const links = [
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/new-request', label: '+ New Request' },
  { to: '/my-requests', label: 'My Requests' },
]

const requests = ref([])

onMounted(async () => {
  errorMessage.value = ''
  try {
    requests.value = await get(isManager.value ? '/dossiers' : '/dossiers?mine=true')
  } catch (err) {
    errorMessage.value = err?.message || 'Failed to load requests'
  }
})
</script>
