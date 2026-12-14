import { describe, it, expect, vi, beforeEach } from 'vitest';
import { ApiError, useApi } from '@/composables/useApi';

describe('useApi (frontend-figma)', () => {
	beforeEach(() => {
		localStorage.clear();
		vi.restoreAllMocks();
	});

	it('sends Bearer authorization header and returns JSON payload', async () => {
		localStorage.setItem('delphes_access_token', 'figma-token');
		const fetchMock = vi.fn().mockResolvedValue({
			ok: true,
			status: 200,
			json: async () => ({ status: 'ok' })
		});
		vi.stubGlobal('fetch', fetchMock);

		const api = useApi();
		const res = await api.get<{ status: string }>('/health');

		expect(res).toEqual({ status: 'ok' });
		expect(fetchMock).toHaveBeenCalledWith(
			'/api/health',
			expect.objectContaining({
				method: 'GET',
				headers: expect.objectContaining({
					Authorization: 'Bearer figma-token'
				})
			})
		);
	});

	it('throws ApiError on non-2xx HTTP status', async () => {
		vi.stubGlobal(
			'fetch',
			vi.fn().mockResolvedValue({
				ok: false,
				status: 403,
				json: async () => ({ detail: 'Insufficient permissions' })
			})
		);

		const api = useApi();
		await expect(api.get('/users')).rejects.toBeInstanceOf(ApiError);
	});
});
