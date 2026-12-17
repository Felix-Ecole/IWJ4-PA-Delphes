import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import type { UserRole } from '@/types';

declare module 'vue-router' {
	interface RouteMeta {
		requiresAuth?: boolean;
		requiresGuest?: boolean;
		roles?: UserRole[];
		title?: string;
	}
}

const routes: RouteRecordRaw[] = [
	{
		path: '/',
		name: 'Home',
		redirect: () => {
			const authStore = useAuthStore();
			if (!authStore.isAuthenticated) return '/login';
			return authStore.isSubmitter ? '/dashboard' : '/admin/dashboard';
		}
	},
	{
		path: '/login',
		name: 'Login',
		component: () => import('@/views/auth/LoginView.vue'),
		meta: { requiresGuest: true }
	},
	{
		path: '/dashboard',
		name: 'UserDashboard',
		component: () => import('@/views/user/UserDashboardView.vue'),
		meta: { requiresAuth: true, roles: ['Employee', 'Manager'] }
	},
	{
		path: '/requests',
		name: 'UserRequests',
		component: () => import('@/views/user/RequestsView.vue'),
		meta: { requiresAuth: true, roles: ['Employee', 'Manager'] }
	},
	{
		path: '/submit-request',
		name: 'SubmitWizard',
		component: () => import('@/views/user/SubmitWizardView.vue'),
		meta: { requiresAuth: true, roles: ['Employee', 'Manager'] }
	},
	{
		path: '/admin/dashboard',
		name: 'AdminDashboard',
		component: () => import('@/views/admin/AdminDashboardView.vue'),
		meta: { requiresAuth: true, roles: ['Commission Member', 'Super Admin'] }
	},
	{
		path: '/admin/dossiers',
		name: 'AdminFolders',
		component: () => import('@/views/admin/FoldersView.vue'),
		meta: { requiresAuth: true, roles: ['Commission Member', 'Super Admin'] }
	},
	{
		path: '/admin/dossiers/:id',
		name: 'AdminCaseDetail',
		component: () => import('@/views/admin/CaseDetailView.vue'),
		meta: { requiresAuth: true, roles: ['Commission Member', 'Super Admin'] }
	},
	{
		path: '/admin/phases',
		name: 'PhaseManagement',
		component: () => import('@/views/admin/PhaseManagementView.vue'),
		meta: { requiresAuth: true, roles: ['Super Admin'] }
	},
	{
		path: '/admin/users',
		name: 'UserManagement',
		component: () => import('@/views/admin/UsersView.vue'),
		meta: { requiresAuth: true, roles: ['Super Admin'] }
	},
	{
		path: '/design-system',
		name: 'DesignSystem',
		component: () => import('@/views/system/DesignSystemView.vue'),
		meta: { requiresAuth: true, title: 'Design System — Delphes' }
	},
	{
		path: '/:pathMatch(.*)*',
		name: 'NotFound',
		component: () => import('@/views/NotFoundView.vue')
	}
];

export const router = createRouter({
	history: createWebHistory(),
	routes,
	scrollBehavior() {
		return { top: 0 };
	}
});

router.beforeEach(async (to) => {
	const authStore = useAuthStore();

	if (authStore.accessToken && !authStore.currentUser) {
		await authStore.fetchMe();
	}

	if (to.meta.requiresAuth && !authStore.isAuthenticated) {
		return '/login';
	}

	if (to.meta.requiresGuest && authStore.isAuthenticated) {
		return authStore.isSubmitter ? '/dashboard' : '/admin/dashboard';
	}

	if (to.meta.roles && authStore.currentUser && !to.meta.roles.includes(authStore.currentUser.role)) {
		return authStore.isSubmitter ? '/dashboard' : '/admin/dashboard';
	}

	return true;
});
