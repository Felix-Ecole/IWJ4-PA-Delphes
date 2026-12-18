<template>
  <div class="min-h-screen bg-base-200 flex">
    <AppSidebar :links="links" :user="activeUser" @logout="logout" />
    <main class="flex-1 min-w-0 flex flex-col">
      <AppTopbar title="New Request" :userName="activeUser.name" />
      <div class="flex-1 p-4 sm:p-8">
        <div class="max-w-2xl mx-auto">
          <div class="flex flex-wrap items-center gap-2 mb-8">
            <template v-for="(step, i) in steps" :key="i">
              <div class="flex items-center gap-2">
                <div
                  class="w-6 h-6 rounded-full flex items-center justify-center text-xs font-medium"
                  :style="
                    currentStep >= i
                      ? 'background: #6495ed; color: white'
                      : 'background: #e5e7eb; color: #9ca3af'
                  "
                >
                  {{ i + 1 }}
                </div>
                <span
                  class="text-sm"
                  :style="
                    currentStep === i ? 'color: #6495ed; font-weight: 500' : 'color: #9ca3af'
                  "
                >
                  {{ step }}
                </span>
              </div>
              <div v-if="i < steps.length - 1" class="flex-1 h-px bg-base-300"></div>
            </template>
          </div>

          <div class="bg-base-100 rounded-xl p-5 sm:p-8 border border-base-200">
            <div v-if="currentStep === 0">
              <h2 class="text-lg font-medium mb-1">Select campaign</h2>
              <p class="text-sm text-base-content/50 mb-6">
                Choose the campaign for your project request.
              </p>
              <div class="flex flex-col gap-4">
                <div>
                  <label class="text-sm font-medium mb-2 block">
                    Campaign <span class="text-red-400">*</span>
                  </label>
                  <select
                    class="input w-full bg-base-200 border border-base-300"
                    v-model="form.campaign_id"
                    :class="{ 'border-red-400': errors.campaign_id }"
                  >
                    <option value="">Select a campaign</option>
                    <option
                      v-for="campaign in openCampaigns"
                      :key="campaign.id"
                      :value="campaign.id"
                    >
                      {{ campaign.name }}
                    </option>
                  </select>
                  <p v-if="!openCampaigns.length" class="text-xs text-amber-700 mt-1">
                    No campaign is currently in its Opening phase. Submissions are temporarily closed.
                  </p>
                  <p v-if="errors.campaign_id" class="text-xs text-red-400 mt-1">
                    {{ errors.campaign_id }}
                  </p>
                </div>
                <AppInput
                  label="Project title"
                  placeholder="e.g. Cloud Infrastructure Upgrade"
                  :required="true"
                  :error="errors.title"
                  v-model="form.title"
                />
              </div>
            </div>

            <div v-if="currentStep === 1">
              <h2 class="text-lg font-medium mb-1">Project description</h2>
              <p class="text-sm text-base-content/50 mb-6">Describe your project in detail.</p>
              <div class="flex flex-col gap-4">
                <AppInput
                  label="Description"
                  placeholder="Describe the project, its scope, and expected outcomes..."
                  type="textarea"
                  :required="true"
                  :error="errors.description"
                  v-model="form.description"
                />
                <AppInput
                  label="Strategic objectives (one per line)"
                  placeholder="Reduce costs by 20%&#10;Improve reliability"
                  type="textarea"
                  v-model="form.objectives"
                />
              </div>
            </div>

            <div v-if="currentStep === 2">
              <h2 class="text-lg font-medium mb-1">Budget & attachments</h2>
              <p class="text-sm text-base-content/50 mb-6">
                Specify the budget and upload supporting documents.
              </p>
              <div class="flex flex-col gap-4">
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <AppInput
                    label="Estimated budget (€)"
                    placeholder="0"
                    type="number"
                    :required="true"
                    :error="errors.budget"
                    v-model="form.budget"
                  />
                  <AppInput
                    label="Timeline"
                    placeholder="e.g. Q2 2027"
                    v-model="form.timeline"
                  />
                </div>
                <div>
                  <label class="text-sm font-medium mb-2 block">Attachments</label>
                  <input
                    ref="fileInputRef"
                    type="file"
                    multiple
                    accept=".pdf,.docx,.xlsx"
                    class="hidden"
                    @change="handleFileSelect"
                  />
                  <div
                    class="border-2 border-dashed border-base-300 rounded-xl p-8 text-center text-sm text-base-content/40 cursor-pointer hover:border-base-400"
                    @click="fileInputRef?.click()"
                    @dragover.prevent
                    @drop.prevent="handleFileDrop"
                  >
                    <div class="text-2xl mb-2">↑</div>
                    <p>Drop files or click to upload</p>
                    <p class="text-xs mt-1">PDF, DOCX, XLSX — up to 10MB</p>
                  </div>
                  <p v-if="errors.files" class="text-xs text-red-400 mt-2">{{ errors.files }}</p>
                  <div v-if="selectedFiles.length" class="flex flex-col gap-2 mt-3">
                    <div
                      v-for="(file, idx) in selectedFiles"
                      :key="`${file.name}-${idx}`"
                      class="flex items-center justify-between bg-base-200 rounded-lg px-3 py-2 text-xs"
                    >
                      <span class="truncate">{{ file.name }} ({{ formatBytes(file.size) }})</span>
                      <button
                        type="button"
                        class="text-red-500 hover:underline ml-2"
                        @click="removeFile(idx)"
                      >
                        Remove
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div v-if="currentStep === 3">
              <h2 class="text-lg font-medium mb-1">Review & submit</h2>
              <p class="text-sm text-base-content/50 mb-6">
                Review your submission before sending.
              </p>
              <div class="flex flex-col gap-3">
                <div
                  v-for="(value, label) in reviewData"
                  :key="label"
                  class="flex border-b border-base-200 py-3 last:border-0"
                >
                  <span class="text-sm text-base-content/40 w-32">{{ label }}</span>
                  <span class="text-sm font-medium">{{ value || '—' }}</span>
                </div>
              </div>
              <p v-if="errors.submit" class="text-xs text-red-500 mt-4">{{ errors.submit }}</p>
            </div>

            <div class="flex justify-between mt-8">
              <button
                class="btn btn-ghost text-sm rounded-xl"
                @click="currentStep > 0 ? currentStep-- : $router.push('/dashboard')"
              >
                ← {{ currentStep === 0 ? 'Cancel' : 'Back' }}
              </button>
              <AppButton
                @click="currentStep < 3 ? nextStep() : submit()"
                :style="currentStep === 3 ? 'background: #00C68D; color: white; border: none' : ''"
              >
                {{
                  currentStep === 3
                    ? submitting
                      ? 'Submitting...'
                      : '✓ Submit request'
                    : 'Continue →'
                }}
              </AppButton>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppSidebar from '../../components/layout/AppSidebar.vue'
