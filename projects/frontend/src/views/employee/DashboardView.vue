<template>
	<div class="min-h-screen bg-base-200 flex">
		<AppSidebar :links="links" :user="activeUser" @logout="logout" />
		<main class="flex-1 min-w-0 flex flex-col bg-base-100">
			<AppTopbar
				title="Dashboard"
				:userName="activeUser.name"
				:searchable="true"
				v-model:search="searchQuery"
				searchPlaceholder="Search campaigns..."
			/>
			<div class="flex-1 p-4 sm:p-8">
				<h1 class="text-2xl font-medium mb-1">Welcome back, {{ activeUser.name.split(' ')[0] }}</h1>
				<p class="text-sm text-base-content/50 mb-6">Here are the currently active campaigns.</p>

				<AppButton @click="$router.push('/new-request')" class="mb-8">
					+ Submit a project request
				</AppButton>

				<div
					v-if="infoMessage"
					class="rounded-xl p-4 mb-5 border text-sm flex items-center justify-between gap-3"
					style="background: #fef3c7; border-color: #fcd34d; color: #92400e"
					role="status"
				>
					<span>{{ infoMessage }}</span>
					<button
						type="button"
						class="text-xs font-medium underline cursor-pointer shrink-0"
						@click="infoMessage = ''"
					>
						Dismiss
					</button>
				</div>

				<p class="text-xs font-medium text-base-content/40 mb-3">CAMPAIGNS</p>
				<p v-if="errorMessage" class="alert alert-error text-sm mb-4">{{ errorMessage }}</p>
				<div v-if="loading" class="text-sm text-base-content/50">Loading campaigns...</div>
				<div v-else-if="!filteredCampaigns.length" class="text-sm text-base-content/50">
					No campaigns match your search.
				</div>
				<div v-else class="flex flex-col gap-3">
					<button
						v-for="campaign in filteredCampaigns"
						:key="campaign.id"
						type="button"
						class="bg-base-100 rounded-xl p-4 flex flex-wrap items-center gap-4 border border-base-200 hover:border-base-300 cursor-pointer text-left w-full transition-colors"
						@click="handleSelectCampaign(campaign)"
					>
						<div
							class="w-10 h-10 rounded-lg flex items-center justify-center text-lg shrink-0"
							style="background: #eef2ff"
						>
							💼
						</div>
						<div class="flex-1 min-w-0">
							<p class="text-sm font-medium">{{ campaign.name }}</p>
							<p class="text-xs text-base-content/50 mt-0.5">
								📅 Closes {{ formatDate(campaign.closes_at) }} ·
								{{ campaign.submissions_count }} submissions · Remaining
								<strong>{{ formatCurrency(campaign.remaining_budget) }}</strong>
							</p>
						</div>
						<div class="flex items-center gap-2 shrink-0">
							<AppBadge v-if="activePhaseOf(campaign)" variant="info">
								Phase: {{ activePhaseOf(campaign) }}
							</AppBadge>
							<AppBadge :variant="campaign.status.toLowerCase()">{{ campaign.status }}</AppBadge>
						</div>
					</button>
				</div>
			</div>
		</main>
	</div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import AppSidebar from '../../components/layout/AppSidebar.vue'
import AppTopbar from '../../components/layout/AppTopbar.vue'
import AppButton from '../../components/ui/AppButton.vue'
import AppBadge from '../../components/ui/AppBadge.vue'
import { useAuth } from '../../composables/useAuth'
import { useApi } from '../../composables/useApi'
import { formatCurrency, formatDate } from '../../utils/formatters'

const router = useRouter()
const { user, logout } = useAuth()
const { get, loading } = useApi()
const errorMessage = ref('')
const infoMessage = ref('')
const searchQuery = ref('')

const activeUser = computed(() => user.value || { name: '', role: 'Employee', initials: 'EM' })

const links = [
	{ to: '/dashboard', label: 'Dashboard' },
	{ to: '/new-request', label: '+ New Request' },
	{ to: '/my-requests', label: 'My Requests' },
]

const campaigns = ref([])

const activePhaseOf = (campaign) => {
	const active = (campaign.phases || []).find((p) => p.status === 'Active')
	return active ? active.type : null
}

const isSubmittable = (campaign) => {
	if (campaign.status !== 'Open') return false
	const phase = activePhaseOf(campaign)
	return !phase || phase === 'opening'
}

const filteredCampaigns = computed(() => {
	const term = searchQuery.value.trim().toLowerCase()
	if (!term) return campaigns.value
	return campaigns.value.filter(
		(c) =>
			c.name.toLowerCase().includes(term) || c.status.toLowerCase().includes(term),
	)
})

const handleSelectCampaign = (campaign) => {
	infoMessage.value = ''
	if (isSubmittable(campaign)) {
		router.push({ path: '/new-request', query: { campaignId: String(campaign.id) } })
		return
	}
	const phase = activePhaseOf(campaign)
	if (phase === 'review' || campaign.status === 'Closed') {
		infoMessage.value = `"${campaign.name}" is currently in Review phase. New submissions are closed while the commission evaluates dossiers.`
	} else {
		infoMessage.value = `"${campaign.name}" is archived (${campaign.status}). New submissions are no longer accepted.`
	}
}

onMounted(async () => {
	errorMessage.value = ''
	try {
		campaigns.value = await get('/campaigns')
	} catch (err) {
		errorMessage.value = err?.message || 'Failed to load campaigns'
	}
})
</script>
