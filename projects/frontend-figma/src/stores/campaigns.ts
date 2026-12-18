import { defineStore } from 'pinia';
import { computed, ref } from 'vue';
import { mapCampaign } from '@/api/mappers';
import { useApi } from '@/composables/useApi';
import type { ApiCampaign, ApiCampaignPhase, Campaign, PhaseStatus, PhaseType } from '@/types';

export interface PhaseUpdateInput {
	type: PhaseType;
	start_date: string | null;
	end_date: string | null;
	status: PhaseStatus;
}

export const useCampaignsStore = defineStore('campaigns', () => {
	const campaigns = ref<Campaign[]>([]);
	const loading = ref(false);
	const error = ref<string | null>(null);

	const openCampaigns = computed(() =>
		campaigns.value.filter((c) => {
			if (c.status !== 'Open') return false;
			const active = c.phases.find((p) => p.status === 'Active');
			return !active || active.type === 'opening';
		})
	);
	const activeCampaign = computed(() => campaigns.value[0] || null);

	const fetchCampaigns = async () => {
		const api = useApi();
		loading.value = true;
		error.value = null;
		try {
			const list = await api.get<ApiCampaign[]>('/campaigns');
			campaigns.value = list.map(mapCampaign);
		} catch (err) {
			error.value = err instanceof Error ? err.message : 'Erreur chargement campagnes';
			throw err;
		} finally {
			loading.value = false;
		}
	};

	const createCampaign = async (payload: {
		name: string;
		closes_at: string;
		total_budget: number;
	}): Promise<Campaign> => {
		const api = useApi();
		const created = await api.post<ApiCampaign>('/campaigns', payload);
		const mapped = mapCampaign(created);
		campaigns.value.unshift(mapped);
		return mapped;
	};

	const updatePhases = async (campaignId: number, phases: PhaseUpdateInput[]) => {
		const api = useApi();
		const updatedPhases = await api.put<ApiCampaignPhase[]>(`/campaigns/${campaignId}/phases`, {
			phases
		});
		const target = campaigns.value.find((c) => c.id === campaignId);
		if (target) {
			target.phases = updatedPhases.map((p) => ({
				id: p.id,
				name: p.name,
				type: p.type,
				status: p.status,
				startDate: p.start_date || '',
				endDate: p.end_date || ''
			}));
		}
		return updatedPhases;
	};

	const getCampaignById = (id: number) => {
		return campaigns.value.find((c) => c.id === id);
	};

	return {
		campaigns,
		loading,
		error,
		openCampaigns,
		activeCampaign,
		fetchCampaigns,
		createCampaign,
		updatePhases,
		getCampaignById
	};
});
