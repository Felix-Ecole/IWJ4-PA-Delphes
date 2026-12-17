<template>
  <div class="min-h-screen bg-base-200 flex">
    <AppSidebar :links="links" :user="activeUser" :dark="true" @logout="logout" />
    <main class="flex-1 min-w-0 flex flex-col">
      <AppTopbar title="Users" :userName="activeUser.name" :dark="true" />
      <div class="flex-1 p-4 sm:p-8">
        <div class="flex flex-wrap justify-between items-center gap-3 mb-6">
          <div>
            <h1 class="text-2xl font-medium">User Management</h1>
            <p class="text-sm text-base-content/50 mt-1">
              {{ filteredUsers.length }} accounts (Employees, Managers, Commission, Admins)
            </p>
          </div>
          <AppButton @click="openCreateModal">+ New user</AppButton>
        </div>

        <p v-if="errorMessage" class="alert alert-error text-sm mb-4">{{ errorMessage }}</p>
        <p v-if="successMessage" class="alert alert-success text-sm mb-4">{{ successMessage }}</p>

        <div class="bg-base-100 rounded-xl border border-base-200">
          <div class="p-4 border-b border-base-200 flex flex-wrap gap-3">
            <input
              v-model="search"
              type="text"
              placeholder="Search by name, email or department..."
              class="input flex-1 min-w-60 bg-base-200 border border-base-300 text-sm"
            />
            <select
              v-model="roleFilter"
              class="select bg-base-200 border border-base-300 text-sm"
              aria-label="Filter by role"
            >
              <option value="">All roles</option>
              <option v-for="role in ROLES" :key="role" :value="role">{{ role }}</option>
            </select>
          </div>

          <div v-if="loading && !users.length" class="p-8 text-sm text-base-content/50">
            Loading users...
          </div>
          <div v-else class="overflow-x-auto">
          <table class="w-full min-w-[680px]">
            <thead>
              <tr class="text-xs text-base-content/40 border-b border-base-200">
                <th class="text-left p-4 font-medium">USER</th>
                <th class="text-left p-4 font-medium">ROLE</th>
                <th class="text-left p-4 font-medium">DEPARTMENT</th>
                <th class="text-left p-4 font-medium">MANAGER</th>
                <th class="text-left p-4 font-medium">STATUS</th>
                <th class="text-right p-4 font-medium">ACTIONS</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="item in filteredUsers"
                :key="item.id"
                class="border-b border-base-200 last:border-0"
              >
                <td class="p-4">
                  <div class="flex items-center gap-3">
                    <div
                      class="w-8 h-8 rounded-full flex items-center justify-center text-xs font-medium text-white"
                      style="background: #6495ed"
                    >
                      {{ item.initials }}
                    </div>
                    <div>
                      <p class="text-sm font-medium">{{ item.name }}</p>
                      <p class="text-xs text-base-content/50">{{ item.email }}</p>
                    </div>
                  </div>
                </td>
                <td class="p-4">
                  <AppBadge variant="info">{{ item.role }}</AppBadge>
                </td>
                <td class="p-4 text-sm text-base-content/70">{{ item.department }}</td>
                <td class="p-4 text-sm text-base-content/60">
                  {{ managerName(item.manager_id) }}
                </td>
                <td class="p-4">
                  <AppBadge :variant="item.is_active ? 'approved' : 'rejected'">
                    {{ item.is_active ? 'Active' : 'Inactive' }}
                  </AppBadge>
                </td>
                <td class="p-4 text-right">
                  <div class="inline-flex items-center gap-2">
                    <button
                      type="button"
                      class="btn btn-ghost btn-xs"
                      @click="openEditModal(item)"
                    >
                      Edit
                    </button>
                    <button
                      type="button"
                      class="btn btn-outline btn-xs"
                      :disabled="isCurrentUser(item)"
                      :title="isCurrentUser(item) ? 'You cannot deactivate your own account' : ''"
                      @click="toggleActive(item)"
                    >
                      {{ item.is_active ? 'Deactivate' : 'Activate' }}
                    </button>
                  </div>
                </td>
              </tr>
              <tr v-if="!filteredUsers.length">
                <td colspan="6" class="p-8 text-center text-sm text-base-content/50">
                  No users found.
                </td>
              </tr>
            </tbody>
          </table>
          </div>
        </div>
      </div>
    </main>

    <!-- Create / Edit User Modal -->
    <div
      v-if="showModal"
      class="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4"
    >
      <div class="bg-base-100 rounded-2xl border border-base-200 w-full max-w-md p-6">
        <div class="flex items-center justify-between mb-4">
          <h2 class="text-lg font-medium">
            {{ editingUser ? 'Edit user' : 'Create user' }}
          </h2>
          <button
            type="button"
            class="text-base-content/40 hover:text-base-content text-sm"
            @click="closeModal"
          >
            ✕
          </button>
        </div>

        <form class="flex flex-col gap-4" @submit.prevent="submitUser">
          <AppInput
            v-model="form.name"
            label="Full name"
            placeholder="e.g. Alice Martin"
            :required="true"
          />

          <AppInput
            v-if="!editingUser"
            v-model="form.email"
            label="Email address"
            placeholder="alice.martin@company.com"
            type="email"
            :required="true"
          />

          <AppInput
            v-if="!editingUser"
            v-model="form.password"
            label="Password"
            placeholder="At least 6 characters"
            type="password"
            :required="true"
          />

          <div class="flex flex-col gap-1">
            <label class="text-sm font-medium">Role</label>
            <select
              v-model="form.role"
              class="select w-full bg-base-200 border border-base-300 text-sm"
            >
              <option v-for="role in ROLES" :key="role" :value="role">{{ role }}</option>
            </select>
          </div>

          <AppInput
            v-model="form.department"
            label="Department"
            placeholder="e.g. Engineering"
          />

          <div class="flex flex-col gap-1">
            <label class="text-sm font-medium">Manager (optional)</label>
            <select
              v-model="form.manager_id"
              class="select w-full bg-base-200 border border-base-300 text-sm"
            >
              <option value="">None</option>
              <option v-for="mgr in managerOptions" :key="mgr.id" :value="String(mgr.id)">
                {{ mgr.name }} ({{ mgr.role }})
              </option>
            </select>
          </div>

          <p v-if="formError" class="text-xs text-red-500">{{ formError }}</p>

          <div class="flex justify-end gap-2 mt-2">
            <AppButton type="button" variant="ghost" @click="closeModal">Cancel</AppButton>
            <button
              type="submit"
              class="btn rounded-xl text-white"
              style="background: #6495ed; border: none"
              :disabled="submitting"
            >
              {{ submitting ? 'Saving...' : editingUser ? 'Save changes' : 'Create user' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import AppSidebar from '../../components/layout/AppSidebar.vue'
import AppTopbar from '../../components/layout/AppTopbar.vue'
import AppButton from '../../components/ui/AppButton.vue'
import AppBadge from '../../components/ui/AppBadge.vue'
import AppInput from '../../components/ui/AppInput.vue'
import { useAuth } from '../../composables/useAuth'
import { useApi } from '../../composables/useApi'

const ROLES = ['Employee', 'Manager', 'Commission Member', 'Super Admin']

const { user, logout } = useAuth()
const { get, post, patch, loading } = useApi()

const activeUser = computed(() => user.value || { name: '', role: 'Super Admin', initials: 'SA' })

const links = [
  { to: '/admin', label: 'Dashboard' },
  { to: '/admin/dossiers', label: 'All Dossiers' },
  { to: '/admin/phases', label: 'Phase Management' },
  { to: '/admin/users', label: 'Users' },
]

const users = ref([])
const search = ref('')
const roleFilter = ref('')
const errorMessage = ref('')
const successMessage = ref('')
const showModal = ref(false)
const editingUser = ref(null)
const submitting = ref(false)
const formError = ref('')

const form = reactive({
  name: '',
  email: '',
  password: '',
  role: 'Employee',
  department: 'General',
  manager_id: '',
})

const filteredUsers = computed(() =>
  users.value.filter((item) => {
    const matchesRole = !roleFilter.value || item.role === roleFilter.value
    const term = search.value.trim().toLowerCase()
    const matchesSearch =
      !term ||
      item.name.toLowerCase().includes(term) ||
      item.email.toLowerCase().includes(term) ||
      (item.department || '').toLowerCase().includes(term)
    return matchesRole && matchesSearch
  }),
)

const managerOptions = computed(() =>
  users.value.filter((item) => {
    if (editingUser.value && item.id === editingUser.value.id) return false
    return item.role === 'Manager' || item.role === 'Super Admin'
  }),
)

const managerName = (managerId) => {
  if (!managerId) return '—'
  const found = users.value.find((item) => item.id === managerId)
  return found ? found.name : `#${managerId}`
}

const loadUsers = async () => {
  errorMessage.value = ''
  try {
    users.value = await get('/users')
  } catch (err) {
    errorMessage.value = err?.message || 'Failed to load users'
  }
}

onMounted(loadUsers)

const openCreateModal = () => {
  editingUser.value = null
  form.name = ''
  form.email = ''
  form.password = ''
  form.role = 'Employee'
  form.department = 'General'
  form.manager_id = ''
  formError.value = ''
  showModal.value = true
}

const openEditModal = (item) => {
  editingUser.value = item
  form.name = item.name
  form.email = item.email
  form.password = ''
  form.role = item.role
  form.department = item.department || 'General'
  form.manager_id = item.manager_id ? String(item.manager_id) : ''
  formError.value = ''
  showModal.value = true
}

const closeModal = () => {
  showModal.value = false
  editingUser.value = null
  formError.value = ''
}

const submitUser = async () => {
  formError.value = ''
  successMessage.value = ''

  if (!form.name.trim()) {
    formError.value = 'Full name is required'
    return
  }

  submitting.value = true
  try {
    const parsedManagerId = form.manager_id ? Number(form.manager_id) : null
    if (editingUser.value) {
      const updated = await patch(`/users/${editingUser.value.id}`, {
        name: form.name.trim(),
        role: form.role,
        department: form.department.trim() || 'General',
        manager_id: parsedManagerId,
      })
      const idx = users.value.findIndex((u) => u.id === updated.id)
      if (idx !== -1) {
        users.value[idx] = updated
      }
      successMessage.value = `Updated ${updated.name}.`
    } else {
      if (!form.email.trim()) {
        formError.value = 'Email is required'
        return
      }
      if (form.password.length < 6) {
        formError.value = 'Password must be at least 6 characters'
        return
      }
      const created = await post('/users', {
        name: form.name.trim(),
        email: form.email.trim(),
        password: form.password,
        role: form.role,
        department: form.department.trim() || 'General',
        manager_id: parsedManagerId,
      })
      users.value.push(created)
      successMessage.value = `Created ${created.name}.`
    }
    closeModal()
  } catch (err) {
    formError.value = err?.message || 'Unable to save user'
  } finally {
    submitting.value = false
  }
}

const isCurrentUser = (item) => Boolean(activeUser.value?.id && item.id === activeUser.value.id)

const toggleActive = async (item) => {
  if (isCurrentUser(item)) {
    errorMessage.value = 'You cannot deactivate your own account.'
    return
  }
  errorMessage.value = ''
  successMessage.value = ''
  try {
    const updated = await patch(`/users/${item.id}`, {
      is_active: !item.is_active,
    })
    const idx = users.value.findIndex((u) => u.id === updated.id)
    if (idx !== -1) {
      users.value[idx] = updated
    }
    successMessage.value = `${updated.name} is now ${updated.is_active ? 'active' : 'inactive'}.`
  } catch (err) {
    errorMessage.value = err?.message || 'Unable to update user status'
  }
}
</script>
