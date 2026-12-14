<template>
  <button
    :class="[
      'btn rounded-xl',
      variant === 'outline' ? 'btn-outline' : '',
      variant === 'ghost' ? 'btn-ghost' : '',
      variant === 'danger' ? 'btn-error' : '',
      size === 'sm' ? 'btn-sm' : '',
      fullWidth ? 'w-full' : ''
    ]"
    :style="variant === 'primary' ? 'background: #6495ed; color: white; border: none;' : ''"
    @click="$emit('click')"
  >
    <slot />
  </button>
</template>

<script setup>
defineProps({
  variant: {
    type: String,
    default: 'primary'
  },
  size: {
    type: String,
    default: 'md'
  },
  fullWidth: {
    type: Boolean,
    default: false
  }
})

defineEmits(['click'])
</script>