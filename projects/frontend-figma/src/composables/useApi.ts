import { ref } from 'vue';

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/$/, '');
export const TOKEN_STORAGE_KEY = 'delphes_access_token';

export class ApiError extends Error {
	status: number;
	details: unknown;

	constructor(message: string, status: number, details: unknown = null) {
		super(message);
		this.name = 'ApiError';
		this.status = status;
		this.details = details;
	}
}

interface RequestOptions {
	headers?: Record<string, string>;
	token?: string;
	responseType?: 'json' | 'blob';
	skipAuthRedirect?: boolean;
}

function buildUrl(endpoint: string): string {
	if (endpoint.startsWith('http://') || endpoint.startsWith('https://')) {
		return endpoint;
	}
	if (endpoint.startsWith('/api/')) {
		return endpoint;
	}
	const normalized = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
	return `${API_BASE_URL}${normalized}`;
}

async function parseErrorMessage(response: Response): Promise<{ message: string; details: unknown }> {
	try {
		const payload = await response.json();
		if (typeof payload?.detail === 'string') {
			return { message: payload.detail, details: payload };
		}
		if (Array.isArray(payload?.detail)) {
			const joined = payload.detail
				.map((item: { msg?: string }) => item.msg || JSON.stringify(item))
				.join(', ');
			return { message: joined || 'Erreur de validation', details: payload.detail };
		}
		return { message: payload?.message || `HTTP ${response.status}`, details: payload };
	} catch {
		return { message: response.statusText || `HTTP ${response.status}`, details: null };
	}
}

export function useApi() {
	const loading = ref(false);
	const error = ref<string | null>(null);

	const request = async <T = unknown>(
		method: string,
		endpoint: string,
		body?: unknown,
		options: RequestOptions = {}
	): Promise<T> => {
		loading.value = true;
		error.value = null;

		const headers: Record<string, string> = { ...options.headers };
		const token = options.token || localStorage.getItem(TOKEN_STORAGE_KEY);
		if (token && !headers.Authorization) {
			headers.Authorization = `Bearer ${token}`;
		}

		const isFormData = typeof FormData !== 'undefined' && body instanceof FormData;
		let serializedBody: BodyInit | undefined;
		if (body !== undefined) {
			if (isFormData) {
				serializedBody = body;
			} else {
				headers['Content-Type'] = 'application/json';
				serializedBody = JSON.stringify(body);
			}
		}

		try {
			const response = await fetch(buildUrl(endpoint), {
				method,
				headers,
				credentials: 'include',
				body: serializedBody
			});

			if (!response.ok) {
				const parsed = await parseErrorMessage(response);
				if (response.status === 401 && !options.skipAuthRedirect) {
					localStorage.removeItem(TOKEN_STORAGE_KEY);
				}
				const apiError = new ApiError(parsed.message, response.status, parsed.details);
				error.value = apiError.message;
				throw apiError;
			}

			if (response.status === 204) {
				return null as T;
			}

			if (options.responseType === 'blob') {
				return (await response.blob()) as T;
			}

			return (await response.json()) as T;
		} catch (err) {
			if (err instanceof ApiError) {
				throw err;
			}
			const message = err instanceof Error ? err.message : 'Erreur réseau';
			const networkErr = new ApiError(message, 0);
			error.value = networkErr.message;
			throw networkErr;
		} finally {
			loading.value = false;
		}
	};

	const get = <T = unknown>(endpoint: string, options?: RequestOptions) =>
		request<T>('GET', endpoint, undefined, options);
	const post = <T = unknown>(endpoint: string, data?: unknown, options?: RequestOptions) =>
		request<T>('POST', endpoint, data, options);
	const put = <T = unknown>(endpoint: string, data?: unknown, options?: RequestOptions) =>
		request<T>('PUT', endpoint, data, options);
	const patch = <T = unknown>(endpoint: string, data?: unknown, options?: RequestOptions) =>
		request<T>('PATCH', endpoint, data, options);
	const del = <T = unknown>(endpoint: string, options?: RequestOptions) =>
		request<T>('DELETE', endpoint, undefined, options);

	const downloadBlob = async (endpoint: string, filename = 'document') => {
		const blob = await request<Blob>('GET', endpoint, undefined, { responseType: 'blob' });
		const url = URL.createObjectURL(blob);
		const link = document.createElement('a');
		link.href = url;
		link.download = filename;
		document.body.appendChild(link);
		link.click();
		link.remove();
		URL.revokeObjectURL(url);
	};

	return {
		loading,
		error,
		get,
		post,
		put,
		patch,
		del,
		downloadBlob
	};
}
