<template>
	<div class="min-h-screen bg-base-200 flex">
		<AppSidebar :links="links" :user="activeUser" :dark="isAdmin" @logout="logout" />
		<main class="flex-1 min-w-0 flex flex-col">
			<AppTopbar :title="topbarTitle" :userName="activeUser.name" :dark="isAdmin" />
			<div v-if="loading && !dossier" class="flex-1 p-4 sm:p-8 text-sm text-base-content/50">
				Loading dossier...
			</div>
			<div v-else-if="!dossier" class="flex-1 p-4 sm:p-8 text-sm text-base-content/50">
				{{ actionError || 'Dossier not found.' }}
			</div>
			<div v-else class="flex-1 p-4 sm:p-8 flex flex-col lg:flex-row gap-6">
				<div class="flex-1 min-w-0 flex flex-col gap-4">
					<button
						type="button"
						class="text-sm text-base-content/50 flex items-center gap-2 hover:text-base-content w-fit cursor-pointer"
						@click="$router.push(backRoute)"
					>
						← Back to dossiers
					</button>

					<div class="bg-base-100 rounded-xl p-6 border border-base-200">
						<div class="flex flex-wrap justify-between items-start gap-2 mb-2">
							<div>
								<h1 class="text-xl font-medium">{{ dossier.title }}</h1>
								<p class="text-sm text-base-content/50 mt-0.5">{{ dossier.campaign?.name }}</p>
							</div>
							<div class="flex flex-wrap items-center gap-2">
								<AppBadge v-if="campaignStatus" :variant="campaignStatus.toLowerCase()">
									{{ campaignStatus }}
								</AppBadge>
								<AppBadge v-if="activePhaseLabel" :variant="activePhaseBadgeVariant">
									Phase: {{ activePhaseLabel }}
								</AppBadge>
								<AppBadge :variant="dossier.status.toLowerCase()">{{ dossier.status }}</AppBadge>
							</div>
						</div>
					</div>

					<div class="bg-base-100 rounded-xl p-6 border border-base-200">
						<p class="text-xs text-base-content/40 font-medium mb-3">SUBMITTED BY</p>
						<div class="flex items-center gap-3">
							<div
								class="w-10 h-10 rounded-full flex items-center justify-center text-sm font-medium text-white shrink-0"
								style="background: #6495ed"
							>
								{{ dossier.author?.initials }}
							</div>
							<div>
								<p class="font-medium text-sm">{{ dossier.author?.name }}</p>
								<p class="text-xs text-base-content/50">
									{{ dossier.author?.department }} · Submitted {{ formatDate(dossier.submitted_at) }}
								</p>
							</div>
						</div>
					</div>

					<div class="bg-base-100 rounded-xl p-6 border border-base-200">
						<p class="text-xs text-base-content/40 font-medium mb-3">PROJECT DESCRIPTION</p>
						<p class="text-sm text-base-content/80 leading-relaxed mb-4">
							{{ dossier.description }}
						</p>
						<p class="text-xs text-base-content/40 font-medium mb-3">STRATEGIC OBJECTIVES</p>
						<ul class="flex flex-col gap-2">
							<li
								v-for="obj in dossier.objectives"
								:key="obj"
								class="flex items-center gap-2 text-sm"
							>
								<span style="color: #00C68D">✓</span> {{ obj }}
							</li>
						</ul>
					</div>

					<div class="bg-base-100 rounded-xl p-6 border border-base-200">
						<p class="text-xs text-base-content/40 font-medium mb-3">ATTACHMENTS</p>
						<div v-if="!dossier.attachments?.length" class="text-sm text-base-content/40">
							No attachments
						</div>
						<div v-else class="flex flex-col gap-2">
							<div
								v-for="file in dossier.attachments"
								:key="file.id"
								class="flex justify-between items-center text-sm p-2 rounded-lg bg-base-200 gap-2"
							>
								<span class="text-base-content/70 truncate">📄 {{ file.filename }}</span>
								<button
									type="button"
									class="text-sm font-medium cursor-pointer shrink-0"
									style="color: #6495ed"
									@click="handleDownload(file)"
								>
									Download
								</button>
							</div>
						</div>
					</div>

					<div class="bg-base-100 rounded-xl p-6 border border-base-200">
						<p class="text-xs text-base-content/40 font-medium mb-3">
							COMMISSION COMMENTS & DECISIONS ({{ comments.length }})
						</p>
						<div v-if="!comments.length" class="text-sm text-base-content/40">
							No comments yet.
						</div>
						<div v-else class="flex flex-col gap-3">
							<div
								v-for="entry in comments"
								:key="entry.id"
								class="p-3 rounded-lg bg-base-200 border border-base-300 text-sm"
							>
								<div class="flex items-center justify-between gap-2 mb-1">
									<span class="font-medium">{{ entry.reviewer_name }}</span>
									<div class="flex items-center gap-2">
										<AppBadge v-if="entry.decision" :variant="entry.decision.toLowerCase()">
											{{ entry.decision }}
										</AppBadge>
										<span class="text-xs text-base-content/50">
											{{ formatDate(entry.created_at) }}
										</span>
									</div>
								</div>
								<p v-if="entry.comment" class="text-base-content/80">{{ entry.comment }}</p>
							</div>
						</div>
					</div>
				</div>

				<div class="w-full lg:w-72 shrink-0 flex flex-col gap-4">
					<div class="bg-base-100 rounded-xl p-6 border border-base-200">
						<p class="text-xs text-base-content/40 font-medium mb-3">BUDGET SUMMARY</p>
						<div class="flex flex-col gap-2 text-sm mb-4">
							<div class="flex justify-between">
								<span class="text-base-content/60">Requested</span>
								<strong>{{ formatCurrency(dossier.budget) }}</strong>
							</div>
							<div class="flex justify-between">
								<span class="text-base-content/60">Campaign total</span>
								<strong>{{ formatCurrency(dossier.campaign?.total_budget) }}</strong>
							</div>
							<div class="flex justify-between">
								<span class="text-base-content/60">Remaining</span>
								<strong
									:style="{
										color: (dossier.campaign?.remaining_budget ?? 0) < 0 ? '#ef4444' : '#00C68D',
									}"
								>
									{{ formatCurrency(dossier.campaign?.remaining_budget) }}
								</strong>
							</div>
						</div>
						<div class="w-full h-1.5 bg-base-200 rounded-full">
							<div
								class="h-1.5 rounded-full"
								style="background: #00C68D"
								:style="{ width: `${budgetPercent}%` }"
							></div>
						</div>
						<p class="text-xs text-base-content/40 mt-1">{{ budgetPercent }}% of campaign budget</p>
					</div>

					<template v-if="isCommission">
						<div
							v-if="!canReview"
							class="rounded-xl p-4 border text-xs leading-relaxed"
							style="background: #fef3c7; border-color: #fcd34d; color: #92400e"
							role="status"
						>
							<p class="font-semibold mb-1">Review actions unavailable</p>
							<p>{{ phaseGuardMessage }}</p>
						</div>

						<div class="bg-base-100 rounded-xl p-6 border border-base-200 flex flex-col gap-3">
							<p class="text-xs text-base-content/40 font-medium">COMMISSION COMMENT</p>
							<textarea
								class="textarea w-full bg-base-200 border border-base-300 text-sm"
								rows="4"
								placeholder="Add a comment or justification for your decision..."
								:disabled="!canReview"
								v-model="comment"
							></textarea>
							<button
								type="button"
								class="btn btn-outline btn-sm w-full rounded-xl font-medium"
								:disabled="!canReview || !comment.trim() || postingComment"
								@click="postComment"
							>
								{{ postingComment ? 'Posting...' : 'Post comment' }}
							</button>
						</div>

						<p v-if="actionError" class="text-xs text-red-500">{{ actionError }}</p>

						<template v-if="dossier.status === 'Pending'">
							<button
								type="button"
								class="btn w-full rounded-xl text-white font-medium disabled:opacity-50"
								style="background: #00C68D; border: none"
								:disabled="!canReview"
								@click="decide('Approved')"
							>
								✓ Approve dossier
							</button>

							<button
								type="button"
								class="btn w-full rounded-xl font-medium disabled:opacity-50"
								style="color: #ef4444; background: white; border: 1px solid #fca5a5"
								:disabled="!canReview"
								@click="decide('Rejected')"
							>
								✗ Reject dossier
							</button>
						</template>
					</template>
				</div>
			</div>
		</main>
	</div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppSidebar from '../../components/layout/AppSidebar.vue'
