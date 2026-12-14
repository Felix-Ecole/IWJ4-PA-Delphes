<template>
	<div class="flex flex-col gap-2 w-full">
		<!-- Label -->
		<label v-if="label" :for="id" class="text-text-sm font-medium text-primary flex items-center justify-between">
			<span>
				{{ label }}
				<span v-if="required" class="text-red ml-1">*</span>
			</span>
			<span v-if="hint" class="text-label-sm font-normal text-primary-lighter">{{ hint }}</span>
		</label>

		<textarea :id="id" v-model="model" :rows="rows" :placeholder="placeholder" :disabled="disabled" :required="required" :class="['input-custom resize-y min-h-[90px]', error ? 'input-custom-error' : '', disabled ? 'opacity-50 cursor-not-allowed bg-secondary-highlight' : '']" @blur="$emit('blur', $event)" @focus="$emit('focus', $event)" />

		<!-- Message d'erreur -->
		<p v-if="error" class="text-label-md text-red flex items-center gap-1 mt-1">
			<AppIcon name="x-circle" :size="14" />
			<span>{{ error }}</span>
		</p>
	</div>
</template>

<script setup lang="ts">
	import AppIcon from './AppIcon.vue';

	interface Props {
		id?: string;
		label?: string;
		rows?: number;
		placeholder?: string;
		disabled?: boolean;
		required?: boolean;
		error?: string;
		hint?: string;
	}

	withDefaults(defineProps<Props>(), {
		id: () => `textarea-${Math.random().toString(36).substring(2, 9)}`,
		label: '',
		rows: 3,
		placeholder: '',
		disabled: false,
		required: false,
		error: '',
		hint: ''
	});

	const model = defineModel<string>();

	defineEmits<{
		(e: 'blur', event: FocusEvent): void;
		(e: 'focus', event: FocusEvent): void;
	}>();
</script>
