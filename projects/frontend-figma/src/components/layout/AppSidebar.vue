<template>
	<aside class="hidden lg:flex flex-col justify-between w-64 bg-white border-r border-secondary-light/60 h-[calc(100dvh-60px)] sticky top-[60px] shrink-0 z-20 select-none box-border">
		<div class="p-4 flex flex-col gap-6 overflow-y-auto">
			<div class="px-2 pt-2">
				<router-link to="/" class="flex items-center gap-2">
					<span class="text-[24px] font-bold text-blue tracking-tight">Delphes</span>
				</router-link>
			</div>

			<nav class="flex flex-col gap-2">
				<template v-if="authStore.isSubmitter">
					<router-link
						to="/dashboard"
						class="flex items-center gap-3 px-4 py-3 rounded-xl text-text-sm font-medium transition-all"
						:class="$route.path === '/dashboard' ? 'bg-secondary-lightest text-blue font-bold shadow-sm' : 'text-primary-light hover:bg-secondary-highlight hover:text-primary'"
					>
						<AppIcon name="home" :size="18" />
						<span>Tableau de bord</span>
					</router-link>

					<router-link
						to="/submit-request"
						class="flex items-center gap-3 px-4 py-3 rounded-xl text-text-sm font-medium transition-all"
						:class="$route.path.startsWith('/submit-request') ? 'bg-secondary-lightest text-blue font-bold shadow-sm' : 'text-primary-light hover:bg-secondary-highlight hover:text-primary'"
					>
						<AppIcon name="plus" :size="18" />
						<span>Nouvelle demande</span>
					</router-link>

					<router-link
						to="/requests"
						class="flex items-center gap-3 px-4 py-3 rounded-xl text-text-sm font-medium transition-all"
						:class="$route.path === '/requests' ? 'bg-secondary-lightest text-blue font-bold shadow-sm' : 'text-primary-light hover:bg-secondary-highlight hover:text-primary'"
					>
						<AppIcon name="folder" :size="18" />
						<span>{{ authStore.isManager ? 'Demandes équipe' : 'Mes demandes' }}</span>
					</router-link>
				</template>

				<template v-else>
					<router-link
						to="/admin/dashboard"
						class="flex items-center gap-3 px-4 py-3 rounded-xl text-text-sm font-medium transition-all"
						:class="$route.path === '/admin/dashboard' ? 'bg-secondary-lightest text-blue font-bold shadow-sm' : 'text-primary-light hover:bg-secondary-highlight hover:text-primary'"
					>
						<AppIcon name="home" :size="18" />
						<span>Vue d’ensemble</span>
					</router-link>

					<router-link
						to="/admin/dossiers"
						class="flex items-center gap-3 px-4 py-3 rounded-xl text-text-sm font-medium transition-all"
						:class="$route.path.startsWith('/admin/dossiers') ? 'bg-secondary-lightest text-blue font-bold shadow-sm' : 'text-primary-light hover:bg-secondary-highlight hover:text-primary'"
					>
						<AppIcon name="folder" :size="18" />
						<span>Tous les dossiers</span>
					</router-link>

					<router-link
						v-permission="'Super Admin'"
						to="/admin/phases"
						class="flex items-center gap-3 px-4 py-3 rounded-xl text-text-sm font-medium transition-all"
						:class="$route.path === '/admin/phases' ? 'bg-secondary-lightest text-blue font-bold shadow-sm' : 'text-primary-light hover:bg-secondary-highlight hover:text-primary'"
					>
						<AppIcon name="layers" :size="18" />
						<span>Gestion des phases</span>
					</router-link>

					<router-link
						v-permission="'Super Admin'"
						to="/admin/users"
						class="flex items-center gap-3 px-4 py-3 rounded-xl text-text-sm font-medium transition-all"
						:class="$route.path === '/admin/users' ? 'bg-secondary-lightest text-blue font-bold shadow-sm' : 'text-primary-light hover:bg-secondary-highlight hover:text-primary'"
					>
						<AppIcon name="users" :size="18" />
						<span>Utilisateurs</span>
					</router-link>
				</template>
			</nav>
		</div>

		<div class="p-4 border-t border-secondary-light/60 flex items-center justify-between bg-white">
			<div class="flex items-center gap-3 min-w-0">
				<AppAvatar
					:name="authStore.currentUser?.name || 'Utilisateur'"
					:initials="authStore.currentUser?.initials || 'U'"
					:bg-color="authStore.currentUser?.avatarBg"
					size="md"
				/>
				<div class="min-w-0 truncate">
					<p class="text-text-sm font-semibold text-primary truncate leading-tight">
						{{ authStore.currentUser?.name || 'Non connecté' }}
					</p>
					<p class="text-label-sm text-primary-lighter truncate">
						{{ authStore.currentUser?.roleLabel || 'Invité' }}
					</p>
				</div>
			</div>

			<button
				type="button"
				class="p-2 text-primary-lighter hover:text-red hover:bg-red-lighter/30 rounded-lg transition-colors cursor-pointer"
				title="Se déconnecter"
				@click="handleLogout"
			>
				<AppIcon name="logout" :size="18" />
			</button>
		</div>
	</aside>
</template>

<script setup lang="ts">
	import { useRouter } from 'vue-router';
	import { useAuthStore } from '@/stores/auth';
	import AppIcon from '../atomic/AppIcon.vue';
	import AppAvatar from '../atomic/AppAvatar.vue';

	const router = useRouter();
	const authStore = useAuthStore();

	const handleLogout = async () => {
		await authStore.logout();
		router.push('/login');
	};
</script>
