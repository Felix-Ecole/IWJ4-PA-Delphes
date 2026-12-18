<template>
	<div class="bg-base-100 border-b border-base-300 px-4 sm:px-8 py-2.5 flex items-center justify-between gap-3">
		<div class="flex items-center gap-3 min-w-0">
			<button
				type="button"
				class="lg:hidden btn btn-ghost btn-sm px-2 text-base-content"
				aria-label="Open navigation menu"
				@click="toggleMobileSidebar"
			>
				☰
			</button>
			<span class="text-sm font-medium truncate">{{ title }}</span>
		</div>
		<div class="flex items-center gap-3 shrink-0">
			<div
				v-if="searchable"
				class="hidden sm:flex items-center gap-2 bg-base-200 rounded-lg px-3 py-1.5 border border-base-300"
			>
				<span class="text-base-content/40 text-sm">🔍</span>
				<input
					type="text"
					:placeholder="searchPlaceholder"
					class="bg-transparent text-sm outline-none w-36 md:w-44"
					:value="search"
					@input="$emit('update:search', $event.target.value)"
				/>
			</div>
			<div
				class="w-8 h-8 rounded-full flex items-center justify-center text-xs font-medium text-white shrink-0"
				:style="`background: ${dark ? '#141E2F' : '#6495ed'}`"
			>
				{{ initials }}
			</div>
		</div>
	</div>
</template>

<script setup>
import { computed } from 'vue'
import { useLayout } from '../../composables/useLayout'

const props = defineProps({
	title: {
		type: String,
		required: true,
	},
	userName: {
		type: String,
		default: 'Sophie Martin',
	},
	dark: {
		type: Boolean,
		default: false,
	},
	searchable: {
		type: Boolean,
		default: false,
	},
	search: {
		type: String,
		default: '',
	},
	searchPlaceholder: {
		type: String,
		default: 'Search...',
	},
})

defineEmits(['update:search'])

const { toggleMobileSidebar } = useLayout()

const initials = computed(() =>
	props.userName
		.split(' ')
		.filter(Boolean)
		.map((n) => n[0])
		.join('')
		.toUpperCase()
		.slice(0, 2),
)
</script>
