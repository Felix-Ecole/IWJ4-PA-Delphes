import { defineStore } from 'pinia';
import { computed, ref } from 'vue';
import { mapDossierDetail, mapDossierListItem } from '@/api/mappers';
import { useApi } from '@/composables/useApi';
import type { ApiDossierDetail, ApiDossierListItem, Dossier } from '@/types';

export const useDossiersStore = defineStore('dossiers', () => {
	const dossiers = ref<Dossier[]>([]);
	const currentDossier = ref<Dossier | null>(null);
	const loading = ref(false);
	const error = ref<string | null>(null);

	const totalSubmissions = computed(() => dossiers.value.length);
	const pendingDossiers = computed(() => dossiers.value.filter((d) => d.status === 'Pending'));
	const approvedDossiers = computed(() => dossiers.value.filter((d) => d.status === 'Approved'));
	const rejectedDossiers = computed(() => dossiers.value.filter((d) => d.status === 'Rejected'));

	const totalBudgetRequested = computed(() =>
		dossiers.value.reduce((sum, d) => sum + d.estimatedBudget, 0)
	);

	// Formule unifiée avec /api/admin/stats : approuvés / total déposés (arrondi 1 décimale)
	const acceptanceRate = computed(() => {
		if (totalSubmissions.value === 0) return 0;
		return Math.round((approvedDossiers.value.length / totalSubmissions.value) * 1000) / 10;
	});

	const fetchDossiers = async (params?: {
		status?: string;
		campaignId?: number;
		search?: string;
		mine?: boolean;
	}) => {
		const api = useApi();
		loading.value = true;
		error.value = null;
		try {
			const query = new URLSearchParams();
			if (params?.status) query.set('status', params.status);
			if (params?.campaignId) query.set('campaign_id', String(params.campaignId));
			if (params?.search) query.set('search', params.search);
			if (params?.mine) query.set('mine', 'true');
			const suffix = query.toString() ? `?${query.toString()}` : '';
			const list = await api.get<ApiDossierListItem[]>(`/dossiers${suffix}`);
			dossiers.value = list.map(mapDossierListItem);
		} catch (err) {
			error.value = err instanceof Error ? err.message : 'Erreur chargement dossiers';
			throw err;
		} finally {
			loading.value = false;
		}
	};

	const fetchDossierById = async (id: number): Promise<Dossier> => {
		const api = useApi();
		loading.value = true;
		error.value = null;
		try {
			const detail = await api.get<ApiDossierDetail>(`/dossiers/${id}`);
			const mapped = mapDossierDetail(detail);
			currentDossier.value = mapped;
			return mapped;
		} catch (err) {
			error.value = err instanceof Error ? err.message : 'Erreur chargement dossier';
			throw err;
		} finally {
			loading.value = false;
		}
	};

	const submitDossier = async (
		payload: {
			campaign_id: number;
			title: string;
			description: string;
			objectives: string[];
			budget: number;
			timeline?: string;
		},
		files: File[] = []
	): Promise<Dossier> => {
		const api = useApi();
		const created = await api.post<ApiDossierDetail>('/dossiers', payload);
		if (files.length > 0) {
			const formData = new FormData();
			for (const file of files) {
				formData.append('files', file);
			}
			await api.post(`/dossiers/${created.id}/attachments`, formData);
			return await fetchDossierById(created.id);
		}
		const mapped = mapDossierDetail(created);
		dossiers.value.unshift(mapped);
		return mapped;
	};

	const submitDecision = async (
		id: number,
		decision: 'Approved' | 'Rejected',
		comment = ''
	): Promise<Dossier> => {
		const api = useApi();
		const updated = await api.post<ApiDossierDetail>(`/dossiers/${id}/decision`, {
			decision,
			comment
		});
		const mapped = mapDossierDetail(updated);
		currentDossier.value = mapped;
		return mapped;
	};

	const addComment = async (id: number, comment: string): Promise<Dossier> => {
		const api = useApi();
		await api.post(`/dossiers/${id}/comments`, { comment });
		return await fetchDossierById(id);
	};

	const updateDossier = async (
		id: number,
		payload: {
			title?: string;
			description?: string;
			objectives?: string[];
			budget?: number;
			timeline?: string;
		}
	): Promise<Dossier> => {
		const api = useApi();
		const updated = await api.patch<ApiDossierDetail>(`/dossiers/${id}`, payload);
		const mapped = mapDossierDetail(updated);
		currentDossier.value = mapped;
		const idx = dossiers.value.findIndex((d) => d.id === id);
		if (idx !== -1) dossiers.value[idx] = mapped;
		return mapped;
	};

	const deleteDossier = async (id: number): Promise<void> => {
		const api = useApi();
		await api.del(`/dossiers/${id}`);
		dossiers.value = dossiers.value.filter((d) => d.id !== id);
		if (currentDossier.value?.id === id) {
			currentDossier.value = null;
		}
	};

	const getPendingCountByCampaign = (campaignId: number) =>
		dossiers.value.filter((d) => d.campaignId === campaignId && d.status === 'Pending').length;

	return {
		dossiers,
		currentDossier,
		loading,
		error,
		totalSubmissions,
		pendingDossiers,
		approvedDossiers,
		rejectedDossiers,
		totalBudgetRequested,
		acceptanceRate,
		fetchDossiers,
		fetchDossierById,
		submitDossier,
		submitDecision,
		addComment,
		updateDossier,
		deleteDossier,
		getPendingCountByCampaign
	};
});
