<template>
  <div class="min-h-screen bg-base-200 flex">
    <AppSidebar :links="links" :user="activeUser" @logout="logout" />
    <main class="flex-1 min-w-0 flex flex-col bg-base-100">
      <AppTopbar title="Dashboard" :userName="activeUser.name" />
      <div class="flex-1 p-4 sm:p-8">
        <h1 class="text-2xl font-medium mb-1">Welcome back, {{ activeUser.name.split(' ')[0] }}</h1>
        <p class="text-sm text-base-content/50 mb-6">Here are the currently active campaigns.</p>

        <AppButton @click="$router.push('/new-request')" class="mb-8">
          + Submit a project request
        </AppButton>

        <p class="text-xs font-medium text-base-content/40 mb-3">CAMPAIGNS</p>
        <p v-if="errorMessage" class="alert alert-error text-sm mb-4">{{ errorMessage }}</p>
        <div v-if="loading" class="text-sm text-base-content/50">Loading campaigns...</div>
        <div v-else class="flex flex-col gap-3">
          <div
            v-for="campaign in campaigns"
            :key="campaign.id"
            class="bg-base-100 rounded-xl p-4 flex items-center gap-4 border border-base-200 hover:border-base-300 cursor-pointer"
          >
            <div
              class="w-10 h-10 rounded-lg flex items-center justify-center text-lg"
              style="background: #eef2ff"
            >
              💼
            </div>
            <div class="flex-1">
              <p class="text-sm font-medium">{{ campaign.name }}</p>
              <p class="text-xs text-base-content/50 mt-0.5">
                📅 Closes {{ formatDate(campaign.closes_at) }} · {{ campaign.submissions_count }} submissions
              </p>
            </div>
            <AppBadge :variant="campaign.status.toLowerCase()">{{ campaign.status }}</AppBadge>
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
import { formatDate } from '../../utils/formatters'

const { user, logout } = useAuth()
const { get, loading } = useApi()
const errorMessage = ref('')

const activeUser = computed(() => user.value || { name: '', role: 'Employee', initials: 'EM' })

const links = [
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/new-request', label: '+ New Request' },
  { to: '/my-requests', label: 'My Requests' },
]

const campaigns = ref([])

onMounted(async () => {
  errorMessage.value = ''
  try {
    campaigns.value = await get('/campaigns')
  } catch (err) {
    errorMessage.value = err?.message || 'Failed to load campaigns'
  }
})
</script>
