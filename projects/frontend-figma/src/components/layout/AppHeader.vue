<template>
	<header class="w-full flex items-center justify-between px-4 sm:px-8 py-4 bg-white text-primary border-b border-secondary-light/60 sticky top-0 z-30 shadow-sm h-[60px] box-border">
		<div class="flex items-center gap-3">
			<button
				v-if="showBack"
				type="button"
				class="flex items-center gap-2 text-text-sm font-medium hover:text-blue transition-colors cursor-pointer"
				@click="$emit('back')"
			>
				<AppIcon name="chevron-left" :size="18" />
				<span class="hidden sm:inline">{{ backLabel || 'Retour' }}</span>
			</button>

			<h1 class="text-text-lg font-semibold truncate text-primary">
				{{ title }}
			</h1>
		</div>

		<div class="flex items-center gap-3 sm:gap-5">
			<div v-if="showSearch" class="relative hidden sm:block w-48 md:w-64">
				<input
					v-model="searchQuery"
					type="text"
					placeholder="Rechercher..."
					class="w-full pl-9 pr-3 py-2 text-text-sm rounded-lg bg-secondary-highlight text-primary placeholder:text-primary-lighter border border-secondary-dark/30 transition-all focus:outline-none focus:ring-2 focus:ring-blue/30 focus:border-blue"
					@input="$emit('search', searchQuery)"
				/>
				<div class="absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none text-primary-lighter">
					<AppIcon name="search" :size="16" />
				</div>
			</div>

			<div class="relative">
				<button
					type="button"
					class="p-2 rounded-lg text-primary-lighter hover:bg-secondary-lightest hover:text-primary transition-colors relative cursor-pointer"
					title="Notifications"
					@click.stop="toggleNotifDropdown"
				>
					<AppIcon name="bell" :size="20" />
					<span v-if="notifsStore.unreadCount > 0" class="absolute top-2 right-2 w-3 h-3 rounded-full bg-[#FF0052] ring-2 ring-white animate-pulse" />
				</button>

				<div
					v-if="showNotifDropdown"
					v-click-outside="() => (showNotifDropdown = false)"
					class="absolute right-0 mt-2 w-80 sm:w-96 bg-white rounded-xl shadow-2xl border border-secondary-light/60 p-4 text-primary z-50"
				>
					<div class="flex items-center justify-between pb-3 border-b border-secondary-light/60 mb-3">
						<span class="text-text-sm font-bold text-primary">Notifications</span>
						<button
							v-if="notifsStore.unreadCount > 0"
							type="button"
							class="text-label-sm text-blue font-medium hover:underline cursor-pointer"
							@click="notifsStore.markAllAsRead"
						>
							Tout marquer comme lu
						</button>
					</div>

					<div class="flex flex-col gap-2 max-h-72 overflow-y-auto">
						<div
							v-for="n in notifsStore.notifications"
							:key="n.id"
							:class="[
								'p-3 rounded-lg text-text-sm transition-all cursor-pointer border',
								n.read
									? 'bg-secondary-highlight/30 border-transparent text-primary-lighter'
									: 'bg-secondary-lightest/70 border-blue-light/40 text-primary font-medium hover:bg-secondary-lightest'
							]"
							@click="notifsStore.markAsRead(n.id)"
						>
							<div class="flex items-center justify-between mb-1">
								<span class="text-text-sm font-semibold text-primary">{{ n.title }}</span>
								<span v-if="!n.read" class="w-2 h-2 rounded-full bg-blue" />
							</div>
							<p class="text-label-md text-primary-light line-clamp-2 leading-relaxed">{{ n.message }}</p>
							<span class="text-[11px] text-primary-lighter mt-2 block">{{ n.date }}</span>
						</div>

						<div v-if="notifsStore.notifications.length === 0" class="text-center py-6 text-primary-lighter text-text-sm">
							Aucune notification pour le moment.
						</div>
					</div>
				</div>
			</div>

			<div class="relative">
				<button
					type="button"
					class="flex items-center gap-2 focus:outline-none cursor-pointer"
					aria-label="Menu profil"
					@click.stop="toggleProfileDropdown"
				>
					<AppAvatar
						:name="authStore.currentUser?.name || 'Utilisateur'"
						:initials="authStore.currentUser?.initials || 'U'"
						:bg-color="authStore.currentUser?.avatarBg"
						size="sm"
					/>
				</button>

				<div
					v-if="showProfileDropdown"
					v-click-outside="() => (showProfileDropdown = false)"
					class="absolute right-0 mt-2 w-64 bg-white rounded-xl shadow-2xl border border-secondary-light/60 p-2 text-primary z-50"
				>
					<div class="px-3 py-3 border-b border-secondary-light/60 mb-2">
						<p class="text-text-sm font-bold text-primary truncate">{{ authStore.currentUser?.name || 'Non connecté' }}</p>
						<p class="text-label-sm text-primary-lighter">{{ authStore.currentUser?.roleLabel || 'Invité' }}</p>
						<p class="text-[11px] text-primary-lighter truncate mt-1">{{ authStore.currentUser?.email }}</p>
					</div>

					<button
						type="button"
						class="w-full text-left px-3 py-2 text-text-sm rounded-lg hover:bg-secondary-lightest flex items-center justify-between text-primary transition-colors cursor-pointer"
						@click="openTotpModal"
					>
						<span class="flex items-center gap-2">
							<AppIcon name="shield" :size="16" />
							<span>Sécurité 2FA</span>
						</span>
						<AppBadge :variant="authStore.currentUser?.totpEnabled ? 'approved' : 'pending'" :label="authStore.currentUser?.totpEnabled ? 'Actif' : 'Inactif'" size="sm" />
					</button>

					<router-link
						to="/design-system"
						class="w-full text-left px-3 py-2 text-text-sm rounded-lg hover:bg-secondary-lightest flex items-center gap-2 text-primary-light transition-colors"
						@click="showProfileDropdown = false"
					>
						<AppIcon name="layers" :size="16" />
						<span>Système de Design</span>
					</router-link>

					<div class="border-t border-secondary-light/60 pt-2 mt-1">
						<button
							type="button"
							class="w-full text-left px-3 py-2 text-text-sm rounded-lg hover:bg-red-lighter/40 text-red flex items-center gap-2 transition-colors cursor-pointer"
							@click="handleLogout"
						>
							<AppIcon name="logout" :size="16" />
							<span>Se déconnecter</span>
						</button>
					</div>
				</div>
			</div>
		</div>

		<TotpEnrollModal v-model="showTotpModal" />
	</header>
