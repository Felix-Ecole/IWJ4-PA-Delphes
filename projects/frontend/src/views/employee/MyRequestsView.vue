<template>
	<div class="min-h-screen bg-base-200 flex">
		<AppSidebar :links="links" :user="activeUser" @logout="logout" />
		<main class="flex-1 min-w-0 flex flex-col">
			<AppTopbar
				title="My Requests"
				:userName="activeUser.name"
				:searchable="true"
				v-model:search="searchQuery"
				searchPlaceholder="Search requests..."
			/>
			<div class="flex-1 p-4 sm:p-8">
				<div class="flex flex-wrap justify-between items-start gap-3 mb-6">
					<div>
						<h1 class="text-2xl font-medium">
							{{ isManager && !scopeMine ? 'My & Team Requests' : 'My Requests' }}
						</h1>
						<p class="text-sm text-base-content/50 mt-1">
							{{ filteredRequests.length }} total submissions
						</p>
					</div>
					<AppButton @click="$router.push('/new-request')">+ New request</AppButton>
				</div>

				<div v-if="isManager" class="flex flex-wrap gap-2 mb-5">
					<button
						type="button"
						class="btn btn-sm rounded-xl"
						:class="scopeMine ? 'btn-primary text-white' : 'btn-ghost border border-base-300'"
						@click="switchScope(true)"
					>
						My requests
					</button>
					<button
						type="button"
						class="btn btn-sm rounded-xl"
						:class="!scopeMine ? 'btn-primary text-white' : 'btn-ghost border border-base-300'"
						@click="switchScope(false)"
					>
						Team & my requests
					</button>
				</div>

				<p v-if="errorMessage" class="alert alert-error text-sm mb-4">{{ errorMessage }}</p>
				<p v-if="successMessage" class="alert alert-success text-sm mb-4">{{ successMessage }}</p>

				<div v-if="loading && !requests.length" class="text-sm text-base-content/50">
					Loading requests...
				</div>
				<div v-else-if="!filteredRequests.length" class="text-sm text-base-content/50">
					No requests found.
				</div>
				<div v-else class="flex flex-col gap-3">
					<button
						v-for="request in filteredRequests"
						:key="request.id"
						type="button"
						class="bg-base-100 rounded-xl p-4 flex flex-wrap justify-between items-center gap-3 border border-base-200 hover:border-base-300 cursor-pointer text-left w-full transition-colors"
						@click="openDetail(request)"
					>
						<div class="min-w-0">
							<p class="font-medium text-sm">{{ request.title }}</p>
							<p class="text-xs text-base-content/50 mt-1">
								{{ request.campaign_name }}
								<template v-if="request.author?.name">
									· <span class="font-medium text-base-content/70">{{ request.author.name }}</span>
									<span v-if="request.author?.department"> ({{ request.author.department }})</span>
								</template>
								· {{ formatDate(request.submitted_at) }} ·
								<strong>{{ formatCurrency(request.budget) }}</strong>
							</p>
						</div>
						<div class="flex items-center gap-2 shrink-0">
							<AppBadge v-if="request.campaign_active_phase" variant="info">
								Phase: {{ request.campaign_active_phase }}
							</AppBadge>
							<AppBadge :variant="request.status.toLowerCase()">{{ request.status }}</AppBadge>
							<span class="text-xs font-medium" style="color: #6495ed">View →</span>
						</div>
					</button>
				</div>
			</div>
		</main>

		<!-- Modale détail / édition / suppression de demande -->
		<div
			v-if="selectedDossier || detailLoading"
			class="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4"
		>
			<div
				class="bg-base-100 rounded-2xl border border-base-200 w-full max-w-2xl max-h-[90vh] overflow-y-auto p-6 shadow-xl"
			>
				<div class="flex items-start justify-between gap-3 mb-4">
					<div>
						<h2 class="text-lg font-medium">
							{{ editing ? 'Edit request' : selectedDossier?.title || 'Request details' }}
						</h2>
						<p v-if="selectedDossier" class="text-xs text-base-content/50 mt-0.5">
							{{ selectedDossier.campaign?.name }} · Submitted
							{{ formatDate(selectedDossier.submitted_at) }}
						</p>
					</div>
					<button
						type="button"
						class="text-base-content/40 hover:text-base-content text-sm cursor-pointer"
						@click="closeDetail"
					>
						✕
					</button>
				</div>

				<div v-if="detailLoading" class="py-8 text-center text-sm text-base-content/50">
					Loading dossier details...
				</div>

				<template v-else-if="selectedDossier">
					<div class="flex flex-wrap items-center gap-2 mb-4">
						<AppBadge :variant="selectedDossier.status.toLowerCase()">
							{{ selectedDossier.status }}
						</AppBadge>
						<AppBadge v-if="selectedActivePhase" variant="info">
							Phase: {{ selectedActivePhase }}
						</AppBadge>
						<span v-if="selectedDossier.author?.name" class="text-xs text-base-content/60">
							Author: <strong>{{ selectedDossier.author.name }}</strong>
						</span>
					</div>

					<p v-if="modalError" class="alert alert-error text-xs mb-4">{{ modalError }}</p>

					<!-- Formulaire d'édition (uniquement auteur + Pending + phase opening) -->
					<form v-if="editing" class="flex flex-col gap-4" @submit.prevent="saveEdit">
						<AppInput v-model="editForm.title" label="Project title" :required="true" />
						<AppInput
							v-model="editForm.description"
							label="Description"
							type="textarea"
							:required="true"
						/>
						<AppInput
							v-model="editForm.objectives"
							label="Strategic objectives (one per line)"
							type="textarea"
						/>
						<div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
							<AppInput
								v-model="editForm.budget"
								label="Estimated budget (€)"
								type="number"
								:required="true"
							/>
							<AppInput v-model="editForm.timeline" label="Timeline" placeholder="e.g. Q2 2027" />
						</div>
						<div class="flex justify-end gap-2 mt-2">
							<AppButton type="button" variant="ghost" @click="editing = false">Cancel</AppButton>
							<AppButton type="submit" :disabled="savingEdit">
								{{ savingEdit ? 'Saving...' : 'Save changes' }}
							</AppButton>
						</div>
					</form>

					<!-- Consultation détail + commentaires de la commission -->
					<div v-else class="flex flex-col gap-4">
						<div class="bg-base-200 rounded-xl p-4 text-sm">
							<p class="text-xs font-medium text-base-content/40 mb-1">DESCRIPTION</p>
							<p class="text-base-content/80 leading-relaxed">{{ selectedDossier.description }}</p>
							<div v-if="selectedDossier.objectives?.length" class="mt-3">
								<p class="text-xs font-medium text-base-content/40 mb-1">OBJECTIVES</p>
								<ul class="flex flex-col gap-1">
									<li v-for="obj in selectedDossier.objectives" :key="obj" class="text-xs">
										✓ {{ obj }}
									</li>
								</ul>
							</div>
							<div class="flex flex-wrap gap-4 mt-3 text-xs text-base-content/60">
								<span>Budget: <strong>{{ formatCurrency(selectedDossier.budget) }}</strong></span>
								<span v-if="selectedDossier.timeline">
									Timeline: <strong>{{ selectedDossier.timeline }}</strong>
								</span>
							</div>
						</div>

						<div v-if="selectedDossier.attachments?.length" class="bg-base-200 rounded-xl p-4">
							<p class="text-xs font-medium text-base-content/40 mb-2">ATTACHMENTS</p>
							<div class="flex flex-col gap-2">
								<div
									v-for="file in selectedDossier.attachments"
									:key="file.id"
									class="flex items-center justify-between text-xs bg-base-100 px-3 py-2 rounded-lg"
								>
									<span class="truncate">📄 {{ file.filename }}</span>
									<button
										type="button"
										class="font-medium cursor-pointer"
										style="color: #6495ed"
										@click="downloadAttachment(file)"
									>
										Download
									</button>
								</div>
							</div>
						</div>

						<div class="bg-base-200 rounded-xl p-4">
							<p class="text-xs font-medium text-base-content/40 mb-2">
								COMMISSION DECISIONS & COMMENTS ({{ selectedDossier.decisions?.length || 0 }})
							</p>
							<div
								v-if="!selectedDossier.decisions?.length"
								class="text-xs text-base-content/50"
							>
								No commission comment recorded yet.
							</div>
							<div v-else class="flex flex-col gap-2">
								<div
									v-for="dec in selectedDossier.decisions"
									:key="dec.id"
									class="bg-base-100 rounded-lg p-3 border border-base-300 text-xs"
								>
									<div class="flex items-center justify-between gap-2 mb-1">
										<span class="font-medium">{{ dec.reviewer_name }}</span>
										<div class="flex items-center gap-2">
											<AppBadge v-if="dec.decision" :variant="dec.decision.toLowerCase()">
												{{ dec.decision }}
											</AppBadge>
											<span class="text-base-content/50">{{ formatDate(dec.created_at) }}</span>
										</div>
									</div>
									<p v-if="dec.comment" class="text-base-content/80">{{ dec.comment }}</p>
								</div>
							</div>
						</div>

						<div
							v-if="!canEditOrDelete"
							class="rounded-xl p-3 border text-xs"
							style="background: #fef3c7; border-color: #fcd34d; color: #92400e"
						>
							{{ editGuardReason }}
						</div>

						<div class="flex flex-wrap justify-between items-center gap-2 pt-2 border-t border-base-200">
							<div class="flex gap-2">
								<AppButton
									v-if="canEditOrDelete"
									variant="outline"
									@click="startEdit"
								>
									Edit request
								</AppButton>
								<button
									v-if="canEditOrDelete"
									type="button"
									class="btn btn-sm rounded-xl text-white"
									style="background: #ef4444; border: none"
									:disabled="deleting"
									@click="deleteDossier"
								>
									{{ deleting ? 'Deleting...' : 'Delete request' }}
								</button>
							</div>
							<AppButton variant="ghost" @click="closeDetail">Close</AppButton>
						</div>
					</div>
				</template>
			</div>
		</div>
	</div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import AppSidebar from '../../components/layout/AppSidebar.vue'