import AppTopbar from '../../components/layout/AppTopbar.vue'
import AppButton from '../../components/ui/AppButton.vue'
import AppInput from '../../components/ui/AppInput.vue'
import { useAuth } from '../../composables/useAuth'
import { useApi } from '../../composables/useApi'
import { formatCurrency } from '../../utils/formatters'

const MAX_FILE_SIZE = 10 * 1024 * 1024
const ALLOWED_EXTS = ['.pdf', '.docx', '.xlsx']

const route = useRoute()
const router = useRouter()
const { user, logout } = useAuth()
const { get, post } = useApi()

const activeUser = computed(() => user.value || { name: '', role: 'Employee', initials: 'EM' })

const currentStep = ref(0)
const submitting = ref(false)
const fileInputRef = ref(null)
const selectedFiles = ref([])
const campaigns = ref([])
const steps = ['Campaign', 'Description', 'Budget & Files', 'Review']

const links = [
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/new-request', label: '+ New Request' },
  { to: '/my-requests', label: 'My Requests' },
]

const form = reactive({
  campaign_id: '',
  title: '',
  description: '',
  objectives: '',
  budget: '',
  timeline: '',
})

const errors = reactive({
  campaign_id: '',
  title: '',
  description: '',
  budget: '',
  files: '',
  submit: '',
})