</template>

<script setup lang="ts">
	import { ref } from 'vue';
	import { useRouter } from 'vue-router';
	import { useAuthStore } from '@/stores/auth';
	import { useNotificationsStore } from '@/stores/notifications';
	import AppIcon from '../atomic/AppIcon.vue';
	import AppAvatar from '../atomic/AppAvatar.vue';
	import AppBadge from '../atomic/AppBadge.vue';
	import TotpEnrollModal from '../auth/TotpEnrollModal.vue';

	interface Props {
		title?: string;
		showSearch?: boolean;
		showBack?: boolean;
		backLabel?: string;
	}

	withDefaults(defineProps<Props>(), {
		title: 'Tableau de bord',
		showSearch: false,
		showBack: false,
		backLabel: ''
	});

	defineEmits<{
		(e: 'back'): void;
		(e: 'search', q: string): void;
	}>();

	const router = useRouter();
	const authStore = useAuthStore();
	const notifsStore = useNotificationsStore();

	const searchQuery = ref('');
	const showNotifDropdown = ref(false);
	const showProfileDropdown = ref(false);
	const showTotpModal = ref(false);

	const toggleNotifDropdown = () => {
		showProfileDropdown.value = false;
		showNotifDropdown.value = !showNotifDropdown.value;
	};

	const toggleProfileDropdown = () => {
		showNotifDropdown.value = false;
		showProfileDropdown.value = !showProfileDropdown.value;
	};

	const openTotpModal = () => {
		showProfileDropdown.value = false;
		showTotpModal.value = true;
	};

	const handleLogout = async () => {
		showProfileDropdown.value = false;
		await authStore.logout();
		router.push('/login');
	};
</script>
