<template>
  <div class="flex flex-col gap-1">
    <label v-if="label" class="text-sm font-medium">{{ label }} <span v-if="required" class="text-red-400">*</span></label>
    <input
      v-if="type !== 'textarea'"
      :type="type"
      :placeholder="placeholder"
      class="input w-full bg-base-200 border border-base-300"
      :class="{ 'border-red-400': error }"
      v-model="model"
    />
    <textarea
      v-else
      :placeholder="placeholder"
      class="textarea w-full bg-base-200 border border-base-300"
      :class="{ 'border-red-400': error }"
      :rows="rows"
      v-model="model"
    ></textarea>
    <p v-if="error" class="text-xs text-red-400">{{ error }}</p>
  </div>
</template>

<script setup>
const model = defineModel()

defineProps({
  label: String,
  placeholder: String,
  type: {
    type: String,
    default: 'text'
  },
  required: {
    type: Boolean,
    default: false
  },
  error: String,
  rows: {
    type: Number,
    default: 4
  }
})
</script>