<template>
	<div
		v-if="mobileSidebarOpen"
		class="fixed inset-0 z-40 bg-black/40 lg:hidden"
		@click="closeMobileSidebar"
	></div>

	<aside
		class="fixed inset-y-0 left-0 z-50 w-56 flex flex-col border-r border-base-300 transition-transform duration-200 lg:static lg:translate-x-0 lg:shrink-0"
		:class="mobileSidebarOpen ? 'translate-x-0' : '-translate-x-full'"
		:style="dark ? 'background: #141E2F' : 'background: white'"
	>
		<div
			class="px-4 h-[53px] flex items-center justify-between border-b"
			:class="dark ? 'border-white/10' : 'border-base-300'"
		>
			<span class="text-xl font-medium" style="color: #6495ed">Delphes</span>
			<button
				type="button"
				class="lg:hidden text-sm px-2 py-1 rounded"
				:class="dark ? 'text-white/60 hover:text-white' : 'text-base-content/60 hover:text-base-content'"
				aria-label="Close navigation menu"
				@click="closeMobileSidebar"
			>
				✕
			</button>
		</div>

		<nav class="flex-1 p-3 flex flex-col gap-1 overflow-y-auto">
			<router-link
				v-for="item in links"
				:key="item.to"
				:to="item.to"
				class="flex items-center gap-3 p-2 rounded-lg text-sm transition-colors"
				:class="dark ? 'text-white/50 hover:bg-white/10' : 'hover:bg-base-200'"
				:style="
					isActive(item.to)
						? dark
							? 'background: rgba(255,255,255,0.1); color: white; font-weight: 500'
							: 'background: #eef2ff; color: #6495ed; font-weight: 500'
						: !dark
							? 'color: #6b7280'
							: ''
				"
				@click="closeMobileSidebar"
			>
				{{ item.label }}
			</router-link>
		</nav>

		<div class="px-3 pb-2">
			<button
				type="button"
				class="w-full text-left px-2 py-1.5 rounded-lg text-xs transition-colors cursor-pointer"
				:class="
					dark
						? 'text-white/50 hover:bg-white/10 hover:text-white'
						: 'text-base-content/60 hover:bg-base-200'
				"
				@click="openTotpModal"
			>
				{{ user?.totp_enabled ? '✓ 2FA Enabled' : '🔒 Enable 2FA (TOTP)' }}
			</button>
		</div>

		<div
			class="p-4 border-t flex items-center gap-3"
			:class="dark ? 'border-white/10' : 'border-base-300'"
		>
			<div
				class="w-8 h-8 rounded-full flex items-center justify-center text-xs font-medium text-white shrink-0"
				style="background: #6495ed"
			>
				{{ initials }}
			</div>
			<div class="flex-1 min-w-0">
				<p class="text-sm font-medium truncate" :class="dark ? 'text-white' : ''">
					{{ user?.name || 'User' }}
				</p>
				<p class="text-xs truncate" :class="dark ? 'text-white/40' : 'text-base-content/50'">
					{{ user?.role || '' }}
				</p>
			</div>
			<button
				type="button"
				class="text-sm cursor-pointer"
				:class="
					dark
						? 'text-white/30 hover:text-white/60'
						: 'text-base-content/30 hover:text-base-content/60'
				"
				title="Sign out"
				@click="$emit('logout')"
			>
				→
			</button>
		</div>

		<TotpEnrollModal :open="showTotpModal" @close="showTotpModal = false" />
	</aside>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import TotpEnrollModal from '../auth/TotpEnrollModal.vue'
import { useLayout } from '../../composables/useLayout'

const props = defineProps({
	links: {
		type: Array,
		required: true,
	},
	user: {
		type: Object,
		required: true,
	},
	dark: {
		type: Boolean,
		default: false,
	},
})

defineEmits(['logout'])

const route = useRoute()
const { mobileSidebarOpen, closeMobileSidebar } = useLayout()
const showTotpModal = ref(false)

watch(
	() => route.fullPath,
	() => {
		closeMobileSidebar()
	},
)

const openTotpModal = () => {
	closeMobileSidebar()
	showTotpModal.value = true
}

const isActive = (to) => {
	if (route.path === to) return true
	if (to === '/admin' || to === '/commission' || to === '/dashboard') return false
	return route.path.startsWith(`${to}/`)
}

const initials = computed(() => {
	if (props.user?.initials) return props.user.initials
	const name = props.user?.name || 'U'
	return name
		.split(' ')
		.map((n) => n[0])
		.join('')
		.toUpperCase()
		.slice(0, 2)
})
</script>
