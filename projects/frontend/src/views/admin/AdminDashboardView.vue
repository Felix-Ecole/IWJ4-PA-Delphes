<template>
  <div class="min-h-screen bg-base-200 flex">
    <AppSidebar :links="links" :user="activeUser" :dark="true" @logout="logout" />
    <main class="flex-1 flex flex-col">
      <AppTopbar title="Dashboard" :userName="activeUser.name" :dark="true" />
      <div class="flex-1 p-8">
        <h1 class="text-2xl font-medium">Overview</h1>
        <p class="text-sm text-base-content/50 mt-1 mb-6">All campaigns</p>

        <div class="grid grid-cols-4 gap-4 mb-8">
          <div
            v-for="stat in stats"
            :key="stat.label"
            class="bg-base-100 rounded-xl p-5 border border-base-200"
          >
            <p class="text-3xl font-medium">{{ stat.value }}</p>
            <p class="text-sm text-base-content/50 mt-1">{{ stat.label }}</p>
          </div>
        </div>

        <div class="bg-base-100 rounded-xl border border-base-200 mb-6">
          <div class="p-5 border-b border-base-200">
            <p class="text-xs font-medium text-base-content/40">CAMPAIGN BREAKDOWN</p>
          </div>
          <table class="w-full">
            <thead>
              <tr class="text-xs text-base-content/40 border-b border-base-200">
                <th class="text-left p-4 font-medium">CAMPAIGN</th>
                <th class="text-left p-4 font-medium">CLOSES</th>
                <th class="text-right p-4 font-medium">SUBMISSIONS</th>
                <th class="text-right p-4 font-medium">STATUS</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="campaign in campaigns"
                :key="campaign.id"
                class="border-b border-base-200 last:border-0"
              >
                <td class="p-4 text-sm font-medium">{{ campaign.name }}</td>
                <td class="p-4 text-sm text-base-content/50">{{ formatDate(campaign.closes_at) }}</td>
                <td class="p-4 text-sm text-right">{{ campaign.submissions_count }}</td>
                <td class="p-4 text-right">
                  <AppBadge :variant="campaign.status.toLowerCase()">{{ campaign.status }}</AppBadge>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="bg-base-100 rounded-xl border border-base-200">
          <div class="p-5 border-b border-base-200 flex justify-between items-center">
            <p class="text-xs font-medium text-base-content/40">PENDING REVIEW</p>
            <span class="text-sm font-medium" style="color: #f59e0b">
              {{ pending.length }} awaiting
            </span>
          </div>
          <div class="flex flex-col">
            <div
              v-for="dossier in pending"
              :key="dossier.id"
              class="p-4 border-b border-base-200 last:border-0 flex justify-between items-center"
            >
              <div>
                <p class="text-sm font-medium">{{ dossier.title }}</p>
                <p class="text-xs text-base-content/50 mt-1">
                  {{ dossier.author?.name }} · {{ dossier.campaign_name }}
                </p>
              </div>
              <div class="flex items-center gap-4">
                <span class="text-sm font-medium">{{ formatCurrency(dossier.budget) }}</span>
                <AppBadge variant="pending">Pending</AppBadge>
              </div>
            </div>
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
import AppBadge from '../../components/ui/AppBadge.vue'
import { useAuth } from '../../composables/useAuth'
import { useApi, isBackendStubError } from '../../composables/useApi'
import { fallbackCampaigns, fallbackDossiers } from '../../mocks/fallbackData'
import { formatCurrency, formatDate } from '../../utils/formatters'

const { user, logout } = useAuth()
const { get } = useApi()

const activeUser = computed(
  () => user.value || { name: 'Jean-François Morea', role: 'Super Admin', initials: 'JM' },
)

const links = [
  { to: '/admin', label: 'Dashboard' },
  { to: '/admin/dossiers', label: 'All Dossiers' },
  { to: '/admin/phases', label: 'Phase Management' },
]

const campaigns = ref([])
const pending = ref([])
const statsData = ref({
  total_submissions: 0,
  approved_count: 0,
  acceptance_rate: 0,
  total_budget: 0,
})

const stats = computed(() => [
  { value: String(statsData.value.total_submissions), label: 'Total submissions' },
  { value: String(statsData.value.approved_count), label: 'Approved' },
  { value: `${Math.round(statsData.value.acceptance_rate)}%`, label: 'Acceptance rate' },
  { value: formatCurrency(statsData.value.total_budget), label: 'Total budget' },
])

onMounted(async () => {
  try {
    const data = await get('/admin/stats')
    statsData.value = data
    campaigns.value = data.campaigns || []
    pending.value = data.pending_dossiers || []
  } catch (err) {
    if (isBackendStubError(err)) {
      const approved = fallbackDossiers.filter((d) => d.status === 'Approved')
      const totalBudget = fallbackDossiers.reduce((sum, d) => sum + d.budget, 0)
      statsData.value = {
        total_submissions: fallbackDossiers.length,
        approved_count: approved.length,
        acceptance_rate: (approved.length / fallbackDossiers.length) * 100,
        total_budget: totalBudget,
      }
      campaigns.value = fallbackCampaigns
      pending.value = fallbackDossiers.filter((d) => d.status === 'Pending')
    }
  }
})
</script>
