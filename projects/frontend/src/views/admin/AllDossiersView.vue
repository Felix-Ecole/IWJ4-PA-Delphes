<template>
  <div class="min-h-screen bg-base-200 flex">
    <AppSidebar :links="links" :user="activeUser" :dark="true" @logout="logout" />
    <main class="flex-1 min-w-0 flex flex-col">
      <AppTopbar title="All Dossiers" :userName="activeUser.name" :dark="true" />
      <div class="flex-1 p-4 sm:p-8">
        <div class="flex justify-between items-center mb-6">
          <div>
            <h1 class="text-2xl font-medium">All Dossiers</h1>
            <p class="text-sm text-base-content/50 mt-1">{{ filteredDossiers.length }} dossiers</p>
          </div>
        </div>
        <p v-if="errorMessage" class="alert alert-error text-sm mb-4">{{ errorMessage }}</p>

        <div class="bg-base-100 rounded-xl border border-base-200">
          <div class="p-4 border-b border-base-200">
            <input
              type="text"
              placeholder="Search by title or author..."
              class="input w-full bg-base-200 border border-base-300 text-sm"
              v-model="search"
            />
          </div>
          <div class="overflow-x-auto">
          <table class="w-full min-w-[640px]">
            <thead>
              <tr class="text-xs text-base-content/40 border-b border-base-200">
                <th class="text-left p-4 font-medium">AUTHOR</th>
                <th class="text-left p-4 font-medium">CAMPAIGN</th>
                <th class="text-left p-4 font-medium">PROJECT</th>
                <th class="text-right p-4 font-medium">BUDGET</th>
                <th class="text-right p-4 font-medium">STATUS</th>
                <th class="text-right p-4 font-medium"></th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="dossier in filteredDossiers"
                :key="dossier.id"
                class="border-b border-base-200 last:border-0 hover:bg-base-200 cursor-pointer"
                @click="$router.push(`/commission/dossiers/${dossier.id}`)"
              >
                <td class="p-4">
                  <div class="flex items-center gap-3">
                    <div
                      class="w-8 h-8 rounded-full flex items-center justify-center text-xs font-medium text-white"
                      style="background: #6495ed"
                    >
                      {{ dossier.author?.initials }}
                    </div>
                    <div>
                      <p class="text-sm font-medium">{{ dossier.author?.name }}</p>
                      <p class="text-xs text-base-content/50">{{ dossier.author?.department }}</p>
                    </div>
                  </div>
                </td>
                <td class="p-4 text-sm text-base-content/50">{{ dossier.campaign_name }}</td>
                <td class="p-4 text-sm font-medium">{{ dossier.title }}</td>
                <td class="p-4 text-sm text-right font-medium">
                  {{ formatCurrency(dossier.budget) }}
                </td>
                <td class="p-4 text-right">
                  <AppBadge :variant="dossier.status.toLowerCase()">{{ dossier.status }}</AppBadge>
                </td>
                <td class="p-4 text-right text-sm" style="color: #6495ed">👁 Review</td>
              </tr>
            </tbody>
          </table>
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
import { useApi } from '../../composables/useApi'
import { formatCurrency } from '../../utils/formatters'

const { user, logout } = useAuth()
const { get } = useApi()
const search = ref('')
const dossiers = ref([])
const errorMessage = ref('')

const activeUser = computed(() => user.value || { name: '', role: 'Super Admin', initials: 'SA' })

const links = [
  { to: '/admin', label: 'Dashboard' },
  { to: '/admin/dossiers', label: 'All Dossiers' },
  { to: '/admin/phases', label: 'Phase Management' },
  { to: '/admin/users', label: 'Users' },
]

onMounted(async () => {
  errorMessage.value = ''
  try {
    dossiers.value = await get('/dossiers')
  } catch (err) {
    errorMessage.value = err?.message || 'Failed to load dossiers'
  }
})

const filteredDossiers = computed(() =>
  dossiers.value.filter(
    (d) =>
      d.title.toLowerCase().includes(search.value.toLowerCase()) ||
      (d.author?.name || '').toLowerCase().includes(search.value.toLowerCase()),
  ),
)
</script>
