<template>
  <div class="min-h-screen bg-base-200 flex">
    <AppSidebar :links="links" :user="activeUser" :dark="true" @logout="logout" />
    <main class="flex-1 min-w-0 flex flex-col">
      <AppTopbar title="Phase Management" :userName="activeUser.name" :dark="true" />
      <div class="flex-1 p-4 sm:p-8">
        <h1 class="text-2xl font-medium">Phase Management</h1>
        <p class="text-sm text-base-content/50 mt-1 mb-8">
          Configure campaign phases and submission windows.
        </p>

        <div class="mb-6">
          <label class="text-sm font-medium mb-2 block">Campaign</label>
          <select
            class="input w-64 bg-base-100 border border-base-300 text-sm"
            v-model="selectedCampaignId"
          >
            <option v-for="c in campaigns" :key="c.id" :value="c.id">{{ c.name }}</option>
          </select>
        </div>

        <div class="flex flex-col gap-4">
          <div
            v-for="phase in phases"
            :key="phase.type"
            class="bg-base-100 rounded-xl p-6 border-2"
            :style="`border-color: ${phaseStyle(phase.type).color}`"
          >
            <div class="flex items-center gap-3 mb-2">
              <div
                class="w-8 h-8 rounded-full flex items-center justify-center"
                :style="`background: ${phaseStyle(phase.type).bgColor}; color: ${phaseStyle(phase.type).color}`"
              >
                {{ phaseStyle(phase.type).icon }}
              </div>
              <h2 class="font-medium">{{ phase.name }}</h2>
              <span
                class="text-xs font-medium px-2 py-0.5 rounded-full"
                :style="`background: ${phaseStyle(phase.type).bgColor}; color: ${phaseStyle(phase.type).color}`"
              >
                {{ phase.status }}
              </span>
            </div>
            <p class="text-sm text-base-content/50 mb-4">{{ phaseStyle(phase.type).description }}</p>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label class="text-xs text-base-content/50 mb-1 block">Start date</label>
                <input
                  type="date"
                  class="input w-full bg-base-200 border border-base-300 text-sm"
                  v-model="phase.start_date"
                />
              </div>
              <div>
                <label class="text-xs text-base-content/50 mb-1 block">End date</label>
                <input
                  type="date"
                  class="input w-full bg-base-200 border border-base-300 text-sm"
                  v-model="phase.end_date"
                />
              </div>
            </div>
          </div>
        </div>

        <div class="flex justify-between items-center mt-6">
          <span v-if="errorMessage" class="text-sm text-red-500">{{ errorMessage }}</span>
          <span v-else-if="saveMessage" class="text-sm text-emerald-600">{{ saveMessage }}</span>
          <span v-else></span>
          <AppButton @click="save">Save phase settings</AppButton>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import AppSidebar from '../../components/layout/AppSidebar.vue'
import AppTopbar from '../../components/layout/AppTopbar.vue'
import AppButton from '../../components/ui/AppButton.vue'
import { useAuth } from '../../composables/useAuth'
import { useApi } from '../../composables/useApi'

const { user, logout } = useAuth()
const { get, put } = useApi()

const activeUser = computed(() => user.value || { name: '', role: 'Super Admin', initials: 'SA' })

const links = [
  { to: '/admin', label: 'Dashboard' },
  { to: '/admin/dossiers', label: 'All Dossiers' },
  { to: '/admin/phases', label: 'Phase Management' },
  { to: '/admin/users', label: 'Users' },
]

const PHASE_META = {
  opening: {
    icon: '✓',
    color: '#00C68D',
    bgColor: '#d1fae5',
    description:
      'Submission window is active. Employees can submit project requests through the portal.',
  },
  review: {
    icon: '⏱',
    color: '#f59e0b',
    bgColor: '#fef3c7',
    description:
      'Commission reviews submitted dossiers. No new submissions are accepted during this phase.',
  },
  closure: {
    icon: '📋',
    color: '#6495ed',
    bgColor: '#eef2ff',
    description:
      'Final decisions are communicated to employees. The campaign is archived and results are published.',
  },
}

const phaseStyle = (type) => PHASE_META[type] || PHASE_META.opening

const campaigns = ref([])
const selectedCampaignId = ref(null)
const phases = ref([])
const saveMessage = ref('')
const errorMessage = ref('')

const loadPhases = async (campaignId) => {
  if (!campaignId) return
  errorMessage.value = ''
  try {
    phases.value = await get(`/campaigns/${campaignId}/phases`)
  } catch (err) {
    errorMessage.value = err?.message || 'Failed to load campaign phases'
  }
}

watch(selectedCampaignId, (id) => {
  saveMessage.value = ''
  loadPhases(id)
})

onMounted(async () => {
  errorMessage.value = ''
  try {
    campaigns.value = await get('/campaigns')
    if (campaigns.value.length) {
      selectedCampaignId.value = campaigns.value[0].id
    }
  } catch (err) {
    errorMessage.value = err?.message || 'Failed to load campaigns'
  }
})

const save = async () => {
  if (!selectedCampaignId.value) return
  saveMessage.value = ''
  errorMessage.value = ''
  const payload = {
    phases: phases.value.map((p) => ({
      type: p.type,
      start_date: p.start_date || null,
      end_date: p.end_date || null,
      status: p.status,
    })),
  }
  try {
    phases.value = await put(`/campaigns/${selectedCampaignId.value}/phases`, payload)
    saveMessage.value = 'Phase settings saved.'
  } catch (err) {
    errorMessage.value = err?.message || 'Failed to save phase settings'
  }
}
</script>
