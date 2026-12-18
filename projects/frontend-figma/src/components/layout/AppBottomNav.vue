<template>
	<nav class="lg:hidden fixed bottom-0 left-0 right-0 bg-white border-t border-secondary-light/60 z-40 px-2 py-2 flex items-center justify-around shadow-lg select-none">
		<template v-if="authStore.isSubmitter">
			<router-link
				to="/dashboard"
				class="flex flex-col items-center justify-center p-2 min-w-[64px] rounded-lg transition-colors cursor-pointer"
				:class="$route.path === '/dashboard' ? 'text-blue font-bold' : 'text-primary-lighter hover:text-primary'"
			>
				<AppIcon name="home" :size="20" />
				<span class="text-[11px] mt-1">Accueil</span>
			</router-link>

			<router-link
				to="/submit-request"
				class="flex flex-col items-center justify-center p-2 min-w-[64px] rounded-lg transition-colors cursor-pointer"
				:class="$route.path.startsWith('/submit-request') ? 'text-blue font-bold' : 'text-primary-lighter hover:text-primary'"
			>
				<AppIcon name="plus" :size="20" />
				<span class="text-[11px] mt-1">Déposer</span>
			</router-link>

			<router-link
				to="/requests"
				class="flex flex-col items-center justify-center p-2 min-w-[64px] rounded-lg transition-colors cursor-pointer"
				:class="$route.path === '/requests' ? 'text-blue font-bold' : 'text-primary-lighter hover:text-primary'"
			>
				<AppIcon name="folder" :size="20" />
				<span class="text-[11px] mt-1">Demandes</span>
			</router-link>
		</template>

		<template v-else>
			<router-link
				to="/admin/dashboard"
				class="flex flex-col items-center justify-center p-2 min-w-[64px] rounded-lg transition-colors cursor-pointer"
				:class="$route.path === '/admin/dashboard' ? 'text-blue font-bold' : 'text-primary-lighter hover:text-primary'"
			>
				<AppIcon name="home" :size="20" />
				<span class="text-[11px] mt-1">Aperçu</span>
			</router-link>

			<router-link
				to="/admin/dossiers"
				class="flex flex-col items-center justify-center p-2 min-w-[64px] rounded-lg transition-colors cursor-pointer"
				:class="$route.path.startsWith('/admin/dossiers') ? 'text-blue font-bold' : 'text-primary-lighter hover:text-primary'"
			>
				<AppIcon name="folder" :size="20" />
				<span class="text-[11px] mt-1">Dossiers</span>
			</router-link>

			<router-link
				v-permission="'Super Admin'"
				to="/admin/phases"
				class="flex flex-col items-center justify-center p-2 min-w-[64px] rounded-lg transition-colors cursor-pointer"
				:class="$route.path === '/admin/phases' ? 'text-blue font-bold' : 'text-primary-lighter hover:text-primary'"
			>
				<AppIcon name="layers" :size="20" />
				<span class="text-[11px] mt-1">Phases</span>
			</router-link>

			<router-link
				v-permission="'Super Admin'"
				to="/admin/users"
				class="flex flex-col items-center justify-center p-2 min-w-[64px] rounded-lg transition-colors cursor-pointer"
				:class="$route.path === '/admin/users' ? 'text-blue font-bold' : 'text-primary-lighter hover:text-primary'"
			>
				<AppIcon name="users" :size="20" />
				<span class="text-[11px] mt-1">Comptes</span>
			</router-link>
		</template>

		<button
			type="button"
			class="flex flex-col items-center justify-center p-2 min-w-[64px] rounded-lg text-primary-lighter hover:text-red transition-colors cursor-pointer"
			@click="handleLogout"
		>
			<AppIcon name="logout" :size="20" />
			<span class="text-[11px] mt-1">Quitter</span>
		</button>
	</nav>
</template>

<script setup lang="ts">
	import { useRouter } from 'vue-router';
	import { useAuthStore } from '@/stores/auth';
	import AppIcon from '../atomic/AppIcon.vue';

	const router = useRouter();
	const authStore = useAuthStore();

	const handleLogout = async () => {
		await authStore.logout();
		router.push('/login');
	};
</script>
