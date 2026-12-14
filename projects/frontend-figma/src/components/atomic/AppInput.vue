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

		<!-- Champ de saisie -->
		<div class="relative flex items-center w-full">
			<!-- Icône gauche -->
			<div v-if="iconLeft" class="absolute left-4 pointer-events-none text-primary-lighter">
				<AppIcon :name="iconLeft" :size="18" />
			</div>

			<input :id="id" v-model="model" :type="type" :placeholder="placeholder" :disabled="disabled" :required="required" :class="['input-custom', iconLeft ? 'pl-10' : '', iconRight ? 'pr-10' : '', error ? 'input-custom-error' : '', disabled ? 'opacity-50 cursor-not-allowed bg-secondary-highlight' : '']" @blur="$emit('blur', $event)" @focus="$emit('focus', $event)" />

			<!-- Icône droite -->
			<div v-if="iconRight" class="absolute right-4 pointer-events-none text-primary-lighter">
				<AppIcon :name="iconRight" :size="18" />
			</div>
		</div>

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
		type?: string;
		placeholder?: string;
		disabled?: boolean;
		required?: boolean;
		error?: string;
		hint?: string;
		iconLeft?: string;
		iconRight?: string;
	}

	withDefaults(defineProps<Props>(), {
		id: () => `input-${Math.random().toString(36).substring(2, 9)}`,
		label: '',
		type: 'text',
		placeholder: '',
		disabled: false,
		required: false,
		error: '',
		hint: '',
		iconLeft: '',
		iconRight: ''
	});

	const model = defineModel<string | number>();

	defineEmits<{
		(e: 'blur', event: FocusEvent): void;
		(e: 'focus', event: FocusEvent): void;
	}>();
</script>
