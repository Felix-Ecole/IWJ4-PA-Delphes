<template>
	<div class="min-h-screen bg-base-200 flex">
		<AppSidebar :links="links" :user="activeUser" :dark="true" @logout="logout" />
		<main class="flex-1 min-w-0 flex flex-col">
			<AppTopbar title="Phase Management" :userName="activeUser.name" :dark="true" />
			<div class="flex-1 p-4 sm:p-8">
				<div class="flex flex-wrap justify-between items-start gap-3 mb-8">
					<div>
						<h1 class="text-2xl font-medium">Phase Management</h1>
						<p class="text-sm text-base-content/50 mt-1">
							Configure campaign phases, submission windows, and create new campaigns.
						</p>
					</div>
					<AppButton @click="openCreateModal">+ New campaign</AppButton>
				</div>

				<div class="flex flex-wrap items-end gap-4 mb-6">
					<div>
						<label class="text-sm font-medium mb-2 block" for="phase-campaign-select">
							Campaign
						</label>
						<select
							id="phase-campaign-select"
							class="select w-72 bg-base-100 border border-base-300 text-sm"
							v-model="selectedCampaignId"
						>
							<option v-for="c in campaigns" :key="c.id" :value="c.id">{{ c.name }}</option>
						</select>
					</div>

					<div
						v-if="selectedCampaign"
						class="flex flex-wrap items-center gap-3 bg-base-100 border border-base-200 rounded-xl px-4 py-2.5 text-xs"
					>
						<AppBadge :variant="selectedCampaign.status.toLowerCase()">
							{{ selectedCampaign.status }}
						</AppBadge>
						<span class="text-base-content/60">
							Budget:
							<strong class="text-base-content">
								{{ formatCurrency(selectedCampaign.total_budget) }}
							</strong>
						</span>
						<span class="text-base-content/60">
							Remaining:
							<strong
								:style="{
									color: selectedCampaign.remaining_budget < 0 ? '#ef4444' : '#00C68D',
								}"
							>
								{{ formatCurrency(selectedCampaign.remaining_budget) }}
							</strong>
						</span>
					</div>
				</div>

				<div
					v-if="multipleActivePhases"
					class="alert alert-warning text-sm mb-4"
					role="alert"
				>
					Only one phase can be Active at a time. Adjust phase statuses before saving.
				</div>

				<div class="flex flex-col gap-4">
					<div
						v-for="phase in phases"
						:key="phase.type"
						class="bg-base-100 rounded-xl p-5 sm:p-6 border-2"
						:style="`border-color: ${phaseStyle(phase.type).color}`"
					>
						<div class="flex flex-wrap items-center justify-between gap-3 mb-2">
							<div class="flex items-center gap-3">
								<div
									class="w-8 h-8 rounded-full flex items-center justify-center shrink-0"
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
						</div>
						<p class="text-sm text-base-content/50 mb-4">{{ phaseStyle(phase.type).description }}</p>
						<div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
							<div>
								<label class="text-xs text-base-content/50 mb-1 block">Status</label>
								<select
									:aria-label="`${phase.name} status`"
									class="select w-full bg-base-200 border border-base-300 text-sm"
									v-model="phase.status"
								>
									<option v-for="st in PHASE_STATUSES" :key="st" :value="st">{{ st }}</option>
								</select>
							</div>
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

				<div class="flex flex-wrap justify-between items-center gap-3 mt-6">
					<span v-if="errorMessage" class="text-sm text-red-500">{{ errorMessage }}</span>
					<span v-else-if="saveMessage" class="text-sm text-emerald-600">{{ saveMessage }}</span>
					<span v-else></span>
					<AppButton :disabled="multipleActivePhases || saving" @click="save">
						{{ saving ? 'Saving...' : 'Save phase settings' }}
					</AppButton>
				</div>
			</div>
		</main>

		<!-- Modale création de campagne -->
		<div
			v-if="showCreateModal"
			class="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4"
		>
			<div class="bg-base-100 rounded-2xl border border-base-200 w-full max-w-md p-6 shadow-xl">
				<div class="flex items-center justify-between mb-4">
					<h2 class="text-lg font-medium">Create campaign</h2>
					<button
						type="button"
						class="text-base-content/40 hover:text-base-content text-sm cursor-pointer"
						@click="closeCreateModal"
					>
						✕
					</button>
				</div>

				<form class="flex flex-col gap-4" @submit.prevent="createCampaign">
					<AppInput
						v-model="newCampaign.name"
						label="Campaign name"
						placeholder="e.g. Digital Innovation Q2 2027"
						:required="true"
					/>
					<AppInput
						v-model="newCampaign.closes_at"
						label="Closing date"
						type="date"
						:required="true"
					/>
					<AppInput
						v-model="newCampaign.total_budget"
						label="Total budget (€)"
						type="number"
						placeholder="250000"
						:required="true"
					/>

					<p v-if="createError" class="text-xs text-red-500">{{ createError }}</p>

					<div class="flex justify-end gap-2 mt-2">
						<AppButton type="button" variant="ghost" @click="closeCreateModal">Cancel</AppButton>
						<AppButton type="submit" :disabled="creating">
							{{ creating ? 'Creating...' : 'Create campaign' }}
						</AppButton>
					</div>
				</form>
			</div>
		</div>
	</div>
