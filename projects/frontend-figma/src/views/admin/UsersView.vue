<template>
	<div class="min-h-[100dvh] bg-secondary-highlight flex flex-col">
		<AppHeader title="Gestion des utilisateurs" />

		<div class="flex-1 flex">
			<AppSidebar />

			<main class="flex-1 p-4 sm:p-8 max-w-6xl mx-auto w-full mb-16 lg:mb-0">
				<div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
					<div>
						<h2 class="text-title-lg font-semibold text-primary">Comptes utilisateurs</h2>
						<p class="text-text-sm text-primary-lighter mt-1">
							Administration des accès et rôles (Collaborateur, Manager, Commission, Super Administrateur)
						</p>
					</div>
					<AppButton variant="primary" label="Créer un compte" icon-left="plus" @click="showModal = true" />
				</div>

				<p v-if="errorMsg" class="text-text-sm text-red mb-4">{{ errorMsg }}</p>

				<div class="app-card bg-white overflow-hidden shadow-md">
					<AppTable :columns="columns" :items="users" row-key="id">
						<template #name="{ item }">
							<div>
								<p class="font-semibold text-primary text-text-sm">{{ item.name }}</p>
								<p class="text-label-sm text-primary-lighter">{{ item.email }}</p>
							</div>
						</template>

						<template #role="{ item }">
							<AppBadge variant="info" :label="item.roleLabel" />
						</template>

						<template #isActive="{ item }">
							<AppBadge :variant="item.isActive ? 'approved' : 'rejected'" :label="item.isActive ? 'Actif' : 'Inactif'" />
						</template>

						<template #actions="{ item }">
							<AppButton
								size="sm"
								variant="secondary"
								:label="item.isActive ? 'Désactiver' : 'Activer'"
								:disabled="isCurrentUser(item)"
								:title="isCurrentUser(item) ? 'Vous ne pouvez pas désactiver votre propre compte' : ''"
								@click="toggleActive(item)"
							/>
						</template>
					</AppTable>
				</div>
			</main>
		</div>

		<AppModal v-model="showModal" title="Nouvel utilisateur" confirm-label="Créer" @confirm="createUser">
			<div class="flex flex-col gap-4">
				<AppInput v-model="form.name" label="Nom complet" required />
				<AppInput v-model="form.email" label="Email" type="email" required />
				<AppInput v-model="form.password" label="Mot de passe" type="password" required />
				<AppSelect v-model="form.role" label="Rôle" :options="roleOptions" />
				<AppInput v-model="form.department" label="Département" />
				<p v-if="createError" class="text-label-md text-red">{{ createError }}</p>
			</div>
		</AppModal>

		<AppBottomNav />
	</div>
</template>

<script setup lang="ts">
	import { onMounted, reactive, ref } from 'vue';
	import { useHead } from '@unhead/vue';
	import { mapUser, translateApiError } from '@/api/mappers';
	import { useApi } from '@/composables/useApi';
	import { useAuthStore } from '@/stores/auth';
	import type { ApiUser, User, UserRole } from '@/types';
	import type { TableColumn } from '@/components/molecular/AppTable.vue';
	import AppHeader from '@/components/layout/AppHeader.vue';
	import AppSidebar from '@/components/layout/AppSidebar.vue';
	import AppBottomNav from '@/components/layout/AppBottomNav.vue';
	import AppTable from '@/components/molecular/AppTable.vue';
	import AppBadge from '@/components/atomic/AppBadge.vue';
	import AppButton from '@/components/atomic/AppButton.vue';
	import AppModal from '@/components/molecular/AppModal.vue';
	import AppInput from '@/components/atomic/AppInput.vue';
	import AppSelect from '@/components/atomic/AppSelect.vue';

	useHead({
		title: 'Utilisateurs — Delphes',
		meta: [{ name: 'description', content: 'Gestion des comptes et rôles RBAC de la plateforme Delphes.' }]
	});

	const api = useApi();
	const authStore = useAuthStore();
	const users = ref<User[]>([]);
	const errorMsg = ref('');

	const isCurrentUser = (user: User) => Boolean(authStore.currentUser?.id && user.id === authStore.currentUser.id);
	const createError = ref('');
	const showModal = ref(false);

	const form = reactive({
		name: '',
		email: '',
		password: '',
		role: 'Employee' as UserRole,
		department: 'General'
	});

	const roleOptions = [
		{ label: 'Employee', value: 'Employee' },
		{ label: 'Manager', value: 'Manager' },
		{ label: 'Commission Member', value: 'Commission Member' },
		{ label: 'Super Admin', value: 'Super Admin' }
	];

	const columns: TableColumn[] = [
		{ key: 'name', label: 'Utilisateur' },
		{ key: 'department', label: 'Département' },
		{ key: 'role', label: 'Rôle' },
		{ key: 'isActive', label: 'État' },
		{ key: 'actions', label: '', align: 'right' }
	];

	const loadUsers = async () => {
		errorMsg.value = '';
		try {
			const list = await api.get<ApiUser[]>('/users');
			users.value = list.map(mapUser);
		} catch (err) {
			errorMsg.value = err instanceof Error ? err.message : 'Erreur chargement utilisateurs';
		}
	};

	onMounted(loadUsers);

	const createUser = async () => {
		createError.value = '';
		try {
			const created = await api.post<ApiUser>('/users', form);
			users.value.push(mapUser(created));
			showModal.value = false;
			form.name = '';
			form.email = '';
			form.password = '';
		} catch (err) {
			createError.value = err instanceof Error ? err.message : 'Erreur création utilisateur';
		}
	};

	const toggleActive = async (user: User) => {
		if (isCurrentUser(user)) {
			errorMsg.value = 'Vous ne pouvez pas désactiver votre propre compte administrateur.';
			return;
		}
		errorMsg.value = '';
		try {
			const updated = await api.patch<ApiUser>(`/users/${user.id}`, {
				is_active: !user.isActive
			});
			const idx = users.value.findIndex((u) => u.id === user.id);
			if (idx !== -1) {
				users.value[idx] = mapUser(updated);
			}
		} catch (err) {
			errorMsg.value =
				err instanceof Error ? translateApiError(err.message) : 'Erreur mise à jour compte';
		}
	};
</script>
