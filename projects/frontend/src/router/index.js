import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { getHomeRouteForRole } from '../composables/useAuth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: '/login',
    },
    {
      path: '/login',
      component: () => import('../views/auth/LoginView.vue'),
      meta: { requiresAuth: false },
    },
    {
      path: '/dashboard',
      component: () => import('../views/employee/DashboardView.vue'),
      meta: { requiresAuth: true, roles: ['Employee', 'Manager'] },
    },
    {
      path: '/new-request',
      component: () => import('../views/employee/NewRequestView.vue'),
      meta: { requiresAuth: true, roles: ['Employee', 'Manager'] },
    },
    {
      path: '/my-requests',
      component: () => import('../views/employee/MyRequestsView.vue'),
      meta: { requiresAuth: true, roles: ['Employee', 'Manager'] },
    },
    {
      path: '/confirmation',
      component: () => import('../views/employee/ConfirmationView.vue'),
      meta: { requiresAuth: true, roles: ['Employee', 'Manager'] },
    },
    {
      path: '/admin',
      component: () => import('../views/admin/AdminDashboardView.vue'),
      meta: { requiresAuth: true, roles: ['Super Admin'] },
    },
    {
      path: '/admin/dossiers',
      component: () => import('../views/admin/AllDossiersView.vue'),
      meta: { requiresAuth: true, roles: ['Super Admin'] },
    },
    {
      path: '/admin/phases',
      component: () => import('../views/admin/PhaseManagementView.vue'),
      meta: { requiresAuth: true, roles: ['Super Admin'] },
    },
    {
      path: '/admin/users',
      component: () => import('../views/admin/UsersView.vue'),
      meta: { requiresAuth: true, roles: ['Super Admin'] },
    },
    {
      path: '/commission',
      component: () => import('../views/commission/CommissionView.vue'),
      meta: { requiresAuth: true, roles: ['Commission Member'] },
    },
    {
      path: '/commission/dossiers',
      component: () => import('../views/commission/AllDossiersCommissionView.vue'),
      meta: { requiresAuth: true, roles: ['Commission Member'] },
    },
    {
      path: '/commission/dossiers/:id',
      component: () => import('../views/commission/DossierDetailView.vue'),
      meta: { requiresAuth: true, roles: ['Commission Member', 'Super Admin'] },
    },
    {
      path: '/commission/approved',
      component: () => import('../views/commission/ApprovedView.vue'),
      meta: { requiresAuth: true, roles: ['Commission Member'] },
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'NotFound',
      component: () => import('../views/NotFoundView.vue'),
      meta: { requiresAuth: false },
    },
  ],
})

router.beforeEach(async (to) => {
  const authStore = useAuthStore()

  if (authStore.accessToken && !authStore.user) {
    await authStore.fetchMe()
  }

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return '/login'
  }

  if (to.path === '/login' && authStore.isAuthenticated) {
    return getHomeRouteForRole(authStore.user?.role)
  }

  if (to.meta.roles && authStore.user && !to.meta.roles.includes(authStore.user.role)) {
    return getHomeRouteForRole(authStore.user.role)
  }

  return true
})

export default router
