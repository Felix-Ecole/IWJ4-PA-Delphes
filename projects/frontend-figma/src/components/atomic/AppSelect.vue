<template>
	<div class="flex flex-col gap-2 w-full">
		<!-- Label -->
		<label v-if="label" :for="id" class="text-text-sm font-medium text-primary">
			{{ label }}
			<span v-if="required" class="text-red ml-1">*</span>
		</label>

		<!-- Select box -->
		<div class="relative flex items-center w-full">
			<select :id="id" v-model="model" :disabled="disabled" :required="required" :class="['input-custom appearance-none pr-10', error ? 'input-custom-error' : '', disabled ? 'opacity-50 cursor-not-allowed bg-secondary-highlight' : '']" @change="$emit('change', $event)">
				<option v-if="placeholder" value="" disabled selected>
					{{ placeholder }}
				</option>
				<option v-for="opt in options" :key="opt.value" :value="opt.value">
					{{ opt.label }}
				</option>
			</select>
		</div>

		<!-- Error message -->
		<p v-if="error" class="text-label-md text-red flex items-center gap-1 mt-1">
			<AppIcon name="x-circle" :size="14" />
			<span>{{ error }}</span>
		</p>
	</div>
</template>

<script setup lang="ts">
	import AppIcon from './AppIcon.vue';

	interface OptionItem {
		label: string;
		value: string | number;
	}

	interface Props {
		id?: string;
		label?: string;
		options: OptionItem[];
		placeholder?: string;
		disabled?: boolean;
		required?: boolean;
		error?: string;
	}

	withDefaults(defineProps<Props>(), {
		id: () => `select-${Math.random().toString(36).substring(2, 9)}`,
		label: '',
		placeholder: 'Sélectionner...',
		disabled: false,
		required: false,
		error: ''
	});

	const model = defineModel<string | number>();

	defineEmits<{
		(e: 'change', event: Event): void;
	}>();
</script>
