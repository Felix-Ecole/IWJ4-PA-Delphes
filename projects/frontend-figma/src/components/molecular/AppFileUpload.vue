<template>
	<div class="flex flex-col gap-3 w-full">
		<label v-if="label" class="text-text-sm font-medium text-primary">
			{{ label }}
			<span v-if="required" class="text-red ml-1">*</span>
		</label>

		<div
			:class="[
				'border-2 border-dashed rounded-xl p-6 sm:p-8 flex flex-col items-center justify-center text-center cursor-pointer transition-all bg-white hover:bg-secondary-highlight/50',
				isDragging ? 'border-blue bg-secondary-lightest' : 'border-secondary-dark/40',
				localError || error ? 'border-red bg-red-lighter/10' : ''
			]"
			@dragover.prevent="isDragging = true"
			@dragleave.prevent="isDragging = false"
			@drop.prevent="handleDrop"
			@click="triggerFileInput"
		>
			<input
				ref="fileInputRef"
				type="file"
				multiple
				:accept="acceptedFormats"
				class="hidden"
				@change="handleFileChange"
			/>

			<div class="w-12 h-12 rounded-full bg-secondary-lightest flex items-center justify-center text-blue mb-3">
				<AppIcon name="upload" :size="24" />
			</div>

			<p class="text-text-md font-semibold text-primary mb-1">
				Glissez vos fichiers ou cliquez pour téléverser
			</p>
			<p class="text-label-md text-primary-lighter">
				{{ hint }}
			</p>
		</div>

		<p v-if="localError || error" class="text-label-md text-red flex items-center gap-1">
			<AppIcon name="x-circle" :size="14" />
			<span>{{ localError || error }}</span>
		</p>

		<div v-if="model.length > 0" class="flex flex-col gap-2 mt-2">
			<div
				v-for="(file, idx) in model"
				:key="file.id || idx"
				class="flex items-center justify-between p-3 rounded-lg border border-secondary-light/60 bg-white"
			>
				<div class="flex items-center gap-3 min-w-0">
					<div class="w-8 h-8 rounded-lg bg-secondary-lightest flex items-center justify-center text-blue shrink-0">
						<AppIcon :name="file.name.endsWith('.xlsx') ? 'file-spreadsheet' : 'file-text'" :size="18" />
					</div>
					<div class="truncate">
						<p class="text-text-sm font-medium text-primary truncate">{{ file.name }}</p>
						<p class="text-label-sm text-primary-lighter">{{ formatFileSize(file.size) }}</p>
					</div>
				</div>

				<button
					type="button"
					class="p-2 text-primary-lighter hover:text-red transition-colors rounded-md hover:bg-red-lighter/30 cursor-pointer"
					title="Supprimer le fichier"
					@click.stop="removeFile(idx)"
				>
					<AppIcon name="x" :size="16" />
				</button>
			</div>
		</div>
	</div>
</template>

<script setup lang="ts">
	import { ref } from 'vue';
	import type { AttachmentFile } from '@/types';
	import AppIcon from '../atomic/AppIcon.vue';

	interface Props {
		label?: string;
		hint?: string;
		acceptedFormats?: string;
		maxSizeMb?: number;
		required?: boolean;
		error?: string;
	}

	const props = withDefaults(defineProps<Props>(), {
		label: '',
		hint: 'PDF, DOCX, XLSX — jusqu’à 10 Mo',
		acceptedFormats: '.pdf,.docx,.xlsx',
		maxSizeMb: 10,
		required: false,
		error: ''
	});

	const model = defineModel<AttachmentFile[]>({ default: () => [] });

	const fileInputRef = ref<HTMLInputElement | null>(null);
	const isDragging = ref(false);
	const localError = ref('');

	const ALLOWED_EXTENSIONS = new Set(['pdf', 'docx', 'xlsx']);

	const triggerFileInput = () => {
		fileInputRef.value?.click();
	};

	const handleFileChange = (e: Event) => {
		const target = e.target as HTMLInputElement;
		if (target.files) {
			addFiles(Array.from(target.files));
			target.value = '';
		}
	};

	const handleDrop = (e: DragEvent) => {
		isDragging.value = false;
		if (e.dataTransfer?.files) {
			addFiles(Array.from(e.dataTransfer.files));
		}
	};

	const addFiles = (files: File[]) => {
		localError.value = '';
		const maxBytes = props.maxSizeMb * 1024 * 1024;
		const validAttachments: AttachmentFile[] = [];

		for (const file of files) {
			const ext = (file.name.split('.').pop() || '').toLowerCase();
			if (!ALLOWED_EXTENSIONS.has(ext)) {
				localError.value = `Format non supporté (${file.name}). Formats autorisés : .pdf, .docx, .xlsx`;
				continue;
			}
			if (file.size > maxBytes) {
				localError.value = `Le fichier ${file.name} dépasse ${props.maxSizeMb} Mo.`;
				continue;
			}
			validAttachments.push({
				id: `file-${Date.now()}-${Math.random().toString(36).substring(2, 6)}`,
				name: file.name,
				size: file.size,
				type: ext,
				rawFile: file
			});
		}

		if (validAttachments.length > 0) {
			model.value = [...model.value, ...validAttachments];
		}
	};

	const removeFile = (idx: number) => {
		model.value = model.value.filter((_, i) => i !== idx);
	};

	const formatFileSize = (bytes: number): string => {
		if (bytes < 1024) return `${bytes} o`;
		if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} Ko`;
		return `${(bytes / (1024 * 1024)).toFixed(1)} Mo`;
	};
</script>
