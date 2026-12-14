<template>
	<div class="w-full overflow-x-auto">
		<table class="w-full text-left border-collapse">
			<!-- En-tête -->
			<thead>
				<tr class="border-b border-secondary-light/60 bg-secondary-highlight text-label-md font-semibold text-primary-lighter uppercase tracking-wider">
					<th v-for="col in columns" :key="col.key" :class="['px-5 py-4', col.align ? `text-${col.align}` : '', col.headerClass]">
						{{ col.label }}
					</th>
				</tr>
			</thead>

			<!-- Corps de table -->
			<tbody class="divide-y divide-secondary-light/40 text-text-sm">
				<tr v-for="(item, idx) in items" :key="item[rowKey] || idx" class="hover:bg-secondary-lightest/40 transition-colors">
					<td v-for="col in columns" :key="col.key" :class="['px-5 py-4', col.align ? `text-${col.align}` : '', col.cellClass]">
						<slot :name="col.key" :item="item" :index="idx">
							{{ item[col.key] }}
						</slot>
					</td>
				</tr>

				<tr v-if="items.length === 0">
					<td :colspan="columns.length" class="px-5 py-8 text-center text-primary-lighter">
						{{ emptyText }}
					</td>
				</tr>
			</tbody>
		</table>
	</div>
</template>

<script setup lang="ts">
	export interface TableColumn {
		key: string;
		label: string;
		align?: 'left' | 'center' | 'right';
		headerClass?: string;
		cellClass?: string;
	}

	interface Props {
		columns: TableColumn[];
		items: any[];
		rowKey?: string;
		emptyText?: string;
	}

	withDefaults(defineProps<Props>(), {
		rowKey: 'id',
		emptyText: 'Aucune donnée disponible.'
	});
</script>
