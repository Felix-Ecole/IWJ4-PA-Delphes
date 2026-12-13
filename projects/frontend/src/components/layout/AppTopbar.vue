<template>
  <div class="bg-base-100 border-b border-base-300 px-8 py-2.5 flex items-center justify-between">
    <span class="text-sm font-medium">{{ title }}</span>
    <div class="flex items-center gap-3">
      <div class="flex items-center gap-2 bg-base-200 rounded-lg px-3 py-1.5">
        <span class="text-base-content/40 text-sm">🔍</span>
        <input
          type="text"
          placeholder="Search..."
          class="bg-transparent text-sm outline-none w-40"
          v-model="search"
        />
      </div>
      <div class="relative">
        <button class="text-base-content/40 hover:text-base-content text-lg">🔔</button>
        <span class="absolute -top-1 -right-1 w-2 h-2 rounded-full bg-red-500"></span>
      </div>
      <div
        class="w-8 h-8 rounded-full flex items-center justify-center text-xs font-medium text-white"
        :style="`background: ${dark ? '#141E2F' : '#6495ed'}`"
      >
        {{ initials }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  title: {
    type: String,
    required: true
  },
  userName: {
    type: String,
    default: 'Sophie Martin'
  },
  dark: {
    type: Boolean,
    default: false
  }
})

const search = ref('')

const initials = computed(() =>
  props.userName
    .split(' ')
    .map(n => n[0])
    .join('')
    .toUpperCase()
    .slice(0, 2)
)
</script>