</template>

<script setup>
import { ref, reactive, computed, watch, onMounted } from 'vue'
import AppSidebar from '../../components/layout/AppSidebar.vue'
import AppTopbar from '../../components/layout/AppTopbar.vue'
import AppButton from '../../components/ui/AppButton.vue'
import AppBadge from '../../components/ui/AppBadge.vue'
import AppInput from '../../components/ui/AppInput.vue'
import { useAuth } from '../../composables/useAuth'
import { useApi } from '../../composables/useApi'
import { formatCurrency } from '../../utils/formatters'

const PHASE_STATUSES = ['Upcoming', 'Active', 'Completed']

const { user, logout } = useAuth()
const { get, post, put } = useApi()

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
			'Submission window is active. Employees can submit and edit project requests through the portal.',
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
			'Final decisions are communicated to employees. The campaign is archived and read-only.',
	},
}

const phaseStyle = (type) => PHASE_META[type] || PHASE_META.opening

const campaigns = ref([])
const selectedCampaignId = ref(null)
const phases = ref([])
const saveMessage = ref('')
const errorMessage = ref('')
const saving = ref(false)

const showCreateModal = ref(false)
const creating = ref(false)
const createError = ref('')
const newCampaign = reactive({
	name: '',
	closes_at: '',
	total_budget: '250000',
})

const selectedCampaign = computed(
	() => campaigns.value.find((c) => c.id === Number(selectedCampaignId.value)) || null,
)

const multipleActivePhases = computed(
	() => phases.value.filter((p) => p.status === 'Active').length > 1,
)

const loadCampaigns = async (selectId = null) => {
	campaigns.value = await get('/campaigns')
	if (selectId) {
		selectedCampaignId.value = selectId
	} else if (campaigns.value.length && !selectedCampaignId.value) {
		selectedCampaignId.value = campaigns.value[0].id
	}
}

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
		await loadCampaigns()
	} catch (err) {
		errorMessage.value = err?.message || 'Failed to load campaigns'
	}
})

const save = async () => {
	if (!selectedCampaignId.value) return
	if (multipleActivePhases.value) {
		errorMessage.value = 'Only one campaign phase can be Active at a time.'
		return
	}
	saveMessage.value = ''
	errorMessage.value = ''
	saving.value = true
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
		await loadCampaigns(selectedCampaignId.value)
		saveMessage.value = 'Phase settings saved.'
	} catch (err) {
		errorMessage.value = err?.message || 'Failed to save phase settings'
	} finally {
		saving.value = false
	}
}

const openCreateModal = () => {
	createError.value = ''
	newCampaign.name = ''
	newCampaign.closes_at = ''
	newCampaign.total_budget = '250000'
	showCreateModal.value = true
}

const closeCreateModal = () => {
	showCreateModal.value = false
	createError.value = ''
}

const createCampaign = async () => {
	createError.value = ''
	const parsedBudget = Number(newCampaign.total_budget)
	if (!newCampaign.name.trim()) {
		createError.value = 'Campaign name is required.'
		return
	}
	if (!newCampaign.closes_at) {
		createError.value = 'Closing date is required.'
		return
	}
	if (!Number.isFinite(parsedBudget) || parsedBudget <= 0) {
		createError.value = 'Total budget must be greater than 0.'
		return
	}

	creating.value = true
	try {
		const created = await post('/campaigns', {
			name: newCampaign.name.trim(),
			closes_at: newCampaign.closes_at,
			total_budget: Math.round(parsedBudget),
		})
		await loadCampaigns(created.id)
		saveMessage.value = `Campaign "${created.name}" created.`
		closeCreateModal()
	} catch (err) {
		createError.value = err?.message || 'Failed to create campaign'
	} finally {
		creating.value = false
	}
}
</script>