import AppTopbar from '../../components/layout/AppTopbar.vue'
import AppButton from '../../components/ui/AppButton.vue'
import AppBadge from '../../components/ui/AppBadge.vue'
import AppInput from '../../components/ui/AppInput.vue'
import { useAuth } from '../../composables/useAuth'
import { useApi } from '../../composables/useApi'
import { formatCurrency, formatDate } from '../../utils/formatters'

const { user, isManager, logout } = useAuth()
const { get, patch, del, downloadBlob, loading } = useApi()
const errorMessage = ref('')
const successMessage = ref('')
const searchQuery = ref('')
const scopeMine = ref(!isManager.value)

const activeUser = computed(() => user.value || { name: '', role: 'Employee', initials: 'EM' })

const links = [
	{ to: '/dashboard', label: 'Dashboard' },
	{ to: '/new-request', label: '+ New Request' },
	{ to: '/my-requests', label: 'My Requests' },
]

const requests = ref([])
const selectedDossier = ref(null)
const detailLoading = ref(false)
const modalError = ref('')
const editing = ref(false)
const savingEdit = ref(false)
const deleting = ref(false)

const editForm = reactive({
	title: '',
	description: '',
	objectives: '',
	budget: '',
	timeline: '',
})

const filteredRequests = computed(() => {
	const term = searchQuery.value.trim().toLowerCase()
	if (!term) return requests.value
	return requests.value.filter(
		(r) =>
			r.title.toLowerCase().includes(term) ||
			(r.campaign_name || '').toLowerCase().includes(term) ||
			(r.author?.name || '').toLowerCase().includes(term),
	)
})

