import { defineStore } from 'pinia';
import { computed, ref } from 'vue';
import { mapUser } from '@/api/mappers';
import { TOKEN_STORAGE_KEY, useApi } from '@/composables/useApi';
import type { ApiLoginResponse, ApiTotpSetupResponse, ApiUser, User } from '@/types';

export const useAuthStore = defineStore('auth', () => {
	const currentUser = ref<User | null>(null);
	const accessToken = ref<string | null>(localStorage.getItem(TOKEN_STORAGE_KEY));
	const challengeToken = ref<string | null>(null);
	const pending2FA = ref(false);

	const isAuthenticated = computed(() => Boolean(currentUser.value && accessToken.value));
	const isEmployee = computed(() => currentUser.value?.role === 'Employee');
	const isManager = computed(() => currentUser.value?.role === 'Manager');
	const isSubmitter = computed(() => isEmployee.value || isManager.value);
	const isAdmin = computed(() => currentUser.value?.role === 'Super Admin');
	const isCommissionMember = computed(() => currentUser.value?.role === 'Commission Member');
	const canReviewDossiers = computed(() => isAdmin.value || isCommissionMember.value);

	const setSession = (token: string, apiUser: ApiUser) => {
		accessToken.value = token;
		currentUser.value = mapUser(apiUser);
		challengeToken.value = null;
		pending2FA.value = false;
		localStorage.setItem(TOKEN_STORAGE_KEY, token);
	};

	const login = async (email: string, password: string): Promise<{ requires2FA: boolean }> => {
		const api = useApi();
		const res = await api.post<ApiLoginResponse>(
			'/auth/login',
			{ email, password },
			{ skipAuthRedirect: true }
		);
		if (res.requires_totp && res.challenge_token) {
			challengeToken.value = res.challenge_token;
			pending2FA.value = true;
			return { requires2FA: true };
		}
		if (res.access_token && res.user) {
			setSession(res.access_token, res.user);
		}
		return { requires2FA: false };
	};

	const verify2FA = async (code: string): Promise<boolean> => {
		if (!challengeToken.value) return false;
		const api = useApi();
		const res = await api.post<ApiLoginResponse>(
			'/auth/totp/verify',
			{ challenge_token: challengeToken.value, code: code.trim() },
			{ skipAuthRedirect: true }
		);
		if (res.access_token && res.user) {
			setSession(res.access_token, res.user);
			return true;
		}
		return false;
	};

	const fetchMe = async (): Promise<User | null> => {
		if (!accessToken.value) return null;
		const api = useApi();
		try {
			const dto = await api.get<ApiUser>('/auth/me');
			currentUser.value = mapUser(dto);
			return currentUser.value;
		} catch {
			clearLocalSession();
			return null;
		}
	};

	const setupTotp = async (): Promise<ApiTotpSetupResponse> => {
		const api = useApi();
		return await api.post<ApiTotpSetupResponse>('/auth/totp/setup', {});
	};

	const enableTotp = async (code: string): Promise<User> => {
		const api = useApi();
		const dto = await api.post<ApiUser>('/auth/totp/enable', { code: code.trim() });
		currentUser.value = mapUser(dto);
		return currentUser.value;
	};

	const disableTotp = async (password: string): Promise<{ totp_enabled: boolean }> => {
		const api = useApi();
		const res = await api.post<{ totp_enabled: boolean }>('/auth/totp/disable', { password });
		if (currentUser.value) {
			currentUser.value = { ...currentUser.value, totpEnabled: Boolean(res.totp_enabled) };
		}
		return res;
	};

	const cancel2FA = () => {
		pending2FA.value = false;
		challengeToken.value = null;
	};

	const requestPasswordReset = async (email: string): Promise<{ message: string }> => {
		const api = useApi();
		return await api.post<{ message: string }>(
			'/auth/forgot-password',
			{ email },
			{ skipAuthRedirect: true }
		);
	};

	const confirmPasswordReset = async (token: string, newPassword: string): Promise<{ message: string }> => {
		const api = useApi();
		return await api.post<{ message: string }>(
			'/auth/reset-password',
			{ token, new_password: newPassword },
			{ skipAuthRedirect: true }
		);
	};

	const clearLocalSession = () => {
		currentUser.value = null;
		accessToken.value = null;
		challengeToken.value = null;
		pending2FA.value = false;
		localStorage.removeItem(TOKEN_STORAGE_KEY);
	};

	const logout = async () => {
		const api = useApi();
		try {
			if (accessToken.value) {
				await api.post('/auth/logout', {}, { skipAuthRedirect: true });
			}
		} catch {
			// Nettoyage local garanti
		} finally {
			clearLocalSession();
		}
	};

	return {
		currentUser,
		accessToken,
		pending2FA,
		isAuthenticated,
		isEmployee,
		isManager,
		isSubmitter,
		isAdmin,
		isCommissionMember,
		canReviewDossiers,
		login,
		verify2FA,
		fetchMe,
		setupTotp,
		enableTotp,
		disableTotp,
		cancel2FA,
		requestPasswordReset,
		confirmPasswordReset,
		logout
	};
});