// N'autorise le dépôt que sur les campagnes Open effectivement en phase opening
const openCampaigns = computed(() =>
  campaigns.value.filter((c) => {
    if (c.status !== 'Open') return false
    const activePhase = (c.phases || []).find((p) => p.status === 'Active')
    return !activePhase || activePhase.type === 'opening'
  }),
)

const selectedCampaignName = computed(() => {
  const found = campaigns.value.find((c) => c.id === Number(form.campaign_id))
  return found ? found.name : ''
})

const reviewData = computed(() => ({
  Campaign: selectedCampaignName.value,
  Title: form.title,
  Description: form.description,
  Budget: form.budget ? formatCurrency(Number(form.budget)) : '',
  Timeline: form.timeline,
  Attachments: selectedFiles.value.length
    ? selectedFiles.value.map((f) => f.name).join(', ')
    : 'None',
}))

onMounted(async () => {
  try {
    campaigns.value = await get('/campaigns?status=Open')
    const queryCampId = Number(route.query?.campaignId)
    if (queryCampId && openCampaigns.value.some((c) => c.id === queryCampId)) {
      form.campaign_id = queryCampId
    }
  } catch (err) {
    errors.campaign_id = err?.message || 'Failed to load open campaigns'
  }
})

const addValidatedFiles = (fileList) => {
  errors.files = ''
  for (const file of Array.from(fileList || [])) {
    const lower = file.name.toLowerCase()
    if (!ALLOWED_EXTS.some((ext) => lower.endsWith(ext))) {
      errors.files = `Unsupported file type: ${file.name}`
      continue
    }
    if (file.size > MAX_FILE_SIZE) {
      errors.files = `File exceeds 10MB limit: ${file.name}`
      continue
    }
    selectedFiles.value.push(file)
  }
}

const handleFileSelect = (event) => {
  addValidatedFiles(event.target.files)
  event.target.value = ''
}

const handleFileDrop = (event) => {
  addValidatedFiles(event.dataTransfer?.files)
}

const removeFile = (index) => {
  selectedFiles.value.splice(index, 1)
}

const formatBytes = (bytes) => {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${Math.round(bytes / 1024)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

const nextStep = () => {
  Object.keys(errors).forEach((k) => {
    errors[k] = ''
  })

  if (currentStep.value === 0) {
    if (!form.campaign_id) {
      errors.campaign_id = 'Please select a campaign'
      return
    }
    if (!form.title) {
      errors.title = 'Project title is required'
      return
    }
  }
  if (currentStep.value === 1 && !form.description) {
    errors.description = 'Description is required'
    return
  }
  if (currentStep.value === 2 && (!form.budget || Number(form.budget) <= 0)) {
    errors.budget = 'Budget must be greater than 0'
    return
  }

  currentStep.value++
}

const submit = async () => {
  errors.submit = ''
  submitting.value = true
  try {
    const payload = {
      campaign_id: Number(form.campaign_id),
      title: form.title,
      description: form.description,
      objectives: form.objectives,
      budget: Number(form.budget),
      timeline: form.timeline || null,
    }
    const created = await post('/dossiers', payload)
    if (created?.id && selectedFiles.value.length > 0) {
      const formData = new FormData()
      for (const file of selectedFiles.value) {
        formData.append('files', file)
      }
      await post(`/dossiers/${created.id}/attachments`, formData)
    }
    router.push('/confirmation')
  } catch (err) {
    errors.submit = err?.message || 'Submission failed'
  } finally {
    submitting.value = false
  }
}
</script>