import AppTopbar from '../../components/layout/AppTopbar.vue'
import AppBadge from '../../components/ui/AppBadge.vue'
import { useAuth } from '../../composables/useAuth'
import { useApi } from '../../composables/useApi'
import { formatCurrency, formatDate } from '../../utils/formatters'

const PHASE_LABELS = {
	opening: 'Opening',
	review: 'Review',
	closure: 'Closure',
}

const route = useRoute()
const router = useRouter()
const { user, isAdmin, isCommission, logout } = useAuth()
const { get, post, downloadBlob, loading } = useApi()
const comment = ref('')
const dossier = ref(null)
const comments = ref([])
const postingComment = ref(false)
const actionError = ref('')

const activeUser = computed(
	() => user.value || { name: '', role: 'Commission Member', initials: 'CM' },
)

const topbarTitle = computed(() => (isAdmin.value ? 'Dossier Detail' : 'Review Queue'))
const backRoute = computed(() => (isAdmin.value ? '/admin/dossiers' : '/commission/dossiers'))

const links = computed(() =>
	isAdmin.value
		? [
				{ to: '/admin', label: 'Dashboard' },
				{ to: '/admin/dossiers', label: 'All Dossiers' },
				{ to: '/admin/phases', label: 'Phase Management' },
				{ to: '/admin/users', label: 'Users' },
			]
		: [
				{ to: '/commission', label: 'Review Queue' },
				{ to: '/commission/dossiers', label: 'All Dossiers' },
			],
)