const selectedActivePhase = computed(
	() =>
		selectedDossier.value?.campaign_active_phase ??
		selectedDossier.value?.campaign?.active_phase ??
		null,
)

const isAuthor = computed(
	() =>
		Boolean(
			selectedDossier.value?.author?.id &&
				activeUser.value?.id &&
				selectedDossier.value.author.id === activeUser.value.id,
		),
)

// Modification et suppression autorisées uniquement pour l'auteur, dossier Pending et phase opening
const canEditOrDelete = computed(
	() =>
		Boolean(selectedDossier.value) &&
		isAuthor.value &&
		selectedDossier.value.status === 'Pending' &&
		selectedActivePhase.value === 'opening',
)

const editGuardReason = computed(() => {
	if (!isAuthor.value) {
		return 'Read-only: only the author of a request can edit or delete it.'
	}
	if (selectedDossier.value?.status !== 'Pending') {
		return `This request is already ${selectedDossier.value?.status} and can no longer be edited or deleted.`
	}
	return 'Editing and deletion are only allowed during the campaign Opening phase.'
})

const loadRequests = async () => {
	errorMessage.value = ''
	try {
		requests.value = await get(scopeMine.value ? '/dossiers?mine=true' : '/dossiers')
	} catch (err) {
		errorMessage.value = err?.message || 'Failed to load requests'
	}
}

