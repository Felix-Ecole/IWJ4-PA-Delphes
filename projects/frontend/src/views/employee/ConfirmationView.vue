<template>
  <div class="min-h-screen bg-base-200 flex">
    <AppSidebar :links="links" :user="activeUser" @logout="logout" />
    <main class="flex-1 min-w-0 flex flex-col">
      <AppTopbar title="New Request" :userName="activeUser.name" />
      <div class="flex-1 flex items-center justify-center p-4">
        <div class="text-center">
          <div
            class="w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-6"
            style="background: #d1fae5"
          >
            <span class="text-2xl">✓</span>
          </div>
          <h1 class="text-xl font-medium mb-2">Request submitted</h1>
          <p class="text-sm text-base-content/50 mb-8">
            Your project request has been submitted and is awaiting commission review.
          </p>
          <div class="flex gap-3 justify-center">
            <AppButton @click="$router.push('/my-requests')">View my requests</AppButton>
            <AppButton variant="outline" @click="$router.push('/new-request')">New request</AppButton>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import AppSidebar from '../../components/layout/AppSidebar.vue'
import AppTopbar from '../../components/layout/AppTopbar.vue'
import AppButton from '../../components/ui/AppButton.vue'
import { useAuth } from '../../composables/useAuth'

const { user, logout } = useAuth()
const activeUser = computed(
  () => user.value || { name: 'Sophie Martin', role: 'Employee', initials: 'SM' },
)

const links = [
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/new-request', label: '+ New Request' },
  { to: '/my-requests', label: 'My Requests' },
]
</script>