const activePhase = computed(
	() => dossier.value?.campaign_active_phase ?? dossier.value?.campaign?.active_phase ?? null,
)
const campaignStatus = computed(
	() => dossier.value?.campaign_status ?? dossier.value?.campaign?.status ?? null,
)
const activePhaseLabel = computed(() =>
	activePhase.value ? PHASE_LABELS[activePhase.value] || activePhase.value : '',
)
const activePhaseBadgeVariant = computed(() => {
	if (activePhase.value === 'opening') return 'open'
	if (activePhase.value === 'review') return 'pending'
	if (activePhase.value === 'closure') return 'done'
	return 'info'
})

// Les décisions et commentaires commission ne sont autorisés qu'en phase review (hors campagne Done)
const canReview = computed(
	() => activePhase.value === 'review' && campaignStatus.value !== 'Done',
)

const phaseGuardMessage = computed(() => {
	if (campaignStatus.value === 'Done' || activePhase.value === 'closure') {
		return 'This campaign is in Closure phase (archived and read-only). Decisions and comments are closed.'
	}
	if (activePhase.value === 'opening') {
		return 'This campaign is currently in Opening phase. Decisions and comments will be enabled once the Review phase becomes active.'
	}
	return 'Decisions and comments are only allowed during an active Review phase.'
})

const budgetPercent = computed(() => {
	const total = dossier.value?.campaign?.total_budget || 0
	if (!total || !dossier.value) return 0
	return Math.min(100, Number(((dossier.value.budget / total) * 100).toFixed(1)))
})

onMounted(async () => {
	const id = Number(route.params.id)
	actionError.value = ''
	try {
		const [detail, commentsList] = await Promise.all([
			get(`/dossiers/${id}`),
			get(`/dossiers/${id}/comments`),
		])
		dossier.value = detail
		comments.value = commentsList || []
	} catch (err) {
		actionError.value = err?.message || 'Failed to load dossier'
	}
})

const handleDownload = async (file) => {
	actionError.value = ''
	try {
		await downloadBlob(file.download_url, file.filename)
	} catch (err) {
		actionError.value = err?.message || 'Failed to download attachment'
	}
}

const postComment = async () => {
	if (!canReview.value || !dossier.value || !comment.value.trim()) return
	actionError.value = ''
	postingComment.value = true
	try {
		const created = await post(`/dossiers/${dossier.value.id}/comments`, {
			comment: comment.value.trim(),
		})
		comments.value.push(created)
		comment.value = ''
	} catch (err) {
		actionError.value = err?.message || 'Unable to post comment'
	} finally {
		postingComment.value = false
	}
}

const decide = async (decision) => {
	if (!canReview.value || !dossier.value) return
	actionError.value = ''
	try {
		await post(`/dossiers/${dossier.value.id}/decision`, {
			decision,
			comment: comment.value,
		})
		router.push({ path: '/commission/approved', query: { decision: decision.toLowerCase() } })
	} catch (err) {
		actionError.value = err?.message || 'Unable to submit decision'
	}
}
</script>
