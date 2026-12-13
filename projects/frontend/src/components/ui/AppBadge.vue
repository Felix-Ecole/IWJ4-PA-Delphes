<template>
  <span
    class="text-xs font-medium px-2.5 py-1 rounded-full"
    :style="badgeStyle"
  >
    <slot />
  </span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  variant: {
    type: String,
    default: 'info'
  }
})

const badgeStyle = computed(() => {
  const styles = {
    open: 'background: #d1fae5; color: #065f46',
    approved: 'background: #d1fae5; color: #065f46',
    closed: 'background: #fef3c7; color: #92400e',
    pending: 'background: #fef3c7; color: #92400e',
    rejected: 'background: #fee2e2; color: #991b1b',
    done: 'background: #f3f4f6; color: #6b7280',
    info: 'background: #dbeafe; color: #1e40af',
  }
  return styles[props.variant] || styles.info
})
</script>