const switchScope = (mine) => {
	scopeMine.value = mine
	loadRequests()
}

onMounted(loadRequests)

const openDetail = async (item) => {
	modalError.value = ''
	editing.value = false
	detailLoading.value = true
	selectedDossier.value = null
	try {
		selectedDossier.value = await get(`/dossiers/${item.id}`)
	} catch (err) {
		modalError.value = err?.message || 'Unable to load request details'
	} finally {
		detailLoading.value = false
	}
}

const closeDetail = () => {
	selectedDossier.value = null
	editing.value = false
	modalError.value = ''
}

const startEdit = () => {
	if (!selectedDossier.value || !canEditOrDelete.value) return
	editForm.title = selectedDossier.value.title || ''
	editForm.description = selectedDossier.value.description || ''
	editForm.objectives = (selectedDossier.value.objectives || []).join('\n')
	editForm.budget = String(selectedDossier.value.budget || '')
	editForm.timeline = selectedDossier.value.timeline || ''
	modalError.value = ''
	editing.value = true
}

const saveEdit = async () => {
	if (!selectedDossier.value) return
	modalError.value = ''
	const parsedBudget = Number(editForm.budget)
	if (!editForm.title.trim() || !editForm.description.trim() || !Number.isFinite(parsedBudget) || parsedBudget <= 0) {
		modalError.value = 'Title, description, and a positive budget are required.'
		return
	}
	savingEdit.value = true
	try {
		const updated = await patch(`/dossiers/${selectedDossier.value.id}`, {
			title: editForm.title.trim(),
			description: editForm.description.trim(),
			objectives: editForm.objectives
				.split('\n')
				.map((line) => line.trim())
				.filter(Boolean),
			budget: Math.round(parsedBudget),
			timeline: editForm.timeline.trim() || null,
		})
		selectedDossier.value = updated
		editing.value = false
		successMessage.value = `Updated "${updated.title}".`
		await loadRequests()
	} catch (err) {
		modalError.value = err?.message || 'Unable to update request'
	} finally {
		savingEdit.value = false
	}
}

const deleteDossier = async () => {
	if (!selectedDossier.value || !canEditOrDelete.value) return
	modalError.value = ''
	deleting.value = true
	try {
		const deletedTitle = selectedDossier.value.title
		await del(`/dossiers/${selectedDossier.value.id}`)
		closeDetail()
		successMessage.value = `Deleted "${deletedTitle}".`
		await loadRequests()
	} catch (err) {
		modalError.value = err?.message || 'Unable to delete request'
	} finally {
		deleting.value = false
	}
}

const downloadAttachment = async (file) => {
	try {
		await downloadBlob(file.download_url, file.filename)
	} catch (err) {
		modalError.value = err?.message || 'Unable to download attachment'
	}
}
</script